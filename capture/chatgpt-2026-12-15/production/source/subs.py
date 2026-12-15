import ast
l=ast.literal_eval(open('voice.py').read().split('lines=')[1].split('\n')[0])
def stamp(t):
 m=round(t*1000);return f'00:00:{m//1000:02},{m%1000:03}'
with open('eng.srt','w') as f:
 for j,((t,s),length) in enumerate(zip(l,[5.1,3.1,2.9,3.1,3.3,3.65,3.3,3.6,4.7,4,2.3,3.2,2.58])):
  print(j+1,stamp(t)+' --> '+stamp(t+length),s.replace('Ben fee ka,','Benfica').replace('bee ka','bica').replace('on Mars','on Mars').replace('Portuguese research station','Portuguese research station').replace('ago, the','ago,\nthe').replace('why nobody','\nwhy nobody').replace('and a Portuguese','\nand a Portuguese'),'',sep='\n',file=f)
