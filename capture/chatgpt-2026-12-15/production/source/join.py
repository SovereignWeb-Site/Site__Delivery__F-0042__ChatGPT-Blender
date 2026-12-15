from PIL import Image,ImageDraw,ImageFont
import sys,subprocess
size=(1920,810)
b=Image.new('RGB',size)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',30)
p=subprocess.Popen(['ffmpeg','-loglevel','error','-i','Sagres-Volto-Ja.mp4','-frames:v','624','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
for i in range(1440):
 if i<624:
  sys.stdout.buffer.write(p.stdout.read(1920*810*3));continue
 a=Image.frombytes('RGB',size,open('inside/'+str(i),'rb').read())
 d=ImageDraw.Draw(a,'RGBA')
 if i<1246:
  d.rounded_rectangle((60,48,424,112),7,fill=(3,11,21,195))
  d.ellipse((82,73,96,87),fill='#72ffdc')
  d.text((113,80),'PrompTugal.news',font=font,fill='white',anchor='lm')
 if i>1423:a=Image.blend(a,b,(i-1423)/16)
 sys.stdout.buffer.write(a.tobytes())
