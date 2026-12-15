from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
import random,sys,math
size=(2304,972)
def font(s,b='Mono'):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+b+'.ttf',2*s)
def clamp(x):return max(0,min(1,x))
black=Image.new('RGB',size,(4,10,20))
for i in range(720):
 import os,time
 while not os.path.exists('pt/'+str(min(i,647))) or os.stat('pt/'+str(min(i,647))).st_size!=2304*972*3:time.sleep(.25)
 t=i/24
 a=Image.frombytes('RGB',size,open('pt/'+str(min(i,647)),'rb').read())
 for f,x,y in [(120,215,54),(432,240,42)]:
  if 0<=i-f<10:
   r=random.Random(f)
   b=Image.new('RGB',size);d=ImageDraw.Draw(b)
   def bolt(x,y,u,v,w):
    p=[(x,y),(u,v)]
    for _ in range(5):
     q=[]
     for (j,k),(l,m) in zip(p,p[1:]):
      z=math.hypot(j-l,k-m)*.22
      q.extend([(j,k),((j+l)/2+r.uniform(-z,z),(k+m)/2+r.uniform(-z,z))])
     p=q+[p[-1]]
    d.line([(2*j,2*k) for j,k in p],(210,232,255),2*w)
    if w>1:
     for j,k in p[5:27:4]:bolt(j,k,j+r.uniform(-95,95),k+r.uniform(15,55),1)
   bolt(x+(210 if f!=276 else -63),-16,x,y,3)
   if f==492:bolt(1056,-4,885,85,2)
   b=ImageChops.add(b,ImageChops.add(b.filter(ImageFilter.GaussianBlur(10)),b.filter(ImageFilter.GaussianBlur(34)),.32))
   a=ImageChops.add(a,b,1+[0,.1,.4,0,.2,.5,1,2,4,7][i-f])
 a=Image.blend(black,a,min(clamp(t*1.8),1-.94*clamp((t-26.25)*1.6)))
 d=ImageDraw.Draw(a,'RGBA')
 def label(x,y,s,ft,color='white',anchor='lm'):
  d.text((2*x,2*y),s,font=ft,fill=color,anchor=anchor,stroke_width=4,stroke_fill=(2,6,15,130))
 mint='#72ffdc'
 if t<26.6:
  d.rounded_rectangle((72,58,500,134),8,fill=(3,11,21,189))
  d.ellipse((98,88,114,104),fill=mint)
  label(68,48,'PrompTugal.news',font(18,'-Bold'))
 if .85<t<5 or 17.1<t<20.7:
  x=45
  d.rectangle((2*x,722,2*x+854,898),fill=(3,11,21,211));d.rectangle((2*x,722,2*x+8,898),fill=mint)
  h,l=('BOLETIM DE MARTE    /    2186','Marte • Setor Português') if t<5 else ('ESTAÇÃO SAGRES','Abandonada há 17 anos') if t<22 else ('SAGRES    /    INCOMING DATA','Signal received')
  label(x+21,386,h,font(16),mint);label(x+20,420,l,font(26,'-Bold'))
 if t>26.85:
  label(576,166,'M A R T E    /    S A G R E S',font(19),mint,'mm')
  label(576,235,'PrompTugal.news',font(64,'-Bold'),'white','mm')
  label(576,310,'17 anos depois, ainda está no café.',font(23,''),'white','mm')
  a=Image.blend(black,a,min(clamp((t-26.85)*4),clamp((30-t)*2)))
 if i in (83,186,243,301,387,437,541,612,680):a.resize((960,405)).save('ptshot'+str(i)+'.jpg',quality=94)
 sys.stdout.buffer.write(a.tobytes())
