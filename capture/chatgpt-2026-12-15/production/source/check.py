from PIL import Image
a=Image.new('RGB',(1280,810))
for i,f in enumerate([83,173,243,345,494,612]):a.paste(Image.frombytes('RGB',(2304,972),open('hd/'+str(f),'rb').read()).resize((640,270)),(i%2*640,i//2*270))
a.save('check.jpg',quality=94)
