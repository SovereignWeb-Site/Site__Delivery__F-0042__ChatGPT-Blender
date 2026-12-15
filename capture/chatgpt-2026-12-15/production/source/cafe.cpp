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
#include <omp.h>
float sat(float x){return min(1.f,max(0.f,x));}
float smooth(float x){x=sat(x);return x*x*(3-2*x);}
const int W=1920,H=810;
unsigned char screens[126][512][1024][3],door[1024][2048][4];
struct Bird{int p,c;V v[3];};vector<Bird> bird;
const int C=0xffead2,D=0x152032,G=0xffbd44,B=0x1562ca,R=0xe02931,T=0x974627,A=0x71371f;
V rgb(int c){return{float(c>>16),float(c>>8&255),float(c&255)};}
struct Scene{
 V eye,F,X,U;float lens,t,slide,dip;int screen;
 float zbuf[H][W];unsigned char pix[H][W][3];
 V project(V a){a=a-eye;float z=a.dot(F);return{960+lens*a.dot(X)/z,405-lens*a.dot(U)/z,z};}
 void tri(V a,V b,V c,int mat){
 V p=project(a),q=project(b),r=project(c);
 if(min({p.z,q.z,r.z})<.012)return;
 int i=max(0,int(min({p.x,q.x,r.x}))),j=min(W-1,int(max({p.x,q.x,r.x}))),k=max(0,int(min({p.y,q.y,r.y}))),l=min(H-1,int(max({p.y,q.y,r.y})));if(i>j||k>l)return;
 V n=(b-a).cross(c-a).unit();if(n.dot(eye-a)<0)n=n*(-1);
 q=q-p;r=r-p;float det=q.x*r.y-r.x*q.y;if(abs(det)<.002)return;
 V color=rgb(mat);
 float light=.52+.4f*sat(n.dot({-.55,-.51,.66}))+.22f*sat(n.z);
 V view=(eye-a).unit(),ref=n*(2*n.dot(view))-view;
 float shine=powf(sat(ref.dot({-.43,-.55,.71})),18);
 color=V{color.x*light,color.y*light*.94f,color.z*light*.89f}+V{92,73,51}*shine+V{10,28,54}*sat(n.y);
 if(mat==0xfff594)color={255,250,183};
 if(mat==0x392713)color=V{50,23,11}+V{188,83,18}*sat(.55f+ref.z*.65f)+V{244,226,175}*shine+V{40,72,100}*sat(ref.y);
 for(int y=k;y<=l;y++)for(int x=i;x<=j;x++){
 float u=((x-p.x)*r.y-(y-p.y)*r.x)/det,v=((y-p.y)*q.x-(x-p.x)*q.y)/det;
 if(u<-.00001||v<-.00001||u+v>1.00001)continue;
 float z=1/((1-u-v)/p.z+u/(p.z+q.z)+v/(p.z+r.z));if(z>=zbuf[y][x])continue;
 zbuf[y][x]=z;V col=color;
 if(mat<0){
 V h=a+(b-a)*(u*z/(p.z+q.z))+(c-a)*(v*z/(p.z+r.z));
 if(mat==-1){
 int tx=clamp(int(1024+1024*(h.x-copysignf(slide,h.x))/3.9),0,2047),ty=clamp(int(1024-1024*h.z/5.2),0,1023);
 auto w=door[ty][tx];col={float(w[0]),float(w[1]),float(w[2])};}
 else if(mat==-2||mat==-3){
 float e=mat==-2?h.x:h.x+h.y,f=mat==-2?h.y:h.z;
 float s=mat==-2?1.45:3.2;
 float m=e*s-floorf(e*s),o=f*s-floorf(f*s);
 col=mat==-2?rgb((int(floorf(e*s)+floorf(f*s))&1)?0x975c45:0xf4cfa0):rgb(abs(abs(m-.5)+abs(o-.5)-.32)<.08||hypotf(m-.5,o-.5)<.105?0x15589c:0xe2dfbd);
 if(m<.028||o<.028)col=rgb(0x514843);
 col=col*(.63+.23*cosf(e*1.24)*cosf(f*1.24)+.16*sinf(f*2));}
 else{
 int id=-mat-10;
 float cx=id==0?0:id==1?-3:id==2?3:id==3?-4.47:4.47;
 float cz=id==0?3.39:id<=2?3.46:3.48;
 float w=id==0?3:id<=2?1.6:1.31;
 auto px=screens[id==0?screen:121+id][clamp(int(256-512*(h.z-cz)/w),0,511)][clamp(int(512+512*(h.x-cx)/w),0,1023)];
 col={float(px[0]),float(px[1]),float(px[2])};}
 }
 float vign=1-.13*powf((x-960)/960.f,2)-.13*powf((y-405)/405.f,2);
 for(int g=0;g<3;g++)pix[y][x][g]=min(255.f,(&col.x)[g]*vign);
 }}
 void quad(V a,V b,V c,V d,int m){tri(a,b,c,m);tri(a,c,d,m);}
 void box(V p,V s,int m){
 V x={s.x,0,0},y={0,s.y,0},z={0,0,s.z};
 for(float i:{-1.f,1.f}){
 V a=p+x*i,b=p+y*i,c=p+z*i;
 quad(a-y-z,a+y-z,a+y+z,a-y+z,m);quad(b-x-z,b+x-z,b+x+z,b-x+z,m);quad(c-x-y,c+x-y,c+x+y,c-x+y,m);}}
 void panel(float x,float y,float z,float w,float h,int m){quad({x-w,y,z-h},{x+w,y,z-h},{x+w,y,z+h},{x-w,y,z+h},m);}
 void cylinder(V a,V b,float w,float h,int m,int N=20){
 V f=(b-a).unit(),x=f.cross(abs(f.x)>.9?V{0,1,0}:V{1,0,0}).unit(),y=f.cross(x);
 V last=x;
 for(int j=1;j<=N;j++){float u=j*6.283185/N;V d=x*cosf(u)+y*sinf(u);
 quad(a+last*w,b+last*h,b+d*h,a+d*w,m);tri(a,a+last*w,a+d*w,m);tri(b,b+last*h,b+d*h,m);last=d;}}
 void cyl(float x,float y,float z,float r,float h,int m){cylinder({x,y,z},{x,y,z+h},r,r,m);}
 void ball(V p,V s,int m,int N=16){
 auto point=[&](int j,int k){float a=j*6.283185/N,b=k*6.283185/N-1.570796;return p+V{s.x*cosf(a)*cosf(b),s.y*sinf(a)*cosf(b),s.z*sinf(b)};};
 for(int j=0;j<N;j++)for(int k=0;k<N/2;k++)quad(point(j,k),point(j+1,k),point(j+1,k+1),point(j,k+1),m);}
 void coffee(float x,float y,float z,float s){
 cyl(x,y,z,.31*s,.03,C);cylinder({x,y,z+.03f},{x,y,z+.03f+.32f*s},.134*s,.203*s,C,32);
 cyl(x,y,z+.031+.32*s,.178*s,.004,0x491f0a);
 cyl(x,y,z+.036+.32*s,.152*s,.003,0x210f09);
 for(int j=0;j<12;j++){float u=j*6.283/12;ball({x+s*(.207f+.098f*cosf(u)),y,z+s*(.208f+.096f*sinf(u))},{.033,.033,.033},C,8);}
 }
 void human(float x,float y,int team,float angle,int id){
 V base={x,y,0},right={cosf(angle),-sinf(angle),0},front={sinf(angle),cosf(angle),0};
 auto p=[&](float a,float b,float z){return base+right*a+front*b+V{0,0,z};};
 float bob=.034*sinf(t*3+id)+.14*smooth((t-35)*3)*smooth((38-t)*2);
 for(int i:{-1,1}){
 cylinder(p(.19*i,0,.17),p(.2*i,0,.98),.144,.17,C);
 ball(p(.2*i,.06,.14),{.18,.25,.14},D);
 cylinder(p(.2*i,0,.32),p(.2*i,0,.41),.16,.16,team);}
 ball(p(0,0,1.16+bob),{.42,.36,.56},C);
 cyl(x,y,1.54+bob,.374,.12,D);
 V helmet=p(0,0,1.97+bob);float turn=id==0?1.91f*smooth((t-45)*.9)*smooth((50.25-t)*1.3):0;V look={sinf(angle+turn),cosf(angle+turn),0};
 ball(helmet,{.465,.465,.459},C,24);ball(helmet+look*.22,{.394,.394,.351},D,24);ball(helmet+look*.246,{.377,.377,.32},0x392713,28);
 cyl(x,y,1.48+bob,.424,.112,team);
 for(int j=0;j<6;j++)cylinder(p(-.2,.32,1.5+bob-.085*j),p(-.2,.32,1.416+bob-.085*j),.071,.071,j%2?C:team);
 for(int i:{-1,1}){
 ball(p(i*.45,0,1.97+bob),{.086,.085,.145},team);
 float up=smooth((t-35.3-id*.04)*3)*smooth((38-t)*2);
 V a=p(i*.39,0,1.38+bob),b=p(i*.58,.14,1.04+up*.73+bob),c=p(i*.54,.43,1.22+up*1.04+bob);
 if(id==0&&i==1){float v=smooth((t-49.7)*1.5);b=b+V{0,.26,.53}*v;c=c+V{.11,.63,.78}*v;}
 cylinder(a,b,.165,.14,C);ball(b,{.148,.148,.148},D);cylinder(b,c,.139,.117,C);
 cylinder(a,a*.64+b*.36,.173,.163,team);ball(c,{.13,.134,.137},D);
 }
 V pack=p(0,-.34,1.13+bob);
 box(pack,{.254,.145,.335},D);box(pack+V{0,-.14,0},{.215,.024,.265},C);
 for(int j=0;j<3;j++)box(pack+V{0,-.17f,.14f-j*.068f},{.157,.02,.017},team);
 }
 void room(){
 for(int y=-1;y<12;y++){
 quad({-6.f,y*1.f,0},{6.f,y*1.f,0},{6.f,y+1.f,0},{-6.f,y+1.f,0},-2);
 box({0,y+.5f,5.36},{6,.51,.16},A);
 for(float x:{-6.f,6.f}){
 box({x,y+.5f,1.3},{.05,.51,1.3},-3);
 box({x,y+.5f,3.9},{.05,.51,1.3},0xffb755);
 box({x,y+.5f,2.6},{.1,.51,.09},A);}
 }
 box({0,12.13,2.6},{6,.13,2.6},-3);
 box({0,11.84,3.39},{3.09,.11,1.59},D);panel(0,11.722,3.39,3,1.5,-10);
 for(float i:{-1.f,1.f}){
 panel(4.47*i,11.85,3.48,1.31,.655,i<0?-13:-14);
 panel(3*i,6.01,3.46,1.6,.8,i<0?-11:-12);
 box({3*i,6.05,3.46},{1.64,.03,.84},A);
 for(float x:{1.6f,4.4f})cyl(x*i,6.06,4.25,.023,1,D);
 for(float y:{2.f,8.2f,10.9f}){
 float x=i*3.83;
 cyl(x,y,4.54,.029,.77,D);cylinder({x,y,4.36},{x,y,4.7},.46,.13,0xd67324);
 cyl(x,y,4.33,.399,.033,0xfff594);}
 box({i*5.34f,7,.6},{.56,4.8,.6},A);
 box({i*5.34f,7,1.23},{.64,4.86,.062},C);
 for(int j=0;j<15;j++){
 float y=3+j*.52;int m=j%2?0x1e6941:0x8a2519;
 cyl(5.35*i,y,1.31,.104,.41,m);cyl(5.35*i,y,1.7,.049,.18,m);cyl(5.35*i,y,1.44,.108,.13,G);}
 }
 for(int j=0;j<7;j++){
 float x=-2.57f+j*.84f;
 human(x,8.95+.32*sin(j*2),j%2?B:R,-x*.24,j+1);}
 human(-1.56,6.7,R,.56,0);human(1.68,6.86,B,-.46,9);
 for(float x:{-3.5f,3.5f}){
 cyl(x,7.6,0,.16,1.12,D);cyl(x,7.6,1.12,.817,.09,T);
 coffee(x,7.6,1.21,.77);}
 cyl(-2.22,4,.02,.201,1.06,A);cyl(-2.22,4,.05,.69,.1,D);
 cyl(-2.22,4,1,1.68,.138,A);cyl(-2.22,4,1.138,1.68,.046,0xe39c56);
 coffee(-1.63,3.94,1.19,1.04);
 cyl(-2.24,3.31,1.19,.426,.038,C);cyl(-2.24,3.31,1.228,.348,.018,B);
 cylinder({-2.24,3.31,1.246},{-2.24,3.31,1.437},.214,.314,0xbd591c,40);
 for(int i=0;i<32;i++){
 float a=i*.19635;float x=cosf(a),y=sinf(a);
 cylinder({-2.24f+.216f*x,3.31f+.216f*y,1.26},{-2.24f+.307f*x,3.31f+.307f*y,1.44},.018,.031,i%3?0xe99228:0xffb436,7);}
 ball({-2.24,3.31,1.435},{.29,.29,.066},0xffc127,28);
 for(int j=0;j<21;j++){
 float r=.232*sqrtf(j/21.f),u=2.4*j;ball({-2.24f+r*cosf(u),3.31f+r*sinf(u),1.438f+.066f*sqrtf(1-r*r/.0841f)},{.016f+.01f*(j%4),.034,.006},j%2?0x903913:0xb95613,8);}
 for(auto a:bird){
 for(auto &v:a.v){float x=(v.y-1.34)*.68,z=(v.z-3.31)*.68;
 float r=z<.133?0:dip;v={-2.91f+x*cosf(r)+z*sinf(r),4+v.x*.68f,1.19f+z*cosf(r)-x*sinf(r)};}
 tri(a.v[0],a.v[1],a.v[2],a.c);}
 if(eye.y<-.05){
 for(float i:{-1.f,1.f}){
 box({i*5.9f,0,2.6},{2,.12,2.6},0x333c4c);
 box({i*4.04f,-.18,2.6},{.16,.1,2.6},0xdb6320);
 panel(i*(1.95+slide),-.01,2.6,1.95,2.6,-1);
 if(slide>.001)box({i*slide,-.04,2.6},{.018,.034,2.6},G);}
 box({0,0,5.48},{6,.19,.28},D);}
 }
 void frame(int id){
 t=id/24.f;slide=3.92*smooth((t-26.34)/3.15);
 screen=t>=51.95?(t<56.85?120:121):int(t*24)%120;
 dip=.746*smooth((t-40.38)*1.7)*smooth((42.68-t)*1.7);
 V aim;float u;
 if(t<33.5){u=smooth((t-27.6)/6.3);eye={0,-8.13f+13.9f*u,2.67f-.25f*u};aim={0,9,2.57f+.51f*u};lens=1325-397*u;}
 else if(t<38.5){u=(t-33.5)/5;eye={-1.12f+2.1f*u,6.98f+.54f*u,2.63f+.15f*u};aim={0,11.6,3.06};lens=835+43*u;}
 else if(t<45){u=(t-38.5)/6.5;eye={-2.96f+1.51f*u,.68f+.41f*u,2.39f+.49f*u};aim={-2.36,3.89,1.77};lens=1160;}
 else if(t<51.9){u=(t-45)/6.9;eye={.1f-.84f*u,4.25f+.57f*u,2.01f+.09f*u};aim={-1.54,7.2,1.93};lens=1180;}
 else {u=smooth((t-51.9)/3.4);eye={0,7.28f+1.13f*u,3.08f+.24f*u};aim={0,11.72f,3.37};lens=865;}
 F=(aim-eye).unit();X=F.cross({0,0,1}).unit();U=X.cross(F);
 fill_n(&zbuf[0][0],W*H,999.f);memset(pix,19,sizeof pix);room();
 }
};
int main(int argc,char**argv){
 ifstream("door",ios::binary).read((char*)door,sizeof door);
 ifstream("screens",ios::binary).read((char*)screens,sizeof screens);
 ifstream f("galo");Bird a;while(f>>a.p>>a.c){for(auto &v:a.v)f>>v.x>>v.y>>v.z;bird.push_back(a);}
 #pragma omp parallel for num_threads(6) schedule(dynamic)
 for(int j=1;j<argc;j++){
 int i=atoi(argv[j]);Scene *s=new Scene;s->frame(i);ofstream("inside/"+to_string(i),ios::binary).write((char*)s->pix,sizeof s->pix);delete s;}
}
