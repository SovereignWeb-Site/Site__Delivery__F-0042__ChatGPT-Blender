from PIL import Image
a=Image.new('RGB',(1200,1012))
for i,f in enumerate([173,252,302,374,412,467,531,612]):a.paste(Image.frombytes('RGB',(2304,972),open('pt/'+str(f),'rb').read()).resize((600,253)),(i%2*600,i//2*253))
a.save('pt.jpg',quality=94)
