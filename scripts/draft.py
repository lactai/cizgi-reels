"""Temporary silent storyboard clock, never a final speech alignment."""
import json,sys,wave
from pathlib import Path
rows=json.loads(Path(sys.argv[1]).read_text(encoding='utf-8-sig'))
out=Path(sys.argv[2])
out.mkdir(parents=True,exist_ok=False)
clock=0
lines=[]
for row in rows:
    start=clock
    words=[]
    for word in row['text'].split():
        n=min(24,max(6,round(4+1.3*len(word))))
        words.append(dict(text=word,start=clock/30,end=(clock+n)/30))
        clock+=n
    if not words:raise ValueError(row['id'])
    lines.append(dict(id=row['id'],start=start/30,end=clock/30,words=words,draft=True))
with wave.open(str(out/'voice.wav'),'wb') as w:
    w.setparams((1,2,44100,0,'NONE','NONE'))
    for i in range(clock):w.writeframesraw(bytes(2940))
(out/'timeline.json').write_text(json.dumps(lines,ensure_ascii=False,indent=2),encoding='utf8')
