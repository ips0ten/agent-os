"""إعلان تجريبي محلي للقهوة، بنسختين لاختبار فحص الماستر."""
from array import array
import json
from math import cos, sin, pi, exp
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from PIL import Image, ImageDraw, ImageFont, features

sys.path.insert(0, str(Path(__file__).resolve().parents[2]/'scripts'))
from local_tools import run_tool
from senses import inspect_media

RATE = 48000
SIZE = (640, 360)


def artwork(folder):
    if not features.check('raqm'):
        raise RuntimeError('يلزم Pillow مع RAQM لتشكيل العربية')
    font = ImageFont.truetype('NotoSansArabic-Bold.ttf', 43)
    cream, navy, coral = '#FFF0CD', '#153637', '#F17450'
    for n in range(360):
        shot = n//120
        t = n % 120 / 120
        image = Image.new('RGB', SIZE, (navy, cream, coral)[shot])
        draw = ImageDraw.Draw(image)
        x = 158 + (round(32*sin(t*pi)) if shot < 2 else 0)
        y = 180 + (round(19*cos(t*2*pi)) if shot < 2 else 0)
        draw.ellipse((x-91, y-80, x+91, y+102), fill='#853F31')
        draw.ellipse((x-91, y-91, x+91, y+91), fill=(coral, navy, cream)[shot])
        draw.rounded_rectangle((x+40, y-13, x+79, y+13), 11, fill=cream)
        draw.ellipse((x-62, y-62, x+62, y+62), fill=cream, outline=navy, width=3)
        draw.ellipse((x-51, y-51, x+51, y+51), fill='#542923', outline='#C18449', width=6)
        for i in range(3):
            a = i*2*pi/3 + (t*2*pi if shot < 2 else 0)
            draw.arc((x-32, y-32, x+32, y+32), a*180/pi, a*180/pi+68, fill=cream, width=3)
        draw.text((450, 174), ('صباحك يبدأ', 'برشفة دافئة', 'قهوة نَدى')[shot],
                  font=font, fill=cream if shot == 0 else navy, anchor='mm', direction='rtl')
        image.save(folder/f'{n:03d}.png', compress_level=1)


def melody(broken):
    samples = array('h')
    for i in range(12*RATE):
        t = (i % RATE)/RATE
        freq = (330, 392, 494, 659, 494, 392)[i//RATE % 6]
        gain = min(1, 120*t)*exp(-4*t) if t < .7 else 0
        if broken and 6.25 <= i/RATE < 6.5:
            gain = 5
        value = round(13000*gain*sin(2*pi*freq*t))
        samples.append(max(-32768, min(32767, value)))
    if sys.byteorder == 'big':
        samples.byteswap()
    return samples.tobytes()


def benchmark(output):
    output.mkdir(parents=True)
    with TemporaryDirectory() as tmp:
        frames = Path(tmp)
        artwork(frames)
        for name in ('broken', 'fixed'):
            broken = name == 'broken'
            media = output/f'{name}.mkv'
            sound = frames/f'{name}.pcm'
            sound.write_bytes(melody(broken))
            filters = "drawbox=color=black:t=fill:enable='eq(n,107)'" if broken else 'null'
            run_tool('ffmpeg', ['-n', '-v', 'error', '-framerate', '30', '-i', str(frames/'%03d.png'),
                '-f', 's16le', '-ar', str(RATE), '-ac', '1', '-i', str(sound), '-vf', filters,
                '-pix_fmt', 'yuv420p', '-c:v', 'ffv1', '-c:a', 'pcm_s16le', str(media)], timeout=120)
            rights = dict(cuts=[120, 240], uses=[
                dict(asset='art', start=0, end=360), dict(asset='music', start=0, end=360),
                dict(asset='type', start=0, end=360), dict(asset='brand', start=240, end=360)],
                licenses=dict(art='wave6_ad.py artwork', music='wave6_ad.py melody',
                              type='Noto Sans Arabic / OFL 1.1'))
            if not broken:
                rights['licenses']['brand'] = 'اسم تجريبي أنشئ للعينة داخل artwork'
            (output/f'{name}.json').write_text(json.dumps(rights, ensure_ascii=False, indent=2)+'\n')
            report = inspect_media(media, rights, output/name)
            print(name, json.dumps(report, ensure_ascii=False))
            validate(report, broken)


def validate(report, broken):
    if (report['frames'] != 360 or report['fps'] != 30 or abs(report['duration_s']-12) > .001
            or report['audio']['samples'] != RATE*12 or report['audio']['rate'] != RATE
            or not {119, 120, 121, 239, 240, 241, 359}.issubset(report['sheet_frames'])
            or not any(k == 'start' and abs(float(t)-8) < .04 for k, t in report['freeze_events'])):
        raise ValueError('تغيّر زمن الإعلان أو السكون أو عينة القطع')
    issues = report['issues']
    if broken:
        if sorted(i['kind'] for i in issues) != ['audio_clip', 'black_frame', 'missing_right']:
            raise ValueError('عدد العيوب أو نوعها خاطئ')
        clip, black, right = sorted(issues, key=lambda i: i['kind'])
        if (black['frame'] != 107 or abs(black['time_s']-107/30) > .001
                or abs(clip['start_s']-6.25) > .002 or abs(clip['end_s']-6.5) > .002
                or (right['asset'], right['start'], right['end']) != ('brand', 240, 360)):
            raise ValueError('موضع العيب خاطئ')
    elif issues or not report['passed']:
        raise ValueError('رُفضت النسخة السليمة')


if __name__ == '__main__':
    benchmark(Path(sys.argv[1]))
