"""معاينة توقيت أصلية لمشهد نصّ الرغيف. الرسم والتعليق مؤقتان وليسا أداءً نهائيًا."""
import argparse
import array
import math
from pathlib import Path
import random
import subprocess as sp
import wave
from PIL import Image, ImageDraw, ImageFont, features

FPS, RATE = 24, 48000
SHOTS = [(0,120), (120,240), (240,360), (360,504), (504,720)]
LINES = [(24,85,65,'العربية تحت.'), (142,201,30,'معاكي فِكّة؟'),
         (205,239,65,'معايا.'), (423,485,65,'طب هات الملح.')]


def ramp(i, first, last):
    x = min(1, max(0, (i-first)/(last-first)))
    return x*x*(3-2*x)


def picture(i, font):
    shot = next(k for k,(a,b) in enumerate(SHOTS) if a <= i < b)
    img = Image.new('RGB', (960,540), '#b47d56')
    d = ImageDraw.Draw(img)
    def box(x,y,w,h,c,r=0):
        d.rounded_rectangle((x,y,x+w,y+h), r, c)
    ink, skin, teal, rust = '#251e27','#de9564','#205055','#99422c'
    box(0,0,215,500,'#4b3030'); box(31,21,144,463,'#674034')
    box(610,0,350,292,'#f8dba2'); box(784,0,12,300,'#c18b58')
    d.polygon([(610,292),(960,292),(960,457),(178,457)],'#dfaa70')
    sit = ramp(i,544,596)
    x,y = 237+95*sit, 100+95*sit
    box(240-35*ramp(i,528,550),285,112,180,'#512f27',10)
    for cx,cy,sign,coat in [(x,y,1,teal),(708,194,-1,rust)]:
        box(cx-70,cy+47,140,235,coat,51)
        box(cx-45,cy-46,90,106,ink,37)
        gaze = sign if sign < 0 else 1-2*(ramp(i,207,241)-ramp(i,353,392))
        box(cx-31+14*gaze,cy-22,62,77,skin,26)
        box(cx-4+29*gaze,cy+7+(8 if sign<0 else 0),8,8,ink,4)
    bag = 303+64*ramp(i,486,527)
    box(125,bag-22,52,36,ink,10); box(77,bag,148,116,'#382832',13)
    box(0,395,960,145,ink); box(298,325,510,85,'#64382c',8)
    bowl = 615-89*ramp(i,638,694)
    d.ellipse((bowl-64,351,bowl+64,389),'#ffedd0')
    d.ellipse((bowl-52,355,bowl+52,380),'#693629')
    salt = 744-404*ramp(i,602,632)
    box(salt,303,23,44,'#5dacf3',5); box(salt,300,23,9,'#e8ecdc',3)
    split = ramp(i,260,291)
    left = 547-18*split-106*ramp(i,300,357)
    hand = left+17+238*ramp(i,467,500)
    if 185 <= i < 504:
        d.line([(715,279),(hand+37,308)],rust,39)
        box(hand-12,293,55,29,skin,13)
    for cx,angle in [(left,90),(547+12*split,270)]:
        d.pieslice((cx-52,280,cx+52,342),angle,angle+180,'#f2b657',outline='#a76231',width=2)
    for j in range(int(split*12)):
        box(506+j*5,343+(j*7)%13,3,3,'#f2b657')
    crops = [None,(448,64,896,316),(330,201,746,435),(83,59,595,347),None]
    if crops[shot]:
        img = img.crop(crops[shot]).resize((960,540))
        d = ImageDraw.Draw(img)
    for a,b,_,text in LINES:
        if a <= i < b:
            d.text((662,92) if shot == 3 else (480,462),text,font=font,direction='rtl',anchor='mm',fill='white',stroke_width=4,stroke_fill=ink)
    return img


def audio(out):
    samples = array.array('h', [0]) * (30*RATE)
    for a,b,pitch,text in LINES:
        voice = sp.check_output(['espeak-ng','-v','ar','-s','165','-p',str(pitch),'--stdout',text])
        raw = sp.check_output(['ffmpeg','-v','error','-i','pipe:0','-ar',str(RATE),'-f','s16le','-'],input=voice)
        cue = array.array('h',raw)
        if len(cue) > (b-a)*2000:
            raise ValueError(f'تجاوز الحوار زمن الترجمة: {text}')
        samples[a*2000:a*2000+len(cue)] = cue
    rng = random.Random(7)
    for frame,freq,decay in [(260,0,15),(267,0,20),(527,88,12),(550,210,8),(632,840,22)]:
        for n in range(RATE//2):
            t = n/RATE
            value = math.sin(2*math.pi*freq*t) if freq else rng.uniform(-1,1)
            samples[frame*2000+n] += int(4800*math.exp(-decay*t)*value)
    with wave.open(str(out/'mix.wav'),'wb') as f:
        f.setparams((1,2,RATE,0,'NONE','NONE')); f.writeframes(samples.tobytes())


def build(out):
    if not features.check('raqm'):
        raise RuntimeError('يلزم دعم RAQM لتشكيل العربية')
    path = sp.check_output(['fc-match','-f','%{file}','Noto Sans Arabic'],text=True)
    font = ImageFont.truetype(path,36)
    out.mkdir()
    audio(out)
    cmd = ['ffmpeg','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s','960x540','-r','24','-i','-',
           '-i',str(out/'mix.wav'),'-c:v','ffv1','-c:a','pcm_s16le',str(out/'rough.mkv')]
    with sp.Popen(cmd,stdin=sp.PIPE) as proc:
        for i in range(720):
            proc.stdin.write(picture(i,font).tobytes())
        proc.stdin.close()
        if proc.wait():
            raise RuntimeError('فشل الترميز')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('out',type=Path)
    build(parser.parse_args().out)
