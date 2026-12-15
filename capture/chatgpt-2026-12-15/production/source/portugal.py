from math import *
from PIL import Image,ImageDraw,ImageFont
import random
random.seed(8)
f=open('galo','w')
red='fa1324';black='101226';yellow='ffbf0a';white='fffbe6';green='1ee4a3';blue='259fff'
def ball(y,z,w,h,c,x=0,b=None,r=0):
 if b==None:b=w*.7
 def p(i,j):
  u=i*pi/8;v=j*pi/10-pi/2
  a=w*sin(u)*cos(v);d=h*sin(v)
  return [round(k,4) for k in (x+b*cos(u)*cos(v),1.34+y+a*cos(r)-d*sin(r),3.31+z+a*sin(r)+d*cos(r))]
 for i in range(16):
  for j in range(10):
   a,l,m,n=p(i,j),p(i+1,j),p(i+1,j+1),p(i,j+1)
   for v in [a+l+m,a+m+n]:print(1,int(c,16),*v,file=f)
ball(0,.05,.47,.08,green)
ball(0,.13,.38,.08,red)
for j in [-1,1]:ball(.02,.34,.066,.28,yellow,.135*j)
for i in range(4):
 ball(-.63+i*.082,1.2-i*.13,.23,.68,black,r=.59+i*.15)
ball(0,.83,.62,.49,black)
ball(.38,1.22,.315,.62,black,r=-.18)
ball(.48,1.66,.345,.321,black)
ball(.86,1.61,.211,.09,yellow,r=-.12)
ball(.75,1.42,.08,.155,red)
for j in range(4):ball(.17+j*.19,1.94+.1*sin(j),.135,.22,red,r=.3-j*.18)
for s in [-1,1]:
 ball(.592,1.699,.088,.089,white,.217*s,.025)
 ball(.61,1.7,.046,.046,black,.241*s,.015)
 ball(-.05,.877,.44,.327,green,.35*s,.106)
 ball(-.05,.877,.386,.285,black,.399*s,.076)
 for i in [-1,1]:ball(-.05+.082*i,.88,.104,.195,red,.468*s,.025,-i*.587)
 for i in range(12):
  u=i*pi/6;ball(-.05+.316*cos(u),.876+.222*sin(u),.026,.026,[white,yellow][i%2],.461*s,.02)
 for i in range(3):ball(-.88+i*.071,1.55-i*.17,.087,.153,[red,blue,yellow][i],.164*s,.04,.68)
 for i in range(4):ball(.25+i*.117,1.24+.04*sin(i),.044,.049,[yellow,red,blue,white][i],.204*s,.04)
f.close()
ink='#102445';cream='#fff2ce';gold='#ffd336';tomato='#ff4034'
def fish(x,y,k):
 def box(u,v,w,h):return (x+k*(u-w),y+k*(v-h),x+k*(u+w),y+k*(v+h))
 def poly(P,c):d.polygon([(x+k*u,y+k*v) for u,v in P],fill=c,outline=ink,width=int(9*k))
 poly([(430,0),(678,-190),(620,0),(678,190)],gold)
 poly([(-180,-120),(2,-247),(165,-130)],tomato)
 d.ellipse(box(0,0,543,177),cream,ink,width=int(15*k))
 d.pieslice(box(0,0,531,164),180,360,'#24b9e7')
 for i in range(8):
  for j in range(2):d.arc(box(-173+i*76,-59+j*84,46,43),-71,71,ink,width=int(10*k))
 d.arc(box(-357,0,137,163),-71,71,ink,width=int(12*k))
 d.ellipse(box(-357,-38,57,57),white if False else 'white',ink,width=int(9*k))
 d.ellipse(box(-373,-38,24,24),ink)
 d.arc(box(-463,24,58,42),5,158,ink,width=int(10*k))
 poly([(-130,52),(16,50),(108,206)],tomato)
def typeface(n,hand=False):
 return ImageFont.truetype('/usr/share/fonts/truetype/'+('artifacts/caveat/Caveat_700Bold.ttf' if hand else 'dejavu/DejaVuSans-Bold.ttf'),n)
def txt(x,y,s,n,c,hand=False):
 d.text((x,y),s,c,font=typeface(n,hand),anchor='mm',stroke_width=5,stroke_fill=ink)
a=Image.new('RGBA',(2048,1024));d=ImageDraw.Draw(a)
fish(959,525,1.4)
txt(1024,122,'ÁREA 51',156,cream)
txt(1024,900,'SARDINHAS',157,gold)
a.tobytes()
open('fish','wb').write(a.tobytes())
a=Image.new('RGBA',(2048,1024),'#253447');d=ImageDraw.Draw(a)
for j in range(0,1024,64):
 d.line((0,j,2048,j),fill='#132438',width=6)
 d.line((0,j+6,2048,j+6),fill='#40556a',width=3)
 for i in (20,2026):d.ellipse((i,j+20,i+10,j+30),fill='#718391')
for j in range(0,2048,90):d.polygon([(j,0),(j+45,0),(j+12,38),(j-33,38)],gold)
txt(1024,132,'S A G R E S    /    0 1',73,cream)
txt(744,377,'FUI AO CAFÉ.',246,cream,True)
txt(762,673,'VOLTO JÁ!',280,gold,True)
d.line([(213,852),(1240,800),(568,879)],tomato,17)
for i in range(36):
 x=random.randint(246,1200);y=850-(x-213)*.05;d.line((x,y,x,y+random.randint(9,77)),tomato,random.randint(2,6))
d.ellipse((1470,670,1950,767),cream)
d.ellipse((1750,465,1973,637),None,cream,36)
d.rounded_rectangle((1504,444,1850,697),99,cream)
d.ellipse((1504,409,1850,501),cream)
d.ellipse((1528,425,1826,479),'#492720')
for j in range(3):d.line([(1610+64*j+14*sin(i*.048),390-i) for i in range(139)],cream,15)
fish(1658,589,.24)
for j in range(8000):
 x=random.randrange(2048);y=random.randrange(1024);d.point((x,y),'#384753')
open('door','wb').write(a.tobytes())
