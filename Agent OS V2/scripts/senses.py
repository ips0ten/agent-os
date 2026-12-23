"""فحص محلي لمسارَي الصورة والصوت الأولين في إعلان قصير. النهايات حصرية."""
import argparse
from array import array
from fractions import Fraction
import hashlib
import json
import math
from pathlib import Path
import re
import sys

from local_tools import run_tool


def rights_issues(manifest, frames):
    """مطابقة استخدامات الأصول بالإثباتات المصرّح بها. لا يتحقق من أصالة الترخيص."""
    issues = []
    uses = manifest.get('uses')
    licenses = manifest.get('licenses', {})
    if not isinstance(uses, list) or not uses or not isinstance(licenses, dict):
        raise ValueError('بيان الأصول فارغ أو غير صالح')
    for use in uses:
        asset, start, end = use['asset'], use['start'], use['end']
        if (not isinstance(asset, str) or not asset.strip() or
                type(start) is not int or type(end) is not int or not 0 <= start < end <= frames):
            raise ValueError('معرّف الأصل أو مداه خارج الخط الزمني')
        proof = licenses.get(asset)
        if not isinstance(proof, str) or not proof.strip():
            issues.append(dict(kind='missing_right', asset=asset, start=start, end=end))
    return issues


def clipped_ranges(samples, channels, rate, offset):
    """ثلاث عينات متتالية عند الحد نفسه لكل قناة. نضم الانقطاعات دون 10ms."""
    result = []
    for channel in range(channels):
        previous = run = 0
        last = None
        for index, value in enumerate(samples[channel::channels]):
            if value not in (-32768, 32767):
                run = 0
                continue
            run = run + 1 if previous == value else 1
            previous = value
            if run < 3:
                continue
            start = offset + (index - run + 1) / rate
            if last is None or start - last['end_s'] >= .01:
                last = dict(kind='audio_clip', channel=channel, start_s=start)
                result.append(last)
            last['end_s'] = offset + (index + 1) / rate
    return result


def audio_metrics(source, stream, offset, folder):
    rate = int(stream['sample_rate'])
    channels = stream['channels']
    result = run_tool('ffmpeg', [*source, '-map', '0:a:0', '-af',
        'silencedetect=n=-50dB:d=0.25,astats,ebur128=peak=true:framelog=verbose',
        '-f', 'null', '-', '-map', '0:a:0', '-f', 's16le', '-'], timeout=120)
    log = result.stderr.decode(errors='replace')
    (folder/'audio.log').write_text(log)
    samples = array('h', result.stdout)
    if sys.byteorder == 'big':
        samples.byteswap()
    if not samples:
        raise ValueError('لم يفكّ أي صوت')
    metrics = {'samples': len(samples)//channels, 'rate': rate, 'channels': channels,
               'offset_s': offset, 'silence': re.findall(r'silence_(start|end): (\S+)', log)}
    for key, pattern in [('lufs', r'I:\s+(\S+) LUFS'), ('dBTP', r'Peak:\s+(\S+) dBFS'),
                         ('rms_dB', r'RMS level dB:\s+(\S+)')]:
        matches = re.findall(pattern, log)
        if not matches:
            raise ValueError(f'تعذر استخراج {key}')
        metrics[key] = matches[-1]
    return metrics, clipped_ranges(samples, channels, rate, offset)


def contact_sheet(source, indices, times, folder):
    from PIL import Image, ImageDraw
    selection = '+'.join(f'eq(n,{n})' for n in indices)
    filters = (f"select='{selection}',scale=256:144:force_original_aspect_ratio=decrease,"
               "pad=256:144:(ow-iw)/2:(oh-ih)/2")
    data = run_tool('ffmpeg', [*source, '-map', '0:v:0', '-vf', filters, '-fps_mode',
        'passthrough', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'], timeout=120).stdout
    size = 256*144*3
    if len(data) != size*len(indices):
        raise ValueError('عينة اللوحة غير مكتملة')
    sheet = Image.new('RGB', (4*260, math.ceil(len(indices)/4)*168), '#161622')
    draw = ImageDraw.Draw(sheet)
    for i, frame in enumerate(indices):
        x, y = i % 4*260, i//4*168
        sheet.paste(Image.frombytes('RGB', (256, 144), data[i*size:(i+1)*size]), (x, y))
        draw.text((x+5, y+147), f'#{frame}   {times[frame]:.4f} s', fill='white')
    sheet.save(folder/'contact.png')


def inspect_media(path, manifest, folder):
    path = Path(path).resolve(strict=True)
    if 'media_sha256' in manifest:
        with path.open('rb') as stream:
            if hashlib.file_digest(stream, 'sha256').hexdigest() != manifest['media_sha256']:
                raise ValueError('بصمة الماستر لا تطابق الدفتر')
    folder = Path(folder)
    folder.mkdir(parents=True)
    source = ['-protocol_whitelist', 'file', '-i', str(path)]
    probe = run_tool('ffprobe', ['-v', 'error', '-count_frames', '-show_streams',
        '-show_format', '-of', 'json', *source], timeout=120, text=True)
    (folder/'probe.json').write_text(probe.stdout)
    metadata = json.loads(probe.stdout)
    streams = metadata['streams']
    video = next((s for s in streams if s['codec_type'] == 'video'), None)
    audio = next((s for s in streams if s['codec_type'] == 'audio'), None)
    if not video or not audio:
        raise ValueError('تتطلب هذه الوصفة صورة وصوتًا معًا')
    count = int(video['nb_read_frames'])
    fps = float(Fraction(video['avg_frame_rate']))
    issues = rights_issues(manifest, count)
    source = ['-nostdin', '-hide_banner', '-xerror', *source]
    filters = ('format=yuv420p,blackframe=amount=98:threshold=24,scdet,'
               'freezedetect=n=-60dB:d=0.5,signalstats,metadata=print:file=-')
    log = run_tool('ffmpeg', [*source, '-map', '0:v:0', '-vf', filters, '-f', 'null', '-'],
                   timeout=120, text=True).stdout
    (folder/'video.log').write_text(log)
    records = log.split('frame:')[1:]
    if len(records) != count or log.count('lavfi.signalstats.YAVG=') != count:
        raise ValueError('عدد الإطارات المفحوصة مختلف عن ffprobe')
    times = [float(re.search(r'pts_time:(\S+)', r)[1]) for r in records]
    duration = float(metadata['format'].get('duration', times[-1] + 1/fps))
    bounds = times + [round(times[-1]+1/fps, 3)]
    for issue in issues:
        issue.update(start_s=bounds[issue['start']], end_s=bounds[issue['end']])
    cuts = set(manifest.get('cuts', []))
    if any(type(n) is not int or not 0 < n < count for n in cuts):
        raise ValueError('موضع قطع غير صالح')
    indices = {0, count-1}
    next_second = 1
    for n, record in enumerate(records):
        if 'lavfi.blackframe.pblack=' in record:
            issues.append(dict(kind='black_frame', frame=n, time_s=times[n]))
            indices.update(range(max(0, n-1), min(count, n+2)))
        if 'lavfi.scd.time=' in record:
            cuts.add(n)
        if times[n] >= next_second:
            indices.add(n)
            next_second = math.floor(times[n])+1
    for cut in cuts:
        indices.update(range(max(0, cut-1), min(count, cut+2)))
    contact_sheet(source, sorted(indices), times, folder)
    metrics, clips = audio_metrics(source, audio, float(audio.get('start_time', 0)) -
                                   float(video.get('start_time', 0)), folder)
    issues.extend(clips)
    with path.open('rb') as stream:
        digest = hashlib.file_digest(stream, 'sha256').hexdigest()
    if ('media_sha256' in manifest or 'frames' in manifest) and (
            manifest.get('media_sha256') != digest or manifest.get('frames') != count):
        issues.append(dict(kind='master_mismatch'))
    report = dict(media_sha256=digest, rights_sha256=hashlib.sha256(
                      json.dumps(manifest, sort_keys=True).encode()).hexdigest(),
                  visual_review='pending', listening='unobserved', frames=count, fps=fps, duration_s=round(duration, 5),
                  cuts=sorted(cuts), sheet_frames=sorted(indices), audio=metrics,
                  freeze_events=re.findall(r'lavfi.freezedetect.freeze_(start|end)=(\S+)', log),
                  issues=issues, passed=not issues)
    (folder/'report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n')
    return report


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('media', type=Path)
    parser.add_argument('rights', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--master', help='معرّف الماستر عند تمرير دفتر أصول')
    args = parser.parse_args()
    manifest = json.loads(args.rights.read_text())
    if args.master is not None:
        from asset_ledger import audit
        ledger = audit(args.rights.parent, manifest)
        if args.master not in ledger['manifests']:
            raise SystemExit('الماستر مجهول أو متأثر بخلل في دفتر الأصول')
        manifest = ledger['manifests'][args.master]
    result = inspect_media(args.media, manifest, args.output)
    print(json.dumps(result, ensure_ascii=False))
    raise SystemExit(0 if result['passed'] else 1)
