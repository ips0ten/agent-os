"""فحص عينة نصّ الرغيف وحدها بعد فك الترميز، لا حكم جمالي."""
import array
from pathlib import Path
import subprocess as sp
import sys


def check(path):
    def decode(*args):
        return sp.check_output(['ffmpeg', '-v', 'error', '-xerror', '-i', str(path), *args, '-'])
    pixels = decode('-map','0:v:0','-vf','scale=120:68','-fps_mode','passthrough','-pix_fmt','gray','-f','rawvideo')
    audio = array.array('h', decode('-map','0:a:0','-ar','48000','-ac','1','-f','s16le'))
    size = 120*68
    if len(pixels) != size*720 or len(audio) != 1440000:
        raise ValueError('طول الصورة أو الصوت مختلف')
    for cut in (120,240,360,504):
        p = size*cut
        if pixels[p-size:p] == pixels[p:p+size]:
            raise ValueError(f'غياب القطع عند {cut}')
    for cue in (24,142,205,260,423,527,550,632):
        start = cue*2000
        first = next((i for i,x in enumerate(audio[start-4800:start+4800]) if abs(x)>180), None)
        if first is None or first == 0:
            raise ValueError(f'إشارة ناقصة أو خارج النافذة عند {cue}')
    print('720 frames | 4 cuts | 1440000 samples | 8 cues')


if __name__ == '__main__':
    check(Path(sys.argv[1]))
