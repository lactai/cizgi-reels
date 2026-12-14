"""Render project-local Python artwork, typeset after camera, mux compressed speech."""
import argparse,importlib.util,subprocess,json,math,wave,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
def groups(words,font,style,w):
    limit=5 if style=='A' else 6
    buf=[]
    for i,word in enumerate(words):
        if font.getlength(word['text'])>.86*w: raise ValueError('Altyazı taşıyor '+word['text'])
        if buf and (len(buf)>=limit or font.getlength(' '.join(t['text'] for t in buf+[word]))>.86*w or buf[-1]['text'].endswith(('.','!','?',','))):
            yield buf;buf=[]
        buf.append(word)
    if buf:yield buf
def subtitle(im,rows,font,style,t):
    d=ImageDraw.Draw(im)
    line=max([i for i,g in enumerate(rows) if g[0]['start']<=t],default=0)
    first=line//2*2
    block=rows[first:first+2]
    for i,g in enumerate(block):
        y=im.height*.745+(i-(len(block)-1)/2)*font.size*1.15
        x=(im.width-font.getlength(' '.join(z['text'] for z in g)))/2
        lit=max([j for j,z in enumerate(g) if z['start']<=t],default=0) if first+i==line else -1
        for j,z in enumerate(g):
            color='#ffce50' if j==lit else '#fff9eb'
            d.text((round(x),round(y)),z['text'],font=font,anchor='lm',fill=color,stroke_width=max(1,round(im.width*.005)),stroke_fill='#301d16')
            x+=font.getlength(z['text']+' ')
def main():
    p=argparse.ArgumentParser()
    p.add_argument('out',type=Path);p.add_argument('scene',type=Path);p.add_argument('font')
    p.add_argument('--style',choices=['A','B'],required=True);p.add_argument('--preview',action='store_true')
    a=p.parse_args()
    lines=json.loads((a.out/'timeline.json').read_text(encoding='utf8'))
    if any(row.get("draft") for row in lines) and not a.preview:raise SystemExit("Geçici zamanlamayla sadece --preview kullanılabilir")
    sys.path.insert(0,str(a.scene.resolve().parent))
    spec=importlib.util.spec_from_file_location('artwork',a.scene)
    art=importlib.util.module_from_spec(spec);spec.loader.exec_module(art)
    if art.STYLE!=a.style: raise ValueError('Çizim ve altyazı profilleri farklı')
    w,h=(432,768) if a.preview else (1080,1920)
    font=ImageFont.truetype(a.font,round(w*{'A':.054,'B':.055}[a.style]))
    tabs=[list(groups(row['words'],font,a.style,w)) for row in lines]
    with wave.open(str(a.out/'voice.wav')) as f:
        duration=f.getnframes()/f.getframerate()
    if abs(duration-lines[-1]['end'])>.001:raise ValueError('Ses ve zaman çizelgesi uyuşmuyor')
    target=a.out/('preview.mp4' if a.preview else 'final.mp4')
    cmd=['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{w}x{h}','-r','30','-i','-','-i',str(a.out/'voice.wav'),'-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-movflags','+faststart',str(target)]
    k=0
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
        try:
            for n in range(math.ceil(duration*30)):
                t=n/30
                while k+1<len(lines) and t>=lines[k+1]['start']:k+=1
                row=lines[k]
                im=art.frame(t,row,lines,(w,h)).convert('RGB').copy()
                if im.size!=(w,h):raise ValueError('Kare boyutu')
                subtitle(im,tabs[k],font,a.style,t)
                proc.stdin.write(im.tobytes())
        finally:proc.stdin.close()
    if proc.returncode:raise SystemExit(proc.returncode)
if __name__=='__main__':main()
