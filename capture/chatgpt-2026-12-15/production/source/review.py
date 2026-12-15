from PIL import Image
a=Image.new('RGB',(1200,1265))
for i,f in enumerate([624,675,740,792,862,950,996,1128,1228,1344]):a.paste(Image.frombytes('RGB',(1920,810),open('inside/'+str(f),'rb').read()).resize((600,253)),(i%2*600,i//2*253))
a.save('cafe.jpg',quality=94)
