s=open('film.cpp').read().replace('1152,H=486','2304,H=972').replace('x-576)/576','x-1152)/1152').replace('y-243)/243','y-486)/486').replace(' F=(target',' lens*=2; F=(target').replace(')*9;',')*5;')
s=s[:s.index('return sat((abs(x)')]+'''float dist=abs(x),f=fb(x*.021,y*.023);
float h=sat((dist-9)/55)*(6+25*sat((f-.32)*3.4)+8*fb(x*.09,y*.09));
return h+.23*sinf(h*2)+sat((dist-3)/8)*(1.2*fb(x*.28,y*.28)+.4*n(x*1.7,y*1.7))+.032*n(x*3,y*3);}
'''+s[s.index('void add'):]
s=s.replace(' void tri(Tri a){','''static constexpr int M=2304;
 float shade[M][M];bool shadow;
 V sunmap(V q){return {M*.35f+36*(q.x+1.44f*q.z),M*.6f+36*(q.y-pos-.63f*q.z),q.z};}
 V proj(V v){return shadow?sunmap(v):project(v);}
 void tri(Tri a){''').replace('V b=project(v[0]);if(b.z<.05)return;', 'V b=proj(v[0]);if(!shadow&&b.z<.05)return;').replace('V c=project(v[1]),d=project(v[2]);if(min','V c=proj(v[1]),d=proj(v[2]);if(!shadow&&min').replace('min(W-1,','min((shadow?M:W)-1,').replace('min(H-1,','min((shadow?M:H)-1,')
s=s.replace('float z=b.z+u*c.z+w*d.z;if(z>=depth','''if(shadow){shade[y][x]=max(shade[y][x],b.z+u*c.z+w*d.z);continue;}
 float z=1/((1-u-w)/b.z+u/(b.z+c.z)+w/(b.z+d.z));if(z>=depth''')
s=s.replace('if(a.p==3){\n V q=v[0]+(v[1]-v[0])*u+(v[2]-v[0])*w;', '''V q=v[0]+(v[1]-v[0])*(u*z/(b.z+c.z))+(v[2]-v[0])*(w*z/(b.z+d.z));
 V ss=sunmap(q);int sx=ss.x,sy=ss.y;
 float occ=0;
 if(sx>1&&sx<M-2&&sy>1&&sy<M-2){
 for(int j=-1;j<=1;j++)for(int k=-1;k<=1;k++)occ+=(shade[sy+j][sx+k]>q.z+.066f)*.1111f;
 occ*=sat(min({sx,sy,M-sx,M-sy})*.016);}
 if(a.p==3||a.p==4){''')
s=s.replace('col=col*(.53+.82*k+.35*n(q.x*.24,q.y*.39));','''float strata=fb(q.x*.19,q.y*.21,4);
 float layer=sinf(q.z*7+strata*5+q.x*.13);
 float grit=n(44*q.x+q.z*31,42*q.y);
 float fine=fb(q.x*9+q.z*5,q.y*9,3);
 col=col*(.18+.55*k+.48*strata+.41*fine+.31*grit+.13*layer*sat(q.z)+.09*sinf(q.x*6+q.y*13+strata*17)*sat(1-q.z));
 col=mix(col,V{67,53,58}*(.4+sun),sat((strata-.55)*4)*.52);
 if(a.p==4)col=col*(.78+.32*sat(N.z));''')
s=s.replace('buf[y][x]=mix(col,fog,1-expf(-z*.008));','''if(a.p==1||a.p==2){
 V view=(eye-q).unit();V reflected=N*(2*N.dot(view))-view;
 float spec=powf(sat(reflected.dot({-.77,.34,.535})),25);
 float edge=powf(1-sat(N.dot(view)),3);
 if(a.c==0x123456){
 float sky=sat(reflected.z*4+.55);
 col=mix({58,31,23},{19,68,96},sky)+V{95,136,157}*(edge+.55*expf(-abs(reflected.z)*13)+.18*n(reflected.x*8,reflected.z*14));}
 else col=col+V{98,117,134}*(edge*.66+spec);
 float dirt=n(q.x*48+q.z*27,(q.y-pos)*54);
 col=col*(.92+.15*dirt)+V{61,35,20}*(sat(1.8-q.z)*dirt*.55);
 }
 if(a.c!=0xaaffff&&a.c!=0xff4317)col=mix(col,V{col.x*.33f,col.y*.46f,col.z*.69f},occ*(1-.48*flash));
 buf[y][x]=mix(col,fog,1-expf(-z*.009));''')
s=s.replace('for(auto &a:mesh)tri(a);','''memset(shade,0,sizeof shade);
 shadow=true;
 for(auto &a:mesh)if(a.p!=3)tri(a);
 shadow=false;
 for(auto &a:mesh)tri(a);''')
s=s.replace('abs(x)<12?1:abs(x)<45?2:4','abs(x)<15?.5:abs(x)<65?1:2').replace('y<370;y+=2','y<315;y+=1').replace('y+2)','y+1)')
s=s[:s.index(' for(int i=0;i<5400')] + '''
 for(int i=0;i<16800;i++){
 float x=rnd()*52-26,y=rnd()*205-32,s=.022+powf(rnd(),5)*(abs(x)<3?.041:abs(x)<9?.35:1.48);
 if(abs(x)>8&&s<.13)continue;
 float h=height(x,y),r=.46+.63*rnd(),stretch=.47+.66*rnd();
 V o={x,y,h-s*.29f},top=o+V{.25f*s,0,s*r};
 V base[7],rim[7];int col=rnd()<.5?0x85604d:0x594b4a;
 for(int j=0;j<7;j++){
 float u=j*.8976+.19*rnd();V off={cosf(u)*s*stretch,sinf(u)*s,0};
 base[j]=o+off*(.8+.3*rnd());
 rim[j]=o+off*(.44+.38*rnd())+V{0,0,s*r*(.61f+.35f*rnd())};}
 for(int j=0;j<7;j++){
 int k=(j+1)%7;add(base[j],base[k],rim[j],col,4);add(rim[j],base[k],rim[k],col,4);add(rim[j],rim[k],top,col,4);}}
 '''+s[s.index(' #pragma'):]
s=s.replace('for(auto &a:mesh)tri(a);','for(auto &a:mesh)tri(a);').replace('raw/','hd/')
open('new.cpp','w').write(s)
