"""Run from repo root with Pillow, numpy and FFmpeg on PATH."""
import math as m, subprocess as sp, numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageColor
from functools import lru_cache
from pathlib import Path
S=2
ink='#301c1c'
cream='#ffedc7'
green='#b5cd45'
logo=Image.open('pilots/wordmark.jpeg').convert('RGB').resize((300,74))
def pt(*a):return tuple(round(i*S) for i in a)
@lru_cache(100)
def shade(w,h,c):
 Y,X=np.ogrid[-1:1:complex(h),-1:1:complex(w)]
 light=1+.12*np.exp(-3*((X+.6)**2+(Y+.55)**2))-.18*(Y+.3)-.1*X
 rgb=np.array(ImageColor.getrgb(c))
 return Image.fromarray(np.clip(light[:,:,None]*rgb,0,255).astype('uint8'))
def oval(x,y,w,h,c,o=ink,b=4):
 box=pt(x-w,y-h,x+w,y+h)
 if w>=25 and h>=24 and c!=ink:
  size=box[2]-box[0],box[3]-box[1]
  mask=Image.new('L',size)
  ImageDraw.Draw(mask).ellipse((0,0,size[0]-1,size[1]-1),255)
  im.paste(shade(*size,c),box,mask)
  if o is None:return
  c=None
 d.ellipse(box,c,o,width=b*S)
def rect(x,y,w,h,c,r=10,o=ink,b=4):
 d.rounded_rectangle(pt(x,y,x+w,y+h),r*S,c,o,width=b*S)
def line(p,c=ink,b=4):
 d.line([pt(*a) for a in p],c,width=b*S,joint='curve')
def arc(x,y,w,h,a,z,c=ink,b=4):
 d.arc(pt(x-w,y-h,x+w,y+h),a,z,c,b*S)
def dot(x,y,w,c):oval(x,y,w,w,c,None)
def curve(a,b,c,col=ink,width=4):
 line([tuple((1-t)**2*i+2*t*(1-t)*j+t*t*k for i,j,k in zip(a,b,c)) for t in np.linspace(0,1,36)],col,width)
def ease(t):
 t=max(0,min(t,1));return t*t*(3-2*t)
def step(a,b):return ease((t-a)/(b-a))
def room():
 for i in range(960):line([(0,i),(540,i)],(55+i//9,58+i//12,92+i//18),2)
 rect(24,76,492,405,'#332f50',24)
 rect(37,90,466,378,'#9087bc',15,None)
 for j in range(5):
  rect(37,185+j*52,466,53,['#b897bb','#efa79a','#ffbb84','#ffd493','#ffe7b4'][j],0,None)
 dot(123,293,54,'#ffeac1')
 for j in range(11):
  x=39+j*42;y=356+31*m.sin(j*5)
  rect(x,y,42,460-y,'#69587d',1,None)
  for i in range(3):rect(x+9,y+9+i*19,9,11,'#ffc88a',1,None)
 for x in (177,370):rect(x,90,12,370,'#403552',1,None)
 rect(0,463,540,18,'#3a334d',2)
 im.paste(im.filter(ImageFilter.GaussianBlur(5)))
 rect(26,436,322,358,'#392f49',64)
 rect(36,450,302,330,'#544661',60,None)
 rect(-8,686,560,280,'#b86442',4)
 rect(-8,690,560,188,'#e99558',3,None)
 for i in range(6):line([(0,704+29*i),(540,700+29*i)],'#dc804b',2)
 rect(0,877,540,8,'#ffbd78',0,None)
 rect(193,892,154,41,cream,6,None)
 im.paste(logo,pt(195,894))
def leo(x,y):
 gold='#f6a638'
 rect(x-92,y+103,219,590-y,'#9f4927',43)
 oval(x,y,129,143,'#743420')
 for a in range(10):
  u=a*m.pi/5
  oval(x+105*m.cos(u),y+111*m.sin(u),40,44,'#8e4020')
 oval(x,y,128,134,'#8e4020',None)
 for s in [-1,1]:
  dot(x+s*85,y-70,31,ink);dot(x+s*85,y-70,27,gold);dot(x+s*85,y-70,16,'#ad572d')
 oval(x,y,100,103,gold)
 oval(x-12,y+41,66,51,'#ffd18b',None)
 for s in [-1,1]:
  a=x+s*40-9
  oval(a,y-9,30,25,cream)
  dot(a-10,y-3+7*step(2.4,2.7)-8*step(5.1,5.3),11,ink)
  rect(a-33,y-42,66,29,gold,0,None)
  line([(a-31,y-13),(a+31,y-13)])
  curve((a-22,y-32),(a,y-34-23*step(4.25,4.52)*(s==1)),(a+22,y-30),ink,7)
  oval(x-14+s*21,y+39,29,24,'#ffdda4',None)
  for i in range(2):line([(x+s*52,y+37+10*i),(x+s*102,y+28+19*i)],ink,2)
 oval(x-14,y+22,21,13,ink)
 curve((x-32,y+61),(x-11,y+57),(x+13,y+63))
 for j in range(3):
  a=x-48+j*31;b=y-143
  line([(a,b),(a+4,b-30*(j==1)-10)],'#ffcb53',7)
 line([(x-53,y-148),(x-65,y-186),(x-32,y-165),(x-17,y-203),(x,y-165),(x+32,y-186),(x+22,y-148),(x-53,y-148)],ink,8)
 d.polygon([pt(*p) for p in [(x-53,y-148),(x-65,y-186),(x-32,y-165),(x-17,y-203),(x,y-165),(x+32,y-186),(x+22,y-148)]],'#ffbc3d')
def frog(x,y):
 scared=step(3.14,3.31)-step(5.3,5.7)
 oval(x,658,130,133,'#405735')
 oval(x,576,146,68,'#34452c')
 for s in [-1,1]:
  curve((x+s*106,561),(x+s*65,638),(x+s*9,613),'#799149',9)
  line([(x+s*32,615),(x+s*38,676)],cream,5)
  dot(x+s*38,674,5,ink)
 oval(x,y+33,148,93,green)
 for s in [-1,1]:oval(x+s*70,y-26,69,76,green)
 oval(x,y+33,142,87,green,None)
 for side in (-1,1):
  arc(x+side*70,y-26,63,69,213,269,"#f4f894",4)
 oval(x,y+68,119,51,'#fbe69c',None)
 for s in [-1,1]:
  a=x+68*s;h=y-24
  for j in range(3):dot(x+s*(108+j*8),y+24+9*(j%2),4,'#879f31')
  blink=max(max(0,1-abs(t-i)/.095) for i in [.57,1.56,3.07,4.88,5.16,7.21,8.19])
  r=(37+19*scared-13*step(6.6,6.86))*(1-blink)
  if r>5:
   oval(a,h,53,r,'#fffbee')
   gaze=step(1.86,2.02)-step(2.38,2.52)+step(3.15,3.25)-step(4.92,5.05)+step(5.4,5.55)-step(7.18,7.29)
   u=a+gaze*24;v=h+(1-gaze)*r*.26-min(12,r*.22)*(step(5.4,5.55)-step(7.18,7.29))
   z=min(r*.47,19-10*scared)
   if r>5:dot(u,v,z,ink);dot(u-3,v-3,min(z*.4,3),'white');dot(u+3,v+3,1.4,cream)
  else:line([(a-45,h),(a+45,h)],ink,6)
  curve((a-24,h-r-9),(a,h-r-21),(a+24,h-r-10),ink,5)
  dot(x+s*9,y+26,3,ink)
 if 3.22<t<4.96:oval(x,y+68,14,18,ink)
 else:curve((x-55,y+61),(x,y+88-43*scared-10*step(6.62,6.9)),(x+55,y+59),ink,5)
 if 3.4<t<6.5:
  v=y+20+50*step(3.4,6.45)
  oval(x-120,v,8,14,'#9be4ee',ink,2)
def frame():
 global im,d
 im=bg.copy();d=ImageDraw.Draw(im)
 lift=step(2.57,3.33)-step(6.08,6.62)
 speed=1-step(3.09,3.19)+step(7.14,7.23)
 lean=step(.68,1.57)
 leo(730-331*lean,338+12*m.sin(t*2)+31*step(2.1,2.63))
 x=193-27*step(3.05,3.38)+19*step(6.6,6.99)
 y=468+5*m.sin(t*34)*speed-22*step(3.05,3.34)+30*step(6.56,6.91)
 frog(x,y)
 oval(212,795,195,27,'#b35e3e',None)
 rect(29,713,337,88,'#563943')
 rect(29,704,337,83,'#897689')
 for i in range(11):
  for j in range(3):
   if j==2 and 2<i<8:continue
   rect(39+i*29,710+j*24,141 if j==2 and i==2 else 25,20,cream if i<10 else '#ff924c',4,ink,2)
 u=463-32*lift;v=777-217*lift+8*m.sin(t*6)*lift
 for c,b in [(ink,12),('#625262',5)]:curve((363,751),(524,873-221*lift),(u,v),c,b)
 arm=step(2.11,2.58)-step(6.7,7.16)
 if arm:
  a=u+20+133*(1-arm);h=v-8
  for c,b in [(ink,56),('#ee9536',46)]:curve((526,530),(558,641),(a,h),c,b)
  oval(a,h,39,31,'#ffb648')
  for i in range(3):oval(a-22,h-15+i*15,18,11,'#ffce78',ink,3)
 rect(u-15,v-52,30,54,'#443849',6)
 rect(u-12,v-79,24,28,'#e9e5d7',2,ink,3)
 for s in [-1,1]:rect(u+s*5-2,v-71,4,6,ink,0,None)
 if 3.26<t<3.75:
  for i in [-1,0,1]:line([(u+i*31,v-92),(u+i*46,v-115)],cream,5)
 for s in [-1,1]:
  phase=t*19+15*max(0,t-1.62)+s*1.57
  a=x+s*86+speed*18*m.sin(t*9+s)
  h=712+speed*28*m.sin(phase)-57*(1-speed)
  if s==1:
   reach=step(5.59,6.07)-step(6.72,7.13)
   a+=(u-14-a)*reach
   h+=(v-61-h)*reach
  for c,b in [(ink,68),('#475f34',58)]:curve((x+s*93,627),(x+s*164,(h+661)/2),(a,h),c,b)
  oval(a,h,43,30,green)
  for i in [-1,0,1]:
   end=h+25+7*m.cos(phase+i)*speed
   oval(a+i*24,end,15,18,green,ink,3)
 # Leo covers his eyes after the typing resumes
 palm=step(7.51,7.89)
 if palm>0:
  a=573-181*palm;h=577-218*palm
  for color,w in [(ink,70),('#ef9a38',60)]:curve((550,569),(521,479),(a,h),color,w)
  oval(a,h,45,43,'#ffb44a')
  for i in range(-1,2):
   oval(a+i*25,h-29+abs(i)*7,15,33,'#ffc669',ink,3)
  oval(a-35,h+6,15,24,'#ffc669')
 # Keep the cable offscreen until the lift. Follow the plug, then cut on the eye line.
 if t<4.38:
  keys=[(0,187,627,360),(.85,197,595,383),(1.66,259,445,396),(2.51,263,439,398),(3.43,403,458,262),(4.38,407,457,250)]
 elif t<5.55:
  keys=[(4.38,166,470,308),(5.55,160,453,288)]
 else:
  keys=[(5.55,270,480,540),(6.66,277,497,510),(7.29,270,480,540),(8.12,282,463,506),(9,285,460,502)]
 for a,b in zip(keys,keys[1:]):
  if t<=b[0]:
   cx,cy,w=[i+(j-i)*step(a[0],b[0]) for i,j in zip(a[1:],b[1:])]
   break
 h=w*16/9
 cy=min(960-h/2,max(h/2,cy))
 cx=min(540-w/2,max(w/2,cx))
 return im.resize((720,1280),Image.Resampling.LANCZOS,box=pt(cx-w/2,cy-h/2,cx+w/2,cy+h/2))
im=Image.new('RGB',pt(540,960));d=ImageDraw.Draw(im);room();bg=im
if __name__=='__main__':
 import sys
 if 'check' in sys.argv:
  sheet=Image.new('RGB',(1080,960))
  for i,t in enumerate([0,1.8,2.9,3.65,4.92,6.25,7.55,8.25]):sheet.paste(frame().resize((270,480)),(i%4*270,i//4*480))
  sheet.save('check.jpg');quit()
 import tempfile,wave
 rate=44100
 mix=np.zeros((9*rate,2))
 from functools import lru_cache
 @lru_cache(None)
 def sample(name):
  return decode(name)
 def play(at,name,gain,pan=0):
  a=sample(name)
  start=int(at*rate)
  dest=mix[start:start+len(a)]
  dest+=a[:len(dest),None]*np.array([1-pan,1+pan])*gain
 def decode(name):
  path=next(Path('sound_store').glob('*/'+name+'.mp3'))
  buf=sp.check_output(['ffmpeg','-v','error','-f','mp3','-i',str(path),'-ac','1','-ar',str(rate),'-f','f32le','-'])
  a=np.frombuffer(buf,'<f4')
  a=a[np.flatnonzero(abs(a)>.01)[0]:]
  return a
 # Each hand bottoms out when sin(phase) reaches one.
 for n in range(90):
  at=n*m.pi/19
  if at>1.62:at=1.62+(n*m.pi-1.62*19)/34
  if 3.11<at<7.2 or at>=8.96:continue
  play(at,'keyboard_enter' if n%5==2 else 'keyboard_tap',.29+.11*m.cos(n*5),.17*(-1)**n)
 play(.47,'wood_knock',.27,.32)
 play(1.08,'wood_knock',.38,.24)

 mix[int(3.16*rate):]=0
 play(2.58,'cable_connect',.45,.23)
 play(3.31,'question_chirp',.23,.2)
 play(4.88,'eye_blink',.17)
 play(5.16,'eye_blink',.23)
 play(6.06,'bubble_pop',.21,.21)
 play(6.62,'wood_knock',.36,.24)

 play(7.88,'impact_thud',.44,.22)
 # Plucked bass leaves room for Frankie's two blinks.
 for at,note in [(0,45),(.49,52),(.98,55),(1.48,57),(1.82,60),(2.14,62),(2.47,64),(2.8,67),(7.2,45),(7.53,52),(7.91,43),(8.35,45)]:
  u=np.arange(int(.35*rate))/rate
  phase=2*np.pi*440*2**((note-69)/12)*u
  tone=(np.sin(phase)+.44*np.sin(2*phase)+.16*np.sin(3*phase))*np.exp(-13*u)*(1-np.exp(-500*u))
  mix[int(at*rate):int(at*rate)+len(u)]+=.069*tone[:,None]
 mix[-2200:]*=np.linspace(1,0,2200)[:,None]
 with tempfile.TemporaryDirectory() as tmp:
  wav=tmp+'/foley.wav'
  with wave.open(wav,'wb') as f:
   f.setparams((2,2,rate,0,'NONE','NONE'))
   f.writeframes((mix*.78/abs(mix).max()*32767).astype('<i2').tobytes())
  cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','720x1280','-r','24','-i','-','-i',wav,'-c:v','libx264','-threads','3','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-af','loudnorm=I=-16:TP=-2:LRA=11,aresample=48000,volume=2dB,alimiter=limit=0.65:level=false:latency=1','-ar','48000','-movflags','+faststart','pilots/unplugged_v3.mp4']
  with sp.Popen(cmd,stdin=sp.PIPE) as p:
   for i in range(216):
    t=i/24
    p.stdin.write(frame().tobytes())
   p.stdin.close()
   if p.wait():raise RuntimeError('Video encoding failed')
