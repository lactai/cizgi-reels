"""Turkish narration. All edit decisions refer to samples of decoded mono PCM."""
import argparse,base64,hashlib,json,os,re,subprocess,urllib.request,urllib.error,wave
from pathlib import Path
import numpy as np
R=44100
def decode(data):
    return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','pipe:0','-ac','1','-ar',str(R),'-f','f32le','pipe:1'],input=data,stdout=subprocess.PIPE,check=True).stdout,dtype='<f4')
def splice(x,db=-48,minimum=35):
    hop=round(R*.005)
    rms=np.sqrt(np.mean(np.pad(x,(0,(-len(x))%hop)).reshape(-1,hop)**2,axis=1))
    active=np.flatnonzero(rms>10**(db/20))
    if not active.size: raise ValueError('Ses algılanmadı')
    parts=np.split(active,np.flatnonzero((np.diff(active)-1)*hop>=round(minimum*R/1000))+1)
    spans=[(int(p[0]*hop),min(len(x),int((p[-1]+1)*hop))) for p in parts]
    clips=[]
    for a,b in spans:
        y=x[a:b].copy()
        fade=np.linspace(0,1,min(88,len(y)//2))
        if fade.size:
            y[:len(fade)]*=fade
            y[-len(fade):]*=fade[::-1]
        clips.append(y)
    def remap(t):
        n=round(t*R)
        return sum(max(0,min(n,b)-a) for a,b in spans)
    return np.concatenate(clips),remap,spans
def request(row,cache):
    key=os.getenv('ELEVENLABS_API_KEY')
    var=row.get('voice_env','ELEVENLABS_VOICE_ID')
    if not re.fullmatch('ELEVENLABS_[A-Z0-9_]*VOICE_ID',var): raise ValueError(var)
    speaker=os.getenv(var,'')
    if not re.fullmatch('[A-Za-z0-9_-]+',speaker): raise SystemExit('Eksik veya geçersiz '+var)
    raw=row['text'].strip()
    tag=row.get('emotion','').strip()
    if any(c in tag+raw for c in '[]') or not raw: raise ValueError(raw)
    body=json.dumps(dict(text=(f'[{tag}] ' if tag else '')+raw,model_id='eleven_v3',language_code='tr',voice_settings={'stability':0.5}),ensure_ascii=False).encode()
    path=cache/(hashlib.sha256(speaker.encode()+body+str(row.get('take',1)).encode()).hexdigest()+'.json')
    if not path.exists():
        if not key: raise SystemExit('ELEVENLABS_API_KEY eksik')
        req=urllib.request.Request('https://api.elevenlabs.io/v1/text-to-speech/'+speaker+'/with-timestamps?output_format=mp3_44100_128',data=body,headers={'xi-api-key':key,'Content-Type':'application/json'})
        try:
            with urllib.request.urlopen(req,timeout=120) as resp: data=json.load(resp)
        except urllib.error.HTTPError as err:
            raise SystemExit(f'ElevenLabs HTTP {err.code}. Hesap, model, kota ve ses erişimini kontrol et.') from None
        path.write_text(json.dumps(data),encoding='utf8')
    return json.loads(path.read_text(encoding='utf8'))
def process(row,data,offset,db,ms):
    x=decode(base64.b64decode(data['audio_base64']))
    y,clock,spans=splice(x,db,ms)
    a=data.get('alignment') or data.get('normalized_alignment')
    if not a: raise ValueError('Hizalama eksik')
    s=''.join(a['characters'])
    clean=re.sub(r'\[[^\]]*\]',lambda m:' '*len(m[0]),s)
    tokens=list(re.finditer(r'\S+',clean))
    if [m[0] for m in tokens]!=row['text'].split(): raise ValueError('Metin ve hizalama uyuşmadı: '+clean)
    words=[]
    for m in tokens:
        start=clock(a['character_start_times_seconds'][m.start()])
        end=clock(a['character_end_times_seconds'][m.end()-1])
        if end<=start: raise ValueError('Kırpılan kelime: '+m[0])
        words.append(dict(text=m[0],start=(offset+start)/R,end=(offset+end)/R))
    return y,dict(id=row['id'],start=offset/R,end=(offset+len(y))/R,words=words,source_samples=len(x),kept=spans)
def build(rows,out,db=-48,ms=35,provider=request):
    cache=out/'cache'
    cache.mkdir(parents=True,exist_ok=True)
    if not rows or len(set(r['id'] for r in rows))!=len(rows): raise ValueError('Satır kimlikleri')
    chunks=[]; timeline=[]; offset=0
    for row in rows:
        y,item=process(row,provider(row,cache),offset,db,ms)
        chunks.append(y); timeline.append(item); offset+=len(y)
    with wave.open(str(out/'voice.wav'),'wb') as w:
        w.setparams((1,2,R,0,'NONE','NONE'))
        w.writeframes((np.clip(np.concatenate(chunks),-1,1)*32767).astype('<i2').tobytes())
    (out/'timeline.json').write_text(json.dumps(timeline,ensure_ascii=False,indent=2),encoding='utf8')
    print(round(offset/R,3),'s')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('story',type=Path);p.add_argument('out',type=Path)
    p.add_argument('--db',type=float,default=-48);p.add_argument('--ms',type=float,default=35)
    args=p.parse_args()
    build(json.loads(args.story.read_text(encoding='utf-8-sig')),args.out,args.db,args.ms)
