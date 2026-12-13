"""اصنع ماستر معايرة محليًا، أو افحص الملف المرندر دون إعادة إنشائه."""
import argparse
import json
import math
import re
import struct
import subprocess
import wave
from fractions import Fraction
from pathlib import Path


FPS, WIDTH, HEIGHT, RATE = 24, 96, 54, 48_000
RED, BLUE = (200, 32, 16), (16, 64, 200)
CUE = "1\n00:00:01,000 --> 00:00:02,000\n[نغمة]\n"


def ffmpeg(*args, data=None):
    return subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", *args], input=data,
                          stdout=subprocess.PIPE, check=True).stdout


def build(folder):
    folder.mkdir(parents=True, exist_ok=False)
    with wave.open(str(folder / "mix.wav"), "wb") as wav:
        wav.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        tone = [round(4587 * math.sin(2 * math.pi * n / 48)) for n in range(48)]
        wav.writeframes(bytes(RATE * 2) + struct.pack("<48h", *tone) * 1000)
    (folder / "cue.srt").write_text(CUE, encoding="utf-8")
    frames = b"".join(bytes(rgb) * (WIDTH * HEIGHT * FPS) for rgb in (RED, BLUE))
    ffmpeg("-v", "error", "-n", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
           f"{WIDTH}x{HEIGHT}", "-r", str(FPS), "-i", "pipe:0", "-i", folder / "mix.wav",
           "-i", folder / "cue.srt", "-map", "0:v:0", "-map", "1:a:0", "-map", "2:s:0",
           "-c:v", "png", "-threads:v", "1", "-c:a", "pcm_s16le", "-c:s", "mov_text",
           folder / "master.mov", data=frames)
    print(folder / "master.mov")


def probe(path, *args):
    raw = subprocess.check_output(["ffprobe", "-v", "error", "-of", "json", *args, path])
    return json.loads(raw)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def check(path):
    info = probe(path, "-show_streams", "-show_format")
    streams = {s["codec_type"]: s for s in info["streams"]}
    require(len(info["streams"]) == 3 and set(streams) == {"video", "audio", "subtitle"},
            "يلزم مسار واحد لكل من الصورة والصوت والترجمة")
    v, a = streams["video"], streams["audio"]
    require((v["codec_name"], v["width"], v["height"], Fraction(v["avg_frame_rate"])) ==
            ("png", WIDTH, HEIGHT, FPS), "ترميز الصورة أو أبعادها أو FPS مختلف")
    require((a["codec_name"], a["channels"], int(a["sample_rate"])) == ("pcm_s16le", 1, RATE),
            "يجب أن يكون الصوت PCM أحاديًا بتردد 48 kHz")
    require(streams["subtitle"]["codec_name"] == "mov_text" and
            Fraction(info["format"]["duration"]) == 2, "المدة أو ترميز الترجمة مختلف")
    frames = probe(path, "-select_streams", "v:0", "-show_frames", "-show_entries", "frame=pts")["frames"]
    times = [int(frame["pts"]) * Fraction(v["time_base"]) for frame in frames]
    require(times == [Fraction(i, FPS) for i in range(48)], "توقيت إطار ساقط أو مكرر أو مزاح")
    rgb = ffmpeg("-v", "error", "-i", path, "-map", "0:v:0", "-fps_mode", "passthrough", "-pix_fmt",
                 "rgb24", "-threads:v", "1", "-f", "rawvideo", "pipe:1")
    size = WIDTH * HEIGHT * 3
    require(len(rgb) == size * 48, "عدد الإطارات المفكوكة مختلف")
    red, blue = (bytes(c) * (WIDTH * HEIGHT) for c in (RED, BLUE))
    cut = next((i for i in range(48) if rgb[i*size:(i+1)*size] == blue), None)
    for i in range(48):
        require(rgb[i*size:(i+1)*size] == (red if i < 24 else blue), f"لون الإطار {i} مختلف")
    pcm = ffmpeg("-v", "error", "-i", path, "-map", "0:a:0", "-f", "s16le", "pipe:1")
    require(len(pcm) == 2 * RATE * 2, "عدد عينات الصوت مختلف")
    samples = [s for (s,) in struct.iter_unpack("<h", pcm)]
    onset = next((i for i, s in enumerate(samples) if abs(s) > 100), None)
    require(onset is not None, "المسار صامت")
    offset = Fraction(a["time_base"]) * int(a["start_pts"]) + Fraction(onset, RATE) - times[cut]
    require(abs(offset) <= Fraction(1, RATE), f"إزاحة الصوت عن القطع {float(offset):.6f} s")
    crossings = sum(x <= 0 < y for x, y in zip(samples[RATE:], samples[RATE + 1:]))
    require(crossings == 1000, f"النغمة ليست 1 kHz: {crossings}")
    meter = subprocess.run(["ffmpeg", "-hide_banner", "-nostdin", "-nostats", "-i", path,
                            "-map", "0:a:0", "-af", "loudnorm=I=-21:TP=-2:LRA=7:print_format=json",
                            "-f", "null", "-"], stderr=subprocess.PIPE, check=True, text=True)
    measured = json.loads(re.search(r'\{\s*"input_i"[^}]+\}', meter.stderr).group())
    loudness, peak = float(measured["input_i"]), float(measured["input_tp"])
    require(-22 <= loudness <= -20 and peak <= -16.5, f"خارج هدف العينة: {loudness} LUFS، {peak} dBTP")
    sub = ffmpeg("-v", "error", "-i", path, "-map", "0:s:0", "-c:s", "srt", "-f", "srt", "pipe:1")
    require(sub.decode("utf-8").strip() == CUE.strip(), "نص الترجمة أو توقيتها مختلف")
    require(path.stat().st_size < 300_000, "تجاوز الماستر ميزانية العينة 300000 بايت")
    print(f"PASS {path}: 48 PNG RGB frames @ 24 fps; cut={cut}; "
          f"mono PCM 48 kHz, onset={onset}, offset={float(offset)*1000:.3f} ms; "
          f"{loudness} LUFS, {peak} dBTP; mov_text 1..2 s; {path.stat().st_size} bytes")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("build", "check"))
    parser.add_argument("path", type=Path, help="مجلد جديد للإنشاء أو ملف MOV قائم للفحص")
    args = parser.parse_args()
    if args.action == "build":
        build(args.path)
    else:
        check(args.path)
