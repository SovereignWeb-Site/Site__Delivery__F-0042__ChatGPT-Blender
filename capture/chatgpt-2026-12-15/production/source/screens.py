from PIL import Image,ImageDraw,ImageFont
from math import *
import random
random.seed(33)
def text(x,y,s,size,fill='white',font='bold'):
 ft=ImageFont.truetype('/usr/share/fonts/truetype/'+('dejavu/DejaVuSans-Bold.ttf' if font=='bold' else 'artifacts/caveat/Caveat_700Bold.ttf'),size)
 d.text((x,y),s,fill,font=ft,anchor='mm')
def save():
 out.write(a.convert('RGB').tobytes())
out=open('screens','wb')
R='#dd232f';B='#1267d3';D='#091630';Y='#ffce53'
for frame in range(122):
 a=Image.new('RGB',(1024,512),D);d=ImageDraw.Draw(a)
 for j in range(16):d.rectangle((j*64,0,j*64+63,512),['#317544','#3b8548'][j%2])
 d.rectangle((25,22,999,488),outline='white',width=3)
 d.line((512,22,512,488),'white',3);d.ellipse((409,158,615,360),outline='white',width=3)
 for x in [25,849]:d.rectangle((x,106,x+150,406),outline='white',width=3)
 for x in [3,999]:d.rectangle((x,200,x+22,314),outline='white',width=3)
 u=frame*pi/60
 for j in range(22):
  i=j%11;c=R if j<11 else B
  x=65 if not i else 145+(i%4)*134+50*sin(u+i*1.9+j)
  if j>=11:x=1024-x
  y=254+50*sin(u) if not i else 133+(i%3)*137+48*sin(u+i*7+j)
  for k in [-1,1]:
   d.line((x+k*4,y-6,x+k*(6+5*sin(u*8)),y+7),'#101b32',5)
   d.line((x+k*7,y-22,x+k*14,y-15+6*k*sin(u*8)),'#eab98b',4)
  d.rectangle((x-9,y-27,x+9,y-6),c,'white',2)
  if j>=11:d.rectangle((x-2,y-26,x+2,y-7),'white')
  d.ellipse((x-6,y-36,x+6,y-23),'#ab6a49')
 x=512+303*sin(u);y=260+119*sin(3*u)
 d.ellipse((x-10,y-10,x+10,y+10),'white',D,3)
 d.rectangle((25,20,253,78),R);d.rectangle((253,20,368,78),D);d.rectangle((368,20,550,78),B)
 text(139,49,'BENFICA',34);text(309,49,'1 – 1',33);text(459,49,'PORTO',34)
 d.rectangle((780,20,999,78),D);text(890,49,'90 + 7',33,Y)
 if frame>=120:
  d.rectangle((68,132,956,434),D,Y,5)
  text(512,208,'VAR',97,Y)
  text(512,308,'EM ANÁLISE',67)
  if frame==121:text(512,386,'HÁ 17 ANOS',42,Y)
 save()
for title,sub in [('Café Sagres','MARTE   •   DESDE 2169'),('Bica     0,80 €','PASTEL DE NATA    1,20 €'),('BENFICA','1904'),('PORTO','1893')]:
 a=Image.new('RGB',(1024,512),R if title=='BENFICA' else B if title=='PORTO' else '#103038');d=ImageDraw.Draw(a)
 d.rectangle((18,18,1005,493),outline='#ffcd75',width=9)
 text(512,190,title,161,'#fff2c4','hand' if title[0] in 'CB' and title!='BENFICA' else 'bold')
 text(512,373,sub,55,Y)
 save()
