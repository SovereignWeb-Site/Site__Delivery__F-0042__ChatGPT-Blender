from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
import random,sys,math
size=(1152,486)
def font(s,b='Mono'):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans'+b+'.ttf',s)
def clamp(x):return max(0,min(1,x))
black=Image.new('RGB',size,(4,10,20))
for i in range(720):
 t=i/24
 a=Image.frombytes('RGB',size,open('raw/'+str(i),'rb').read())
 for f,x,y in [(120,215,54),(276,1137,59),(384,839,34),(492,359,83),(576,164,70)]:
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
    d.line(p,(210,232,255),w)
    if w>1:
     for j,k in p[5:27:4]:bolt(j,k,j+r.uniform(-95,95),k+r.uniform(15,55),1)
   bolt(x+(210 if f!=276 else -63),-16,x,y,3)
   if f==492:bolt(1056,-4,885,85,2)
   b=ImageChops.add(b,ImageChops.add(b.filter(ImageFilter.GaussianBlur(5)),b.filter(ImageFilter.GaussianBlur(17)),.32))
   a=ImageChops.add(a,b,1+[0,.1,.4,0,.2,.5,1,2,4,7][i-f])
 a=Image.blend(black,a,min(clamp(t*1.8),1-.94*clamp((t-26.25)*1.6)))
 d=ImageDraw.Draw(a,'RGBA')
 def label(x,y,s,ft,color='white',anchor='lm'):
  d.text((x,y),s,font=ft,fill=color,anchor=anchor,stroke_width=2,stroke_fill=(2,6,15,130))
 mint='#72ffdc'
 if t<26.6:
  d.rounded_rectangle((36,29,250,67),4,fill=(3,11,21,189))
  d.ellipse((49,44,57,52),fill=mint)
  label(68,48,'PrompTugal.news',font(18,'-Bold'))
 if .85<t<5 or 12.3<t<16 or 24.85<t<26.6:
  x=45 if t<16 else 678
  d.rectangle((x,361,x+427,449),fill=(3,11,21,211));d.rectangle((x,361,x+4,449),fill=mint)
  h,l=('WEATHER DISPATCH    /    2186','Kepler-186f') if t<5 else ('SAGRES RESEARCH STATION','Abandoned 17 years ago') if t<16 else ('SAGRES    /    INCOMING DATA','Signal received')
  label(x+21,386,h,font(16),mint);label(x+20,420,l,font(26,'-Bold'))
 if t>26.85:
  label(576,166,'S A G R E S    /    0 1',font(19),mint,'mm')
  label(576,235,'PrompTugal.news',font(64,'-Bold'),'white','mm')
  label(576,310,'The first forecast in 17 years.',font(23,''),'white','mm')
  a=Image.blend(black,a,min(clamp((t-26.85)*4),clamp((30-t)*2)))
 if i in (83,494,612,680):a.resize((576,243)).save(str(i)+'.jpg')
 sys.stdout.buffer.write(a.tobytes())
