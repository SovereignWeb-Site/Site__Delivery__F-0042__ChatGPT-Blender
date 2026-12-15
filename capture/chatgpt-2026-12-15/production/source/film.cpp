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
const int W=1152,H=486;
struct Tri{int p,c;V v[3];};vector<Tri> mesh;
float rnd(){return rand()/float(RAND_MAX);}
float height(float x,float y){return sat((abs(x)-4)/28)*(.06+powf(sat((abs(x)-8)/75),1.4)*21)*powf(fb(x*.028,y*.028)*1.6,2)+.055*n(x,y);}
void add(V a,V b,V c,int color,int p=3){mesh.push_back({p,color,{a,b,c}});}
struct Frame{
 V buf[H][W],eye,F,X,Z;float depth[H][W],lens,t,pos,flash,storm;unsigned char out[H][W][3];
 V project(V v){v=v-eye;float d=v.dot(F);return{W*.5f+lens*v.dot(X)/d,H*.5f-lens*v.dot(Z)/d,d};}
 void tri(Tri a){
 V *v=a.v;
 if(a.p==2)for(int i=0;i<3;i++){
 float y=roundf(v[i].y/2)*2,d=v[i].y-y,z=v[i].z-.8,u=-pos/.8;
 v[i].y=y+d*cosf(u)-z*sinf(u);v[i].z=.8+d*sinf(u)+z*cosf(u);}
 if(a.p==1||a.p==2)for(int i=0;i<3;i++){v[i].y+=pos;v[i].z+=.025*sinf(pos*2);}
 V b=project(v[0]);if(b.z<.05)return;
 V c=project(v[1]),d=project(v[2]);if(min(c.z,d.z)<.05)return;
 int x0=max(0,int(min({b.x,c.x,d.x}))),x1=min(W-1,int(max({b.x,c.x,d.x})));
 int y0=max(0,int(min({b.y,c.y,d.y}))),y1=min(H-1,int(max({b.y,c.y,d.y})));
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
 float z=b.z+u*c.z+w*d.z;if(z>=depth[y][x])continue;
 depth[y][x]=z;V col=color;
 if(a.p==3){
 V q=v[0]+(v[1]-v[0])*u+(v[2]-v[0])*w;
 float k=fb(q.x*1.7,q.y*2.6,4);
 col=col*(.53+.82*k+.35*n(q.x*.24,q.y*.39));
 float dy=q.y-pos;
 if(dy<0&&abs(abs(q.x)-1.76)<.39)col=col*(.57+.2*sinf(q.y*14));
 col=col*(1-.76*sat(2.6f-abs(q.x-.35f))*sat(3.9f-abs(dy)));
 if(dy>2&&dy<15)col=col+V{84,136,159}*(sat(1.6-abs(abs(q.x)-1.2)*5/dy)*sat((15-dy)/11));
 if(q.y>141&&abs(q.x)<32)col=col*.58;
 }
 buf[y][x]=mix(col,fog,1-expf(-z*.008));
 }}
 void render(int frame){
 t=frame/24.f;pos=6*t;if(t>19)pos=114+6*(t-19)-.5*(t-19)*(t-19);if(t>25)pos=132;
 storm=sat(t/23);flash=0;
 for(float s:{5.f,11.5f,16.f,20.5f,24.f})if(t>=s)flash+=expf(-(t-s)*6);
 V target={0,pos,1.65};lens=830;
 if(t<6){eye={-17+t*1.4f,pos-24+t,10-t*.95f};target={0,pos+6,5.1};}
 else if(t<12){eye={-8.6f,pos+6-(t-6)*1.45f,1.04f+(t-6)*.24f};lens=674;}
 else if(t<18){eye={4.5f-(t-12)*.63f,pos-10,3.3f};target={0,pos+10,3.25f};lens=645;}
 else if(t<23){eye={-8,pos-15,2.65};target={0,150,13};lens=587;}
 else {eye={6-(t-23)*.52f,pos-14,4.6f+(t-23)*.3f};target={0,149,5.7};lens=578;}
 F=(target-eye).unit();X=F.cross({0,0,1}).unit();Z=X.cross(F);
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
 buf[y][x]=sky;
 }
 for(auto &a:mesh)tri(a);
 for(int y=0;y<H;y++)for(int x=0;x<W;x++){
 V a=buf[y][x];float vign=1-.24*powf((x-576)/576.f,2)-.17*powf((y-243)/243.f,2);
 float grain=(n(x*1.3+t*143,y*1.8)-.5)*9;
 for(int j=0;j<3;j++)out[y][x][j]=255*sat(((&a.x)[j]*vign+grain)/255);
 }
 }
};
int main(int argc,char**argv){
 for(auto &a:noisegrid)for(auto &b:a)b=rnd();
 ifstream file("mesh");Tri a;while(file>>a.p>>a.c){for(auto &v:a.v)file>>v.x>>v.y>>v.z;mesh.push_back(a);}
 vector<float> xs;for(float x=-200;x<200;x+=abs(x)<12?1:abs(x)<45?2:4)xs.push_back(x);
 for(int i=1;i<xs.size();i++)for(float y=-50;y<370;y+=2){
 auto p=[](float x,float y){return V{x,y,height(x,y)};};
 V a=p(xs[i-1],y),b=p(xs[i],y),c=p(xs[i],y+2),d=p(xs[i-1],y+2);
 add(a,b,c,0xad7052);add(a,c,d,0xad7052);}
 for(int i=0;i<5400;i++){
 float x=rnd()*65-32,y=rnd()*220-35,s=.04+powf(rnd(),4)*(abs(x)<3?.05:abs(x)<7?.35:1.55);
 V o={x,y,height(x,y)-s*.17f},top=o+V{.22f*s,0,s*(.4f+rnd())};
 if(s>.1){V l=o+V{0,0,s*.21f};add(l+V{-s,0,0},l+V{0,s,0},l+V{2*s,-s,0},0x342935,4);add(l+V{-s,0,0},l+V{0,-s,0},l+V{2*s,-s,0},0x342935,4);}for(int j=0;j<5;j++){auto r=[&](int i){return o+V{cosf(i*1.257f)*s,sinf(i*1.257f)*s,0};};add(r(j),r(j+1),top,0x614941,4);}}
 #pragma omp parallel for schedule(dynamic) num_threads(7)
 for(int i=1;i<argc;i++){
 int f=atoi(argv[i]);auto p=new Frame;p->render(f);ofstream("raw/"+to_string(f),ios::binary).write((char*)p->out,sizeof p->out);delete p;}
}
