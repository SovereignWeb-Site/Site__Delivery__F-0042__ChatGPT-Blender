s=open('new.cpp').read().replace('file("mesh")','file("ptmesh")').replace('ofstream("hd/','ofstream("pt/')
s=s.replace('struct Frame{','unsigned char tex[2][1024][2048][4];\nstruct Frame{').replace(' ifstream file',' ifstream("fish",ios::binary).read((char*)tex[0],sizeof tex[0]);ifstream("door",ios::binary).read((char*)tex[1],sizeof tex[1]);\n ifstream file')
s=s.replace(' buf[y][x]=mix(col,fog,1-expf(-z*.009));','''if((a.p==3&&abs(q.y-86)<6&&abs(q.x)<12)||(a.p==0&&abs(q.y-144.7)<.015&&abs(q.x)<3.899&&q.z<5.19&&q.z>0)){
 int door=a.p==0;float h=door?3.9:12;
 int tx=clamp(int(1024+1024*q.x/h),0,2047),ty=clamp(int(door?1024-1024*q.z/5.2:512-(q.y-86)*1024/12),0,1023);
 auto p=tex[door][ty][tx];
 float grime=n(q.x*77,(door?q.z:q.y)*88);
 col=mix(col,V{float(p[0]),float(p[1]),float(p[2])}*((door?.85:.65)+.25*grime+.5*flash),p[3]/255.f);
 }
 if(a.p==1&&q.z>3.35)col=col*1.25f;
 buf[y][x]=mix(col,fog,1-expf(-z*(t>=11?.005:.009)));''')
s=s.replace('if(abs(x)>8&&s<.18)','if((abs(y-86)<6&&abs(x)<12)||(abs(x)>8&&s<.18))')
s=s[:s.index(' else if(t<12)')]+''' else if(t<11){float u=(t-6)/5;eye={-9+4*u,pos+4-5*u,2.1f+2*u};target={0,pos+u,2.48f+1.68f*u*u};lens=665+180*u;}
 else if(t<17){float u=(t-11)/6;eye={.1f,58+25*u,12+27*u};target={0,81+9*u,.1};lens=721;}
 else if(t<24){float u=(t-17)/7;float k=powf(1-u,2.1f)*(1+1.7*u);
 eye={-21*k,138.1f-81*k,2.67f+45*k};target={0,144.7f,2.6f+3*k};lens=650+145*(1-k);}
 else {eye={0,138.1f+.18f*(t-24),2.67};target={0,144.7,2.6};lens=795;}
 '''+s[s.index(' lens*=2;'):]
s=s.replace('if(t<25&&y','if(t<18&&y').replace('16.f,20.5f,24.f','16.f,18.f,20.5f')
open('pt.cpp','w').write(s)
