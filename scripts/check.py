"""Offline regression fixture. Never deliver its test tone or geometric slate."""
from pathlib import Path
import sys,io,base64,wave
import numpy as np
from voice import R,build
STYLE='A'
def frame(t,row,lines,size):
    from PIL import Image,ImageDraw
    im=Image.new('RGB',size,'#442513')
    d=ImageDraw.Draw(im)
    w,h=size
    d.ellipse((w*.2,h*.21,w*.8,h*.55),fill='#eba93b')
    d.line((w*.5,h*.38,w*(.5+.25*np.sin(5*t)),h*.31),fill='#241304',width=8)
    return im
def fixture(row,cache):
    x=np.zeros(R*2)
    for i in [0.2,1.1]:
        u=np.arange(round(.6*R))
        x[round(i*R):round(i*R)+len(u)]=.15*np.sin(2*np.pi*330*u/R)
    b=io.BytesIO()
    with wave.open(b,'wb') as w:
        w.setparams((1,2,R,0,'NONE','NONE'));w.writeframes((x*32767).astype('<i2').tobytes())
    s='[curious] Işık söndü.'
    starts=np.r_[np.zeros(10),np.linspace(.2,.8,5),np.linspace(1.1,1.6,6)]
    return dict(audio_base64=base64.b64encode(b.getvalue()).decode(),alignment=dict(characters=list(s),character_start_times_seconds=starts,character_end_times_seconds=starts+.1))
if __name__=='__main__':
    import json
    path=Path(sys.argv[1])
    if path.exists():raise SystemExit('Test için yeni dizin seç')
    build([dict(id=i,text='Işık söndü.') for i in range(2)],path,provider=fixture)
    a,b=json.loads((path/'timeline.json').read_text(encoding='utf8'))
    assert len(a['kept'])==2 and abs(a['words'][1]['start']-.6)<.012
    assert a['end']==b['start'] and abs(b['end']-2.4)<.03
    print('OK')
