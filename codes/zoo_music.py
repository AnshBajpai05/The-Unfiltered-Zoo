"""Original short scores and foley. Internal stereo float mix at 44.1 kHz."""
import hashlib
import wave
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

SR = 44100
TAU = 2 * np.pi

FROM_MOOD = {'Chaos': 'bouncy', 'Mischief': 'sneaky', 'Pride': 'playful', 'Soft pride': 'tender', 'Proud': 'playful',
             'Awkward': 'sneaky', 'Dry': 'none', 'Wry': 'playful', 'Tender': 'tender', 'Bittersweet': 'dreamy',
             'Nostalgia': 'dreamy', 'Comfort': 'lofi', 'Relief': 'lofi', 'Kindness': 'tender', 'Vulnerable': 'tender'}

# Bass, close voicing, and a tiny call-and-response phrase per bar.
# Offset is measured in quarter notes. A rest is deliberate.
SCORES = {
 'playful': (110, [
 (36,[52,55,59,62],[(.5,76),(1,79),(1.75,81),(2.5,79)]),
 (33,[52,55,60,64],[(.5,76),(1,72),(2.5,69),(3,72)]),
 (38,[53,57,60,64],[(0,74),(.75,76),(1.5,77),(3,81)]),
 (31,[53,57,59,62],[(.5,79),(1,74),(2.75,71),(3.5,74)])]),
 'tender': (72, [
 (38,[54,57,61,64],[(.5,69),(1.5,73),(2,76)]),
 (35,[54,57,62,66],[(.25,74),(2,69)]),
 (31,[54,57,59,62],[(0,71),(1.5,69),(2.5,66)]),
 (33,[52,57,59,62],[(.5,64),(1.5,69),(2.5,73)])]),
 'sneaky': (98, [
 (38,[53,57,60,64],[(.75,69),(1,72),(2.5,76)]),
 (37,[52,55,57,61],[(1.5,73),(2,69),(3.75,67)]),
 (36,[53,57,60,62],[(0,65),(1,69),(1.75,72)]),
 (35,[53,56,59,62],[(.5,71),(2.5,68),(3,69)])]),
 'bouncy': (122, [
 (41,[53,57,60,67],[(0,72),(.75,69),(1.5,72),(2,79),(3,77)]),
 (36,[52,55,60,64],[(.5,76),(1,72),(2.5,67)]),
 (38,[53,57,60,65],[(0,69),(.75,72),(1.5,74),(2.5,77)]),
 (34,[53,57,62,65],[(0,74),(1,72),(2,69),(3.5,65)])]),
 'dreamy': (66, [
 (36,[52,59,62,67],[(0,76),(2.5,83)]),
 (40,[55,59,62,66],[(1,81),(3,79)]),
 (33,[52,55,60,64],[(0,76),(1.5,72)]),
 (29,[52,57,60,67],[(.5,69),(2,67)])]),
 'lofi': (83, [
 (33,[52,55,60,59],[(.75,72),(1.5,71),(3,67)]),
 (38,[53,57,60,64],[(.5,65),(2.5,69)]),
 (31,[50,54,59,62],[(.75,71),(1.5,74),(3,69)]),
 (36,[52,55,59,62],[(0,67),(1.75,64),(3.5,67)])])
}
MOODS = tuple(SCORES)

def rng(key):
    return np.random.default_rng(int.from_bytes(hashlib.sha256(str(key).encode()).digest()[:8],'big'))

def clock(seconds):
    return np.arange(round(seconds*SR))/SR

def band(x,low,high):
    return sosfilt(butter(2,[low,high],fs=SR,btype='bandpass',output='sos'),x,axis=0)

def envelope(t,attack,decay):
    return (1-np.exp(-t/attack))*np.exp(-t/decay)*np.clip((t[-1]-t)/.025,0,1)

def add(out,at,x,level,pan=0):
    start=round(at*SR)
    if start<0:
        x=x[-start:]
        start=0
    n=min(len(x),len(out)-start)
    if n>0:
        out[start:start+n]+=level*x[:n,None]*np.sqrt([1-pan,1+pan])

def voice(note,seconds,kind):
    t=clock(seconds)
    p=TAU*440*2**((note-69)/12)*t
    if kind=='bass':
        return envelope(t,.009,.39)*(np.sin(p)+.48*np.sin(2*p)+.18*np.sin(3*p))
    if kind=='pluck':
        return envelope(t,.002,.135)*(np.sin(p+.9*np.exp(-25*t)*np.sin(p))+.24*np.sin(2.007*p))
    if kind=='air':
        return envelope(t,.09,.93)*(.6*np.sin(p)+.4*np.sin(p*1.003)+.13*np.sin(2*p))
    # Soft tine attack followed by a slightly detuned pair of resonances.
    return envelope(t,.006,.62)*(np.sin(p+.66*np.exp(-9*t)*np.sin(2*p))+
            .27*np.sin(p*1.002)+.14*np.sin(3.01*p)*np.exp(-5*t))

def drum(name,r):
    t=clock(.36)
    if name=='kick':
        return np.sin(TAU*(61*t+2.6*(1-np.exp(-38*t))))*envelope(t,.002,.078)
    if name=='rim':
        return (band(r.normal(size=len(t)),580,4400)*.62+np.sin(TAU*342*t)*.48)*envelope(t,.001,.032)
    return band(r.normal(size=len(t)),4600,9400)*envelope(t,.002,.026)

def room(x,key,amount=.14):
    r=rng(key)
    t=clock(.52)
    for ch in range(2):
        ir=band(r.normal(size=len(t)),260,4800)*np.exp(-10*t)*(t>.021)
        ir/=np.linalg.norm(ir)
        x[:,ch]+=amount*fftconvolve(x[:,ch],ir)[:len(x)]
    return x

def music(mood,seconds,seed):
    mood=FROM_MOOD.get(mood,mood)
    out=np.zeros((round(seconds*SR),2))
    if mood in ('none',None,''):return out
    bpm,changes=SCORES[mood]
    r=rng(str(seed)+mood)
    shift=int(r.choice([-2,0,0,2,3]))
    beat=60/bpm
    quiet=mood in ('tender','dreamy')
    jump=mood in ('sneaky','playful','bouncy')
    for bar in range(int(seconds/beat/4)+1):
        t0=bar*4*beat
        bass,chord,melody=changes[bar%4]
        def hit(q,n,dur,v,kind,pan=0):
            start=t0+beat*q+r.uniform(-.009,.009)
            if start<seconds:
                add(out,start,voice(n+shift,dur,kind),v*r.uniform(.92,1.07),pan)
        for i,n in enumerate(chord):
            for q in ([0,1.68,3.52] if jump else [0,2.65] if mood=='lofi' else [0]):
                hit(q+i*.027,n,.4 if jump else 2.5,.046 if jump else .042,'keys',(i-1.5)*.22)
            if quiet:
                hit(.1+i*.03,n,3.65,.038,'air',(.5-i/3)*.9)
        hit(0,bass,1.55 if quiet else .52,.098,'bass')
        if not quiet:
            hit(2,bass+7,.45,.072,'bass')
            if jump:hit(3.53,bass+12,.2,.05,'bass')
        for i,(q,n) in enumerate(melody):
            hit(q,n, .62 if jump else 1.75,.074 if jump else .058,
                'pluck' if jump else 'keys',.12*(-1)**i)
        if not quiet:
            for q in ([0,1.68,2.5,3.52] if mood=='bouncy' else [0,2.52]):
                add(out,t0+q*beat,drum('kick',r),.11 if mood!='sneaky' else .04)
            for q in (1,3):
                add(out,t0+q*beat+.012,drum('rim',r),.086,.09)
            for q in (.57,1.56,2.56,3.55):
                add(out,t0+q*beat,drum('hat',r),r.uniform(.021,.037),-.25)
    t=clock(seconds)
    out*=np.minimum(np.clip(t/.024,0,1),np.clip((seconds-t)/.52,0,1))[:,None]
    return room(out,seed,.21 if quiet else .105)

def bed(mood,seconds,seed):
    return music(mood,seconds,seed).mean(axis=1).tolist()
def effect(name,seed=''):
    if name in ('none',None,''):return np.zeros(0)
    r=rng(str(seed)+name)
    t=clock({'snore':1.35,'whoosh':.38,'chime':1,'ding':.65,'marker':.42,
             'keys':.82,'chair':.55,'buzz':.45,'paper':.29,'cloth':.36}.get(name,.23))
    hiss=r.normal(size=len(t))
    if name in ('ding','chime'):
        y=voice(76,len(t)/SR,'keys')
        if name=='chime':y+=.55*voice(81,len(t)/SR,'air')
    elif name=='pop':
        y=np.sin(TAU*(218*t+5.8*(1-np.exp(-64*t))))*envelope(t,.002,.029)
    elif name in ('tick','click','keys'):
        y=t*0
        for i,at in enumerate([0,.085,.15,.32,.405,.57,.72] if name=='keys' else [0,.031]):
            u=np.maximum(0,t-at)
            y+=(band(hiss,620,4900)+.51*np.sin(TAU*r.uniform(350,820)*u))*envelope(u,.001,.013)*r.uniform(.55,1)
    elif name in ('thud','buzz'):
        y=(np.sin(TAU*115*t)+.48*np.sin(TAU*230*t))*envelope(t,.003,.065)
        if name=='buzz':y+=np.roll(y,round(.21*SR))
    elif name=='snore':
        y=(band(hiss,100,650)+.12*np.sin(TAU*96*t))*(1+.36*np.sin(TAU*28*t))*np.sin(np.pi*t/t[-1])**2
    elif name in ('whoosh','paper','cloth','marker','chair'):
        low,high={'whoosh':(110,1150),'paper':(850,4900),'cloth':(240,1550),
                  'marker':(970,3200),'chair':(110,740)}[name]
        y=band(hiss,low,high)*np.sin(np.pi*t/t[-1])**2
        if name in ('paper','marker'):y*=.7+.3*np.cos(TAU*12*t)
        if name=='chair':y+=.125*np.sin(TAU*(198*t-76*t*t))*envelope(t,.032,.18)
    else:raise ValueError(f'unknown sound effect {name!r}')
    return y*(.115/max(.001,np.max(abs(y))))

def cues_for(spec,total):
    """Resolve taps and dialogue before mixing so an invalid action never becomes a quiet no-op."""
    from studio.voices import LINES,speak
    cues=list(spec.get('sfx',[]))
    for b in spec.get('beats',[]):
        if b.get('sfx') and b['sfx']!='none':
            at=b['start']+b.get('sfx_at',0)
            if not b['start']<=at<b.get('end',total):raise ValueError('SFX outside beat')
            cues.append({'t':at,'sfx':b['sfx']})
    for v in spec.get('voices',[]):
        if v.get('voice') not in LINES:raise ValueError('Unknown or missing animal voice')
        if v['t']+len(speak(v['voice']))/SR>total:raise ValueError('voice cut off by end')
        cues.append(v)
    for cue in cues:
        if not 0<=cue['t']<total or not 0<cue.get('gain',1)<=3 or not -1<=cue.get('pan',0)<=1:
            raise ValueError('invalid sound timing, gain or pan')
        if 'voice' not in cue and not len(effect(cue['sfx'],cue['t'])):
            raise ValueError('empty sound cue')
    for a,b in spec.get('music_breaks',[]):
        if not 0<=a<b<=total:raise ValueError('invalid music break')
    return cues

def mix(spec,total):
    from studio.voices import speak
    song=music(spec.get('music','none'),total,spec.get('id',''))
    fx=np.zeros_like(song)
    dialogue=np.zeros_like(song)
    t=clock(total)
    gain=np.ones(len(t))
    for start,end in spec.get('music_breaks',[]):
        gain*=1-.97*np.clip(np.minimum((t-start+.09)/.09,(end+.13-t)/.13),0,1)
    for cue in cues_for(spec,total):
        at=cue['t']
        pan=np.clip(cue.get('pan',0),-.8,.8)
        if 'voice' in cue:
            sound=speak(cue['voice'])
            add(dialogue,at,sound,.34*cue.get('gain',1),pan)
            gain*=np.interp(t-at,[-.08,0,len(sound)/SR,len(sound)/SR+.14],[1,.34,.34,1])
        else:
            sound=effect(cue['sfx'],at)
            add(fx,at,sound,cue.get('gain',1),pan)
            gain*=1-.21*np.clip(np.minimum((t-at+.035)/.035,(at+.32-t)/.25),0,1)
    if spec.get('room_tone',True) and (np.any(song) or np.any(fx) or np.any(dialogue)):
        fx+=band(rng(5).normal(size=fx.shape),160,3200)*.001
    out=band(song*gain[:,None]*spec.get('music_gain',1)+room(fx,41,.08)+dialogue,42,16100)
    out*=np.minimum(1,np.minimum(t/.005,(t[-1]-t)/.032))[:,None]
    return .82*np.tanh(2.35*out)

def write(spec,total,path):
    data=mix(spec,total)
    with wave.open(str(path),'wb') as w:
        w.setparams((2,2,SR,0,'NONE','not compressed'))
        w.writeframes(np.rint(data*32767).astype('<i2').tobytes())
