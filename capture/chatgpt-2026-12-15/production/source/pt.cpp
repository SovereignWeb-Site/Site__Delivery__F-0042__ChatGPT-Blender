#include<bits/stdc++.h>
using namespace std;
struct V{float x,y,z;
 V operator+(V b)const{return{x+b.x,y+b.y,z+b.z};}
 V operator-(V b)const{return{x-b.x,y-b.y,z-b.z};}
 V operator*(float b)const{return{x*b,y*b,z*b};}
 float dot(V b){return x*b.x+y*b.y+z*b.z;}
 V cross(V b){return{y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
 V unit(){return *this*(1/sqrtf(dot(*this)+1e-12));}
};
float sat(float x){return min(1.f,max(0.f,x));}
V mix(V a,V b,float t){return a+(b-a)*sat(t);}
float noisegrid[512][512];
float n(float x,float y){
 int i=floorf(x),j=floorf(y);x-=i;y-=j;x*=x*(3-2*x);y*=y*(3-2*y);
 auto a=noisegrid[i&511],b=noisegrid[(i+1)&511];int k=(j+1)&511;j&=511;
 return (a[j]*(1-x)+b[j]*x)*(1-y)+(a[k]*(1-x)+b[k]*x)*y;
}
float fb(float x,float y,int count=7){
 float f=0,w=.53;
 for(int i=0;i<count;i++){f+=w*n(x,y);float a=x*1.64+y*1.22;y=y*1.64-x*1.22;x=a;w*=.51;}return f;
}
const int W=2304,H=972;
struct Tri{int p,c;V v[3];};vector<Tri> mesh;
float rnd(){return rand()/float(RAND_MAX);}
float height(float x,float y){float dist=abs(x),f=fb(x*.021,y*.023);
float h=sat((dist-9)/55)*(6+25*sat((f-.32)*3.4)+8*fb(x*.09,y*.09));
return h*.78+.23*sinf(h*2)+sat((dist-3)/8)*(1.2*fb(x*.28,y*.28)+.4*n(x*1.7,y*1.7))+.032*n(x*3,y*3);}
void add(V a,V b,V c,int color,int p=3){mesh.push_back({p,color,{a,b,c}});}
unsigned char tex[2][1024][2048][4];
struct Frame{
 V buf[H][W],eye,F,X,Z;float depth[H][W],lens,t,pos,flash,storm;unsigned char out[H][W][3];
 V project(V v){v=v-eye;float d=v.dot(F);return{W*.5f+lens*v.dot(X)/d,H*.5f-lens*v.dot(Z)/d,d};}
static constexpr int M=2304;
 float shade[M][M];bool shadow;
 V sunmap(V q){return {M*.35f+36*(q.x+1.44f*q.z),M*.6f+36*(q.y-pos-.63f*q.z),q.z};}
 V proj(V v){return shadow?sunmap(v):project(v);}
 void tri(Tri a){
 V *v=a.v;
 if(a.p==2)for(int i=0;i<3;i++){
 float y=roundf(v[i].y/2)*2,d=v[i].y-y,z=v[i].z-.8,u=-pos/.8;
 v[i].y=y+d*cosf(u)-z*sinf(u);v[i].z=.8+d*sinf(u)+z*cosf(u);}
 if(a.p==1||a.p==2)for(int i=0;i<3;i++){v[i].y+=pos;v[i].z+=.025*sinf(pos*2);}
 V b=proj(v[0]);if(!shadow&&b.z<.05)return;
 V c=proj(v[1]),d=proj(v[2]);if(!shadow&&min(c.z,d.z)<.05)return;
 int x0=max(0,int(min({b.x,c.x,d.x}))),x1=min((shadow?M:W)-1,int(max({b.x,c.x,d.x})));
 int y0=max(0,int(min({b.y,c.y,d.y}))),y1=min((shadow?M:H)-1,int(max({b.y,c.y,d.y})));
 if(x0>x1||y0>y1)return;
 V N=(v[1]-v[0]).cross(v[2]-v[0]).unit();if(N.dot(eye-v[0])<0)N=N*(-1);
 V color={float(a.c>>16),float(a.c>>8&255),float(a.c&255)};
 float sun=sat(N.dot({-.83,.4,.39})),light=.22+.25*sat(N.z)+sun*.68;
 color=V{color.x*light,color.y*(light*.76+.12),color.z*(light*.66+.24)}+V{100,147,223}*(flash*(.3+.7*sat(N.z)));
 if(a.c==0xaaffff||a.c==0xff4317)color={float(a.c>>16)*2,float(a.c>>8&255)*2,float(a.c&255)*2};
 V fog=mix({221,139,102},{114,143,171},storm)+V{111,146,200}*flash;
 c=c-b;d=d-b;float det=c.x*d.y-c.y*d.x;if(abs(det)<.001)return;
 for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
 float u=((x-b.x)*d.y-(y-b.y)*d.x)/det,w=((y-b.y)*c.x-(x-b.x)*c.y)/det;
 if(u<0||w<0||u+w>1.00001)continue;
 if(shadow){shade[y][x]=max(shade[y][x],b.z+u*c.z+w*d.z);continue;}
 float z=1/((1-u-w)/b.z+u/(b.z+c.z)+w/(b.z+d.z));if(z>=depth[y][x])continue;
 depth[y][x]=z;V col=color;
 V q=v[0]+(v[1]-v[0])*(u*z/(b.z+c.z))+(v[2]-v[0])*(w*z/(b.z+d.z));
 V ss=sunmap(q);int sx=ss.x,sy=ss.y;
 float occ=0;
 if(sx>1&&sx<M-2&&sy>1&&sy<M-2){
 for(int j=-1;j<=1;j++)for(int k=-1;k<=1;k++)occ+=(shade[sy+j][sx+k]>q.z+.066f)*.1111f;
 occ*=sat(min({sx,sy,M-sx,M-sy})*.016);}
 if(a.p==3||a.p==4){
 float k=fb(q.x*1.7,q.y*2.6,4);
 float strata=fb(q.x*.19,q.y*.21,4);
 float layer=sinf(q.z*7+strata*5+q.x*.13);
 float grit=n(44*q.x+q.z*31,42*q.y);
 float fine=fb(q.x*9+q.z*5,q.y*9,3);
 col=col*(.18+.55*k+.48*strata+.41*fine+.31*grit+.13*layer*sat(q.z)+.09*sinf(q.x*6+q.y*13+strata*17)*sat(1-q.z));
 col=mix(col,V{67,53,58}*(.4+sun),sat((strata-.55)*4)*.52);
 if(a.p==4)col=col*(.78+.32*sat(N.z));
 float dy=q.y-pos;
 if(dy<0&&abs(abs(q.x)-1.76)<.39)col=col*(.57+.2*sinf(q.y*14));
 col=col*(1-.76*sat(2.6f-abs(q.x-.35f))*sat(3.9f-abs(dy)));
 if(dy>2&&dy<15)col=col+V{84,136,159}*(sat(1.6-abs(abs(q.x)-1.2)*5/dy)*sat((15-dy)/11));
 if(q.y>141&&abs(q.x)<32)col=col*.58;
 }
 if(a.p==1||a.p==2){
 V view=(eye-q).unit();V reflected=N*(2*N.dot(view))-view;
 float spec=powf(sat(reflected.dot({-.77,.34,.535})),25);
 float edge=powf(1-sat(N.dot(view)),3);
 if(a.c==0x123456){
 float sky=sat(reflected.z*4+.55);
 col=mix({58,31,23},{8,34,54},sky)+V{84,113,130}*(edge+.55*expf(-abs(reflected.z)*13)+.18*n(reflected.x*8,reflected.z*14));}
 else col=col+V{98,117,134}*(edge*.66+spec);
 float dirt=n(q.x*48+q.z*27,(q.y-pos)*54);
 col=col*(.92+.15*dirt)+V{61,35,20}*(sat(1.8-q.z)*dirt*.55);
 }
 if(a.c!=0xaaffff&&a.c!=0xff4317)col=mix(col,V{col.x*.33f,col.y*.46f,col.z*.69f},occ*(1-.48*flash));
if((a.p==3&&abs(q.y-86)<6&&abs(q.x)<12)||(a.p==0&&abs(q.y-144.7)<.015&&abs(q.x)<3.899&&q.z<5.19&&q.z>0)){
 int door=a.p==0;float h=door?3.9:12;
 int tx=clamp(int(1024+1024*q.x/h),0,2047),ty=clamp(int(door?1024-1024*q.z/5.2:512-(q.y-86)*1024/12),0,1023);
 auto p=tex[door][ty][tx];
 float grime=n(q.x*77,(door?q.z:q.y)*88);
 col=mix(col,V{float(p[0]),float(p[1]),float(p[2])}*((door?.85:.65)+.25*grime+.5*flash),p[3]/255.f);
 }
 if(a.p==1&&q.z>3.35)col=col*1.25f;
 buf[y][x]=mix(col,fog,1-expf(-z*(t>=11?.005:.009)));
 }}
 void render(int frame){
 t=frame/24.f;pos=6*t;if(t>19)pos=114+6*(t-19)-.5*(t-19)*(t-19);if(t>25)pos=132;
 storm=sat(t/23);flash=0;
 for(float s:{5.f,11.5f,16.f,18.f,20.5f})if(t>=s)flash+=expf(-(t-s)*6);
 V target={0,pos,1.65};lens=830;
 if(t<6){eye={-17+t*1.4f,pos-24+t,10-t*.95f};target={0,pos+6,5.1};}
 else if(t<11){float u=(t-6)/5;eye={-9+4*u,pos+4-5*u,2.1f+2*u};target={0,pos+u,2.94f+1.55f*u*u};lens=570+142*u;}
 else if(t<17){float u=(t-11)/6;eye={.1f,58+25*u,12+27*u};target={0,81+9*u,.1};lens=721;}
 else if(t<24){float u=(t-17)/7;float k=powf(1-u,2.1f)*(1+1.7*u);
 eye={-21*k,136.4f-81*k,2.67f+45*k};target={0,144.7f,2.6f+3*k};lens=650+145*(1-k);}
 else {eye={0,136.4f+.08f*(t-24),2.67};target={0,144.7,2.6};lens=795;}
  lens*=2; F=(target-eye).unit();X=F.cross({0,0,1}).unit();Z=X.cross(F);
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
 depth[y][x]=1e5;
 V ray=(F+X*((x-W*.5f)/lens)+Z*((H*.5f-y)/lens)).unit();
 float h=max(.001f,ray.z),u=ray.x/(h+.11),v=ray.y/(h+.11);
 float f=fb(u*.74+t*.083,v*.74+t*.045,8);
 float k=sat((f-.29)*2.35+storm*.29);
 V sky=mix({255,167,100},{132,167,192},storm);
 V cloud=mix({143,122,130},{9,16,36},k);
 sky=mix(sky,cloud,sat(h*4.8+k*.56-.13));
 sky=sky+V{165,198,255}*(flash*(1.1-.63*k));
 buf[y][x]=mix(sky,mix({221,139,102},{114,143,171},storm)+V{111,146,200}*flash,sat(-ray.z*16));
 }
 memset(shade,0,sizeof shade);
 shadow=true;
 for(auto &a:mesh)if(a.p!=3)tri(a);
 shadow=false;
 for(auto &a:mesh)tri(a);
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
 V a=buf[y][x];
 if(t<18&&y>H*.32){
 V ray=F+X*((x-W*.5f)/lens)+Z*((H*.5f-y)/lens);
 float haze=0;
 for(int j=0;j<8;j++){
 float d=(eye.z-.15f-j*.205f)/(-ray.z);
 if(d<0||d>depth[y][x])continue;
 V q=eye+ray*d;float lag=pos-q.y;
 if(lag<1.6||lag>18)continue;
 float width=.57+lag*.155;
 float f=n(q.x*.81+t*.25,q.y*.7-t*.65+q.z);
 haze+=sat(1-abs(abs(q.x-.08*lag)-1.75)/width)*sat(1-q.z/width)*sat(1.2-lag*.068)*f;
 }
 a=mix(a,V{194,135,103}+V{76,104,157}*flash,sat(haze*.28)*sat((25-t)/5));}
 float vign=1-.24*powf((x-1152)/1152.f,2)-.17*powf((y-486)/486.f,2);
 float grain=(n(x*1.3+t*143,y*1.8)-.5)*5;
 for(int j=0;j<3;j++)out[y][x][j]=255*sat(((&a.x)[j]*vign+grain)/255);
 }
 }
};
int main(int argc,char**argv){
 for(auto &a:noisegrid)for(auto &b:a)b=rnd();
 ifstream("fish",ios::binary).read((char*)tex[0],sizeof tex[0]);ifstream("door",ios::binary).read((char*)tex[1],sizeof tex[1]);
 ifstream file("ptmesh");Tri a;while(file>>a.p>>a.c){for(auto &v:a.v)file>>v.x>>v.y>>v.z;mesh.push_back(a);}
 vector<float> xs;for(float x=-200;x<200;x+=abs(x)<15?.5:abs(x)<65?1:2)xs.push_back(x);
 for(int i=1;i<xs.size();i++)for(float y=-50;y<315;y+=1){
 auto p=[](float x,float y){return V{x,y,height(x,y)};};
 V a=p(xs[i-1],y),b=p(xs[i],y),c=p(xs[i],y+1),d=p(xs[i-1],y+1);
 add(a,b,c,0xad7052);add(a,c,d,0xad7052);}

 for(int i=0;i<16800;i++){
 float x=rnd()*52-26,y=rnd()*205-32,s=.022+powf(rnd(),5)*(abs(x)<3?.041:abs(x)<9?.35:1.48);
 if((abs(y-86)<6&&abs(x)<12)||(abs(x)>8&&s<.18))continue;
 float h=height(x,y),r=.46+.63*rnd(),stretch=.47+.66*rnd();
 V o={x,y,h-s*.29f},top=o+V{.25f*s,0,s*r};
 V base[7],rim[7];int col=rnd()<.5?0x85604d:0x594b4a;
 for(int j=0;j<7;j++){
 float u=j*.8976+.19*rnd();V off={cosf(u)*s*stretch,sinf(u)*s,0};
 base[j]=o+off*(.8+.3*rnd());
 rim[j]=o+off*(.44+.38*rnd())+V{0,0,s*r*(.61f+.35f*rnd())};}
 for(int j=0;j<7;j++){
 int k=(j+1)%7;add(base[j],base[k],rim[j],col,4);add(rim[j],base[k],rim[k],col,4);add(rim[j],rim[k],top,col,4);}}
  #pragma omp parallel for schedule(dynamic) num_threads(7)
 for(int i=1;i<argc;i++){
 int f=atoi(argv[i]);auto p=new Frame;p->render(f);ofstream("pt/"+to_string(f),ios::binary).write((char*)p->out,sizeof p->out);delete p;}
}
