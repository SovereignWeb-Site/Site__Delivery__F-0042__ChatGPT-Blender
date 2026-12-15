% SAGRES — 17 Years of Silence
% PrompTugal.news · Technical production guide

![The Galo at Café Sagres](images/Galo.jpg)

**60 seconds · 24 fps · 1,440 frames · 1920 × 810 · stereo**

The film began with a rover crossing an alien landscape. By the fourth cut, the central technical problem was how to fly through a door created in one renderer and arrive in a café created in another. This edition follows all 30 sections of the original explanation, with excerpts from the actual production files. All illustrations and source links work offline after extraction.

# 1. Technical architecture

Blender 4.3.2 and Python generated geometry. C++ projected and shaded it on the CPU. Pillow drew textures, lightning and broadcast graphics. NumPy and SciPy synthesised and mixed audio, Flite generated speech, and FFmpeg encoded the result. No Unreal installation, GPU, stock footage, downloaded 3D models or generative video service was used. The environment reported nine available CPU cores and about 9.7 GiB of memory.

![The production pipeline](diagrams/pipeline.svg)

# 2. Four productions and the final storyboard

The first SAGRES established the rover, weather and research station. Enhanced Edition improved geometry, material shading, shadows and terrain. Fui ao Café added Portuguese humour and an aerial reveal. The last cut opened the station and gave the 17-year silence a payoff.

Time | Shot | Method
:---|:---|:---
00–06 | Mars crossing | Tracking camera
06–11 | Galo reveal | Camera moves up and in
11–17 | Giant sardine | Elevated aerial shot
17–24 | Approach | Descending camera and changing focal length
24–26 | Graffiti | World-space texture mapping
26–30 | Doors open | Two sliding panels
30–34 | Interior | Forward camera move
34–38 | Benfica versus Porto | Animated texture
38–45 | Coffee break | Pivoted geometry
45–52 | Captain | Helmet turn and pointing gesture
52–60 | VAR | Two timed graphics and narration

# 3. Building the rover in Blender

The model uses boxes for the chassis, windows and equipment, cylinders for wheels, supports and sensors, and icospheres for rounded details. Applying scale before bevels keeps an edge treatment consistent on a stretched object. Two sides multiplied by three axle positions create six wheels. Nested angular loops add spokes, hubs and tread blocks. Rails, luggage, lights, a camera mast and glass make the vehicle legible at different distances.

[rover.py](source/rover.py) · lines 8–22

```python
def obj(p,s,c=W,kind=0,rot=(0,0,0),bev=0):
 op=[b.ops.mesh.primitive_cube_add,b.ops.mesh.primitive_cylinder_add,b.ops.mesh.primitive_ico_sphere_add][kind]
 op(location=p,rotation=rot,**([{},dict(vertices=32),dict(subdivisions=2)][kind]))
 a=b.context.object;a.scale=s
 if bev:
  b.ops.object.transform_apply(location=False,rotation=False,scale=True)
  mod=a.modifiers.new('edge','BEVEL');mod.width=bev;mod.segments=3
  b.ops.object.modifier_apply(modifier=mod.name)
 b.context.view_layer.update()
 a.data.calc_loop_triangles()
 v=[a.matrix_world@x.co for x in a.data.vertices]
 for t in a.data.loop_triangles:
  print(part,int(c,16),*(round(q,4) for i in t.vertices for q in v[i]),file=f)
def rod(a,z,w,c):
 d=Vector(z)-Vector(a);obj((Vector(a)+Vector(z))/2,(w,w,d.length/2),c,1,d.to_track_quat('Z','Y').to_euler())
```

![The original and upgraded rover at the same instant](images/Sagres-Comparison.jpg)

The combined rover and station grew from 15,253 to 46,752 triangles, slightly more than triple the original count.

# 4. The custom rendering engine

A CPU path tracer would have made repeated previews expensive. A software rasteriser gave direct control over projection, shading, shadows, memory, animation and atmospheric effects. Blender's mesh exporter triangulates each object and applies its world transform. Each text record holds a part ID, integer RGB colour and nine coordinates for three vertices. The runtime can therefore animate groups without running Blender for every frame.

![Geometry to image](diagrams/raster.svg)

ID | Group | Motion
:---|:---|:---
0 | Station | Fixed
1 | Vehicle and attachments | Translation and small vertical movement
2 | Wheels | Local rotation followed by translation
3 | Terrain | Fixed with procedural shading
4 | Rocks | Fixed with separate shading

# 5. Vector mathematics and perspective

The camera has an eye C, a target and a focal length f in pixels. Normalising target minus C gives forward F. Crossing F with world up and normalising gives right R. Crossing R with F gives camera up U. Recomputing these vectors lets the camera move while continuing to look at a target.

[pt.cpp](source/pt.cpp) · lines 3–10

```cpp
struct V{float x,y,z;
 V operator+(V b)const{return{x+b.x,y+b.y,z+b.z};}
 V operator-(V b)const{return{x-b.x,y-b.y,z-b.z};}
 V operator*(float b)const{return{x*b,y*b,z*b};}
 float dot(V b){return x*b.x+y*b.y+z*b.z;}
 V cross(V b){return{y*b.z-z*b.y,z*b.x-x*b.z,x*b.y-y*b.x};}
 V unit(){return *this*(1/sqrtf(dot(*this)+1e-12));}
};
```

For a world point P, let V = P − C and d = V · F. The pinhole projection is

    screen x = W/2 + f (V · R) / d
    screen y = H/2 − f (V · U) / d

The minus sign accounts for image rows increasing downwards. Doubling distance halves apparent size for fixed transverse coordinates.

[pt.cpp](source/pt.cpp) · lines 33–33

```cpp
 V project(V v){v=v-eye;float d=v.dot(F);return{W*.5f+lens*v.dot(X)/d,H*.5f-lens*v.dot(Z)/d,d};}
```

# 6. Rasterisation and depth testing

Each projected triangle defines a rectangular pixel range. The inner loop tests barycentric weights. A point P = (1−u−v)A + uB + vC is inside when u and v are non-negative and their sum is at most one. At each covered pixel, the nearest surface wins the depth test. This handles a wheel hiding a rock or a helmet obscuring the television.

Screen-space weights cannot directly interpolate arbitrary 3D positions. Interpolating reciprocal depth and dividing by the result recovers perspective-correct coordinates for shading and textures. The shadow pass uses its own orthographic depth calculation.

[pt.cpp](source/pt.cpp) · lines 55–62

```cpp
 c=c-b;d=d-b;float det=c.x*d.y-c.y*d.x;if(abs(det)<.001)return;
 for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){
 float u=((x-b.x)*d.y-(y-b.y)*d.x)/det,w=((y-b.y)*c.x-(x-b.x)*c.y)/det;
 if(u<0||w<0||u+w>1.00001)continue;
 if(shadow){shade[y][x]=max(shade[y][x],b.z+u*c.z+w*d.z);continue;}
 float z=1/((1-u-w)/b.z+u/(b.z+c.z)+w/(b.z+d.z));if(z>=depth[y][x])continue;
 depth[y][x]=z;V col=color;
 V q=v[0]+(v[1]-v[0])*(u*z/(b.z+c.z))+(v[2]-v[0])*(w*z/(b.z+d.z));
```

# 7. Generating Mars

![The rover and layered canyon walls](images/v83.jpg)

A grid samples z = h(x,y). A fixed noise table and repeatable placement sequence keep formations stable across frames. The fractional Brownian motion approximation sums successively finer layers of smooth noise. Rotating the coordinates between layers reduces visible grid alignment. The first weight is 0.53 and each following weight is multiplied by 0.51.

[pt.cpp](source/pt.cpp) · lines 19–28

```cpp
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
```

A distance factor clamps (|x|−9)/55 to the interval from zero to one. That suppresses mountains down the centre of the route. Smaller terms add strata, hills and dust. The grid is denser near the rover. The rock pass considers 16,800 placements, discards some small or obstructive candidates and constructs irregular seven-sided bases, offset rims and asymmetric peaks.

[pt.cpp](source/pt.cpp) · lines 164–176

```cpp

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
```

# 8. Light, shadow and atmosphere

A face normal comes from normalising (B−A) × (C−A). A clamped dot product between that normal and the sun direction approximates diffuse illumination. Ambient and upward-facing contributions keep detail on surfaces facing away from the sun. Reflections on the cabin use the view direction and normal to approximate sky and ground colour.

![The shadow test](diagrams/shadow.svg)

A second projection deposits heights in a 2304 × 2304 sun-space map. For each visible surface, nine nearby samples estimate the fraction of sunlight blocked. A small bias helps prevent surfaces shadowing themselves. The renderer blends occluded areas towards cooler colours. A separate ground term darkens the area under the vehicle.

[pt.cpp](source/pt.cpp) · lines 63–69

```cpp
 V ss=sunmap(q);int sx=ss.x,sy=ss.y;
 float occ=0;
 if(sx>1&&sx<M-2&&sy>1&&sy<M-2){
 for(int j=-1;j<=1;j++)for(int k=-1;k<=1;k++)occ+=(shade[sy+j][sx+k]>q.z+.066f)*.1111f;
 occ*=sat(min({sx,sy,M-sx,M-sy})*.016);}
 if(a.p==3||a.p==4){
 float k=fb(q.x*1.7,q.y*2.6,4);
```

Fog blends the surface towards an atmospheric colour with weight 1 − exp(−kd). Increasing distance hides fine contrast first. The atmospheric colour shifts from warm dust to cool grey-blue as the storm advances.

# 9. Rover motion and dust

Time is frame number divided by 24. Position increases at six scene units per second until second 19. With τ = t − 19, the braking segment is 114 + 6τ − ½τ². At second 25 the speed reaches zero and the position holds at 132. Each wheel rotates locally by −s/0.8 radians before chassis translation, using travelled distance s and wheel radius 0.8.

[pt.cpp](source/pt.cpp) · lines 39–43

```cpp
 V *v=a.v;
 if(a.p==2)for(int i=0;i<3;i++){
 float y=roundf(v[i].y/2)*2,d=v[i].y-y,z=v[i].z-.8,u=-pos/.8;
 v[i].y=y+d*cosf(u)-z*sinf(u);v[i].z=.8+d*sinf(u)+z*cosf(u);}
 if(a.p==1||a.p==2)for(int i=0;i<3;i++){v[i].y+=pos;v[i].z+=.025*sinf(pos*2);}
```

The ground shader darkens bands behind the tyres. Dust uses a handful of samples along each selected camera ray. Height, lateral distance from the tracks, distance behind the rover and moving noise set opacity. The enhanced version fades the plume as the rover slows. The Portuguese cut restricts the effect to earlier shots.

[pt.cpp](source/pt.cpp) · lines 136–147

```cpp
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
```

# 10. Electrical storm

![Lightning over the approach](images/ptshot437.jpg)

Each camera ray selects sky coordinates. Eight layers of moving noise create the cloud field. A time-dependent storm parameter changes the palette. Timed exponential flashes brighten geometry and sky together.

[pt.cpp](source/pt.cpp) · lines 117–127

```cpp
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
```

The compositor repeatedly splits a bolt into smaller segments and randomly displaces the midpoints. Selected vertices sprout thinner branches. A deterministic seed keeps the shape stable over the flash. Blurred copies create a halo. Filtered low-frequency rumble and sharp transients provide delayed thunder. Several lighting pulses share the storm sequence with only two explicit bolt overlays in the Portuguese cut.

[ptpost.py](source/ptpost.py) · lines 12–30

```python
 for f,x,y in [(120,215,54),(432,240,42)]:
  if 0<=i-f<10:
   r=random.Random(f)
   b=Image.new('RGB',size);d=ImageDraw.Draw(b)
   def bolt(x,y,u,v,w):
    p=[(x,y),(u,v)]
    for _ in range(5):
     q=[]
     for (j,k),(l,m) in zip(p,p[1:]):
      z=math.hypot(j-l,k-m)*.22
      q.extend([(j,k),((j+l)/2+r.uniform(-z,z),(k+m)/2+r.uniform(-z,z))])
     p=q+[p[-1]]
    d.line([(2*j,2*k) for j,k in p],(210,232,255),2*w)
    if w>1:
     for j,k in p[5:27:4]:bolt(j,k,j+r.uniform(-95,95),k+r.uniform(15,55),1)
   bolt(x+(210 if f!=276 else -63),-16,x,y,3)
   if f==492:bolt(1056,-4,885,85,2)
   b=ImageChops.add(b,ImageChops.add(b.filter(ImageFilter.GaussianBlur(10)),b.filter(ImageFilter.GaussianBlur(34)),.32))
   a=ImageChops.add(a,b,1+[0,.1,.4,0,.2,.5,1,2,4,7][i-f])
```

# 11. Galo de Barcelos

![The roof-mounted ceramic investigator](images/ptshot243.jpg)

The reusable bird has 21,440 triangles. A parametric ellipsoid uses x = a cos(u) cos(v), y = b sin(u) cos(v), z = c sin(v). The implementation chooses axes to suit the rover, rotates each part, samples the surface and turns each quad into a pair of triangles.

[portugal.py](source/portugal.py) · lines 7–16

```python
def ball(y,z,w,h,c,x=0,b=None,r=0):
 if b==None:b=w*.7
 def p(i,j):
  u=i*pi/8;v=j*pi/10-pi/2
  a=w*sin(u)*cos(v);d=h*sin(v)
  return [round(k,4) for k in (x+b*cos(u)*cos(v),1.34+y+a*cos(r)-d*sin(r),3.31+z+a*sin(r)+d*cos(r))]
 for i in range(16):
  for j in range(10):
   a,l,m,n=p(i,j),p(i+1,j),p(i+1,j+1),p(i,j+1)
   for v in [a+l+m,a+m+n]:print(1,int(c,16),*v,file=f)
```

Elongated forms build a black body and tail, red comb, yellow beak and feet. Two opposing red ellipsoids form the heart. Trigonometric placement distributes coloured dots around the wing. Changing scale, orientation and origin brings the same mesh into the café.

[portugal.py](source/portugal.py) · lines 27–36

```python
for j in range(4):ball(.17+j*.19,1.94+.1*sin(j),.135,.22,red,r=.3-j*.18)
for s in [-1,1]:
 ball(.592,1.699,.088,.089,white,.217*s,.025)
 ball(.61,1.7,.046,.046,black,.241*s,.015)
 ball(-.05,.877,.44,.327,green,.35*s,.106)
 ball(-.05,.877,.386,.285,black,.399*s,.076)
 for i in [-1,1]:ball(-.05+.082*i,.88,.104,.195,red,.468*s,.025,-i*.587)
 for i in range(12):
  u=i*pi/6;ball(-.05+.316*cos(u),.876+.222*sin(u),.026,.026,[white,yellow][i%2],.461*s,.02)
 for i in range(3):ball(-.88+i*.071,1.55-i*.17,.087,.153,[red,blue,yellow][i],.164*s,.04,.68)
```

# 12. Sardines and graffiti

![Área 51 Sardinhas on Mars](images/ptshot301.jpg)

Pillow combines polygons, arcs, ellipses and type into two 2048 × 1024 RGBA textures. The fish is centred around world y = 86. Its horizontal coordinate is (x+12)/24 and the vertical image coordinate is (92−y)/12. Using a world-space position for each visible point anchors the fish as the drone rises. Alpha lets the ground show through outside the design.

![The message on the station door](images/ptshot612.jpg)

The door uses metal strips, rivets, hazard stripes, Caveat handwriting, paint runs, a cup and a miniature sardine. “Fui ao café. Volto já!” means “Gone for coffee. Back soon!” It connects the mission to the interior reveal.

[portugal.py](source/portugal.py) · lines 67–85

```python
 d.line((0,j+6,2048,j+6),fill='#40556a',width=3)
 for i in (20,2026):d.ellipse((i,j+20,i+10,j+30),fill='#718391')
for j in range(0,2048,90):d.polygon([(j,0),(j+45,0),(j+12,38),(j-33,38)],gold)
txt(1024,132,'S A G R E S    /    0 1',73,cream)
txt(744,377,'FUI AO CAFÉ.',246,cream,True)
txt(762,673,'VOLTO JÁ!',280,gold,True)
d.line([(213,852),(1240,800),(568,879)],tomato,17)
for i in range(36):
 x=random.randint(246,1200);y=850-(x-213)*.05;d.line((x,y,x,y+random.randint(9,77)),tomato,random.randint(2,6))
d.ellipse((1470,670,1950,767),cream)
d.ellipse((1750,465,1973,637),None,cream,36)
d.rounded_rectangle((1504,444,1850,697),99,cream)
d.ellipse((1504,409,1850,501),cream)
d.ellipse((1528,425,1826,479),'#492720')
for j in range(3):d.line([(1610+64*j+14*sin(i*.048),390-i) for i in range(139)],cream,15)
fish(1658,589,.24)
for j in range(8000):
 x=random.randrange(2048);y=random.randrange(1024);d.point((x,y),'#384753')
open('door','wb').write(a.tobytes())
```

# 13. Cinematic cameras

A shot specifies eye position, target and focal length as functions of absolute time. Linear interpolation uses A + (B−A)t. Smoothstep clamps t to [0,1] and evaluates 3t²−2t³, giving zero velocity at both endpoints.

![Linear and eased progress](diagrams/easing.svg)

The aerial camera rises from 12 to 39 units for the fish. A new shot begins near altitude 47.67. The factor (1−u)^2.1 × (1+1.7u) drives a forward descent with lateral movement. Focal length increases as the door fills the frame. The exterior renderer doubles the lens value for its larger working resolution.

[pt.cpp](source/pt.cpp) · lines 109–116

```cpp
 V target={0,pos,1.65};lens=830;
 if(t<6){eye={-17+t*1.4f,pos-24+t,10-t*.95f};target={0,pos+6,5.1};}
 else if(t<11){float u=(t-6)/5;eye={-9+4*u,pos+4-5*u,2.1f+2*u};target={0,pos+u,2.94f+1.55f*u*u};lens=570+142*u;}
 else if(t<17){float u=(t-11)/6;eye={.1f,58+25*u,12+27*u};target={0,81+9*u,.1};lens=721;}
 else if(t<24){float u=(t-17)/7;float k=powf(1-u,2.1f)*(1+1.7*u);
 eye={-21*k,136.4f-81*k,2.67f+45*k};target={0,144.7f,2.6f+3*k};lens=650+145*(1-k);}
 else {eye={0,136.4f+.08f*(t-24),2.67};target={0,144.7,2.6};lens=795;}
  lens*=2; F=(target-eye).unit();X=F.cross({0,0,1}).unit();Z=X.cross(F);
```

# 14. Extending the existing film

![Reusing 26 seconds and adding 34](diagrams/assembly.svg)

FFmpeg decodes frames 0–623 of the Portuguese cut. The separate café renderer supplies frames 624–1439. At 24 fps, that gives 624 + 816 = 1,440 frames. Reusing the door art, dimensions and focal framing hides the change in renderer at second 26. The previous closing title is left out.

![Transition and continuity review](images/end.jpg)

# 15. Opening the doors

The panels move equal distances in opposite directions. Their displacement is 3.92 × smoothstep((t−26.34)/3.15). Subtracting the signed displacement from the texture lookup keeps the writing fixed to the moving metal. A separate camera curve carries the viewer forward as the panels clear.

[cafe.cpp](source/cafe.cpp) · lines 160–174

```cpp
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
```

# 16. Building Café Sagres

![The table, the investigators and the football crowd](images/Galo.jpg)

The second C++ program creates boxes, tapered cylinders, balls, panels and quads directly. The checkerboard uses alternating integer tile indices. The wall shader takes the fractional parts of scaled surface coordinates, draws a diamond from the sum of absolute offsets from the centre, adds a circular motif and darkens grout lines.

[cafe.cpp](source/cafe.cpp) · lines 45–55

```cpp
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
```

Counters, bottles, pendant lamps, wooden tables, team banners and menus establish scale. The sign dates the café to 2169, seventeen years before the mission. A bica costs €0.80 and a pastel de nata €1.20. Suspended panels use the same texture sampler as the television.

# 17. Espresso and pastry

A tapered ceramic cup sits on a cylindrical saucer. Two thin surfaces distinguish coffee and crema. Twelve small curved elements make a handle.

[cafe.cpp](source/cafe.cpp) · lines 80–85

```cpp
 void coffee(float x,float y,float z,float s){
 cyl(x,y,z,.31*s,.03,C);cylinder({x,y,z+.03f},{x,y,z+.03f+.32f*s},.134*s,.203*s,C,32);
 cyl(x,y,z+.031+.32*s,.178*s,.004,0x491f0a);
 cyl(x,y,z+.036+.32*s,.152*s,.003,0x210f09);
 for(int j=0;j<12;j++){float u=j*6.283/12;ball({x+s*(.207f+.098f*cosf(u)),y,z+s*(.208f+.096f*sinf(u))},{.033,.033,.033},C,8);}
 }
```

A tapered pastry shell carries 32 fluted ribs. A flattened yellow ellipsoid forms the custard. For 21 caramelised marks, angle advances by 2.4 radians and radius grows with the square root of the index. This distributes browning across the surface without concentrating it at the centre.

[cafe.cpp](source/cafe.cpp) · lines 147–155

```cpp
 coffee(-1.63,3.94,1.19,1.04);
 cyl(-2.24,3.31,1.19,.426,.038,C);cyl(-2.24,3.31,1.228,.348,.018,B);
 cylinder({-2.24,3.31,1.246},{-2.24,3.31,1.437},.214,.314,0xbd591c,40);
 for(int i=0;i<32;i++){
 float a=i*.19635;float x=cosf(a),y=sinf(a);
 cylinder({-2.24f+.216f*x,3.31f+.216f*y,1.26},{-2.24f+.307f*x,3.31f+.307f*y,1.44},.018,.031,i%3?0xe99228:0xffb436,7);}
 ball({-2.24,3.31,1.435},{.29,.29,.066},0xffc127,28);
 for(int j=0;j<21;j++){
 float r=.232*sqrtf(j/21.f),u=2.4*j;ball({-2.24f+r*cosf(u),3.31f+r*sinf(u),1.438f+.066f*sqrtf(1-r*r/.0841f)},{.016f+.01f*(j%4),.034,.006},j%2?0x903913:0xb95613,8);}
```

# 18. The Galo takes a sip

The bird leans in, pauses and returns. Multiplying a rising and a falling smoothstep produces a maximum rotation of 0.746 radians, about 43 degrees. The pivot transformation uses x′ = x cos θ + z sin θ and z′ = z cos θ − x sin θ. The stand's lowest vertices are excluded so its base stays on the table. The same code scales the roof model to 68 percent and changes its axes.

[cafe.cpp](source/cafe.cpp) · lines 156–159

```cpp
 for(auto a:bird){
 for(auto &v:a.v){float x=(v.y-1.34)*.68,z=(v.z-3.31)*.68;
 float r=z<.133?0:dip;v={-2.91f+x*cosf(r)+z*sinf(r),4+v.x*.68f,1.19f+z*cosf(r)-x*sinf(r)};}
 tri(a.v[0],a.v[1],a.v[2],a.c);}
```

# 19. Nine astronauts

![Components of the astronaut model](diagrams/crew.svg)

Seven spectators stand near the television and two nearer the camera. A per-character coordinate frame positions the torso, helmet, visor, fittings, backpack, articulated arms, boots and scarves. Team colour, facing angle and identity vary by instance. A sine wave with an individual phase produces subtle body motion. Around second 35, a staggered envelope lifts their arms. The captain turns his helmet, then points towards the screen as the narrator asks about the radio.

[cafe.cpp](source/cafe.cpp) · lines 95–108

```cpp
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
```

# 20. A match inside a movie

Each of 120 match frames is a 1024 × 512 RGB texture. The five-second loop contains a striped pitch, penalty boxes, centre circle, goals, 22 figures, a ball and the fictional 1–1 score at 90 + 7. Trigonometric paths animate the players, limbs and ball independently. At 24 fps the index is floor(24t) modulo 120.

[screens.py](source/screens.py) · lines 20–41

```python
 for j in range(22):
  i=j%11;c=R if j<11 else B
  x=65 if not i else 145+(i%4)*134+50*sin(u+i*1.9+j)
  if j>=11:x=1024-x
  y=254+50*sin(u) if not i else 133+(i%3)*137+48*sin(u+i*7+j)
  for k in [-1,1]:
   d.line((x+k*4,y-6,x+k*(6+5*sin(u*8)),y+7),'#101b32',5)
   d.line((x+k*7,y-22,x+k*14,y-15+6*k*sin(u*8)),'#eab98b',4)
  d.rectangle((x-9,y-27,x+9,y-6),c,'white',2)
  if j>=11:d.rectangle((x-2,y-26,x+2,y-7),'white')
  d.ellipse((x-6,y-36,x+6,y-23),'#ab6a49')
 x=512+303*sin(u);y=260+119*sin(3*u)
 d.ellipse((x-10,y-10,x+10,y+10),'white',D,3)
 d.rectangle((25,20,253,78),R);d.rectangle((253,20,368,78),D);d.rectangle((368,20,550,78),B)
 text(139,49,'BENFICA',34);text(309,49,'1 – 1',33);text(459,49,'PORTO',34)
 d.rectangle((780,20,999,78),D);text(890,49,'90 + 7',33,Y)
 if frame>=120:
  d.rectangle((68,132,956,434),D,Y,5)
  text(512,208,'VAR',97,Y)
  text(512,308,'EM ANÁLISE',67)
  if frame==121:text(512,386,'HÁ 17 ANOS',42,Y)
 save()
```

The renderer maps this sequence onto a panel in the café. Perspective and depth testing let the helmets naturally occlude the picture. Texture indices 120 and 121 hold the two VAR states. Four static signs complete the 126-image texture bank.

# 21. The payoff

Mission control reports seventeen silent years. The Portuguese investigator follows a sardine, reads the note and finds the entire crew watching football. At 51.95 seconds the television cuts to a video review. At 56.85 seconds the final line appears. Holding those graphics separately lets viewers recognise the delay before learning how long it has lasted.

![VAR • Em análise há 17 anos](images/var.jpg)

# 22. Voiceover

Flite's English awb voice rendered 13 phrases separately. The production script trims near-silence, measures each slot, resamples the phrase, band-passes it between 105 and 7100 Hz, scales the level and applies soft saturation. Phonetic spellings for Benfica and bica guide the synthesiser. The subtitle track restores the conventional spellings.

- **00:00:00**  Seventeen years ago, the Portuguese research station on Mars went silent.
- **00:00:06**  No distress call. No sign of life.
- **00:00:10**  So we sent our finest investigator.
- **00:00:14**  He picked up the trail almost immediately.
- **00:00:18**  Mission control had declared the station abandoned.
- **00:00:22**  Then we read the message. Gone for coffee. Back soon.
- **00:00:29**  Inside, we found the entire crew.
- **00:00:33**  They were watching Benfica against Porto.
- **00:00:38**  Our investigator ordered a bica,  and a Portuguese custard tart.
- **00:00:45**  We asked the captain  why nobody had answered the radio.
- **00:00:50**  He pointed to the television.
- **00:00:53**  They were still waiting for the video referee.
- **00:00:57**  Seventeen years. Still checking.

[voice.py](source/voice.py) · lines 7–19

```python
for j,(t,s) in enumerate(lines):
 open('say','w').write(s)
 sp.run(['ffmpeg','-loglevel','error','-y','-f','lavfi','-i','flite=textfile=say:voice=awb','-ar','48000','line.wav'],check=True)
 _,a=read('line.wav');a=a.astype(float)/32768
 a=a[np.where(abs(a)>.006)[0][0]-min(600,np.where(abs(a)>.006)[0][0]):np.where(abs(a)>.006)[0][-1]+1200]
 end=lines[j+1][0] if j+1<len(lines) else 60
 speed=max(.94,len(a)/rate/(end-t-.25))
 a=resample_poly(a,100,round(speed*100))
 print(t,s,round(len(a)/rate,2))
 a=sosfilt(butter(2,[105,7100],fs=rate,btype='bandpass',output='sos'),a)
 a=np.tanh(a*.225/np.std(a))
 voice[int(t*rate):int(t*rate)+len(a)]=a
write('narration.wav',rate,voice.astype('float32'))
```

# 23. Soundtrack

The stereo mix runs at 48 kHz, or 2,880,000 samples per channel. Filtered noise creates wind. Integrating motor frequency before taking a sine keeps the waveform continuous as the rover slows. Thunder layers broadband transients, bass oscillations and a decaying rumble. The first Portuguese pass adds a synthesised crow.

[sound.py](source/sound.py) · lines 6–18

```python
def noise(h,l=18):return s.sosfilt(s.butter(3,[l,h],fs=rate,btype='bandpass',output='sos'),np.random.randn(len(t)))*np.sqrt(rate/h)
def sine(f):return np.sin(6.283185*f)
def sat(x):return np.clip(x,0,1)
def env(start,dur):return sat((t-start)*2)*sat((start+dur-t)*1.3)
wind=noise(480)*(.035+t*.002)+noise(2400,500)*.012
a=wind
for j,q in enumerate([36.71,55,73.6,110.3,146.83,220,277.18,329.63]):
 a=a+.19/(1+j*.38)*sine(t*q+.09*sine(t*.43))*env(j*.64,28-j*.65)*(.75+.25*sine(t*.16+j))
speed=sat((25-t)/6)
a+=env(0,25)*(.5+.7*env(6,6))*(noise(156)*.088+noise(3800)*.014+.058*sine(np.cumsum((76+37*speed+2*sine(t*.7))/rate))+.038*sine(np.cumsum((264+82*speed+5*sine(t*.47))/rate)))
for stamp in [5.65,12.12,16.48,20.86,24.19]:
 d=np.maximum(0,t-stamp)
 a+=(1-np.exp(-d*80))*(.49*noise(96)*np.exp(-d*1.2)+.26*noise(660)*np.exp(-d*4)+.13*noise(6200)*np.exp(-d*17)+.44*sine(d*34+2*(1-np.exp(-d*17)))*np.exp(-d*2))
```

The extension reduces the exterior mix under speech. A modulated motor, filtered hiss and impacts follow the doors. Independent noise bands create stereo crowd ambience. Short bursts supply claps, decaying tones mark the espresso and VAR beats, and pitched harmonics form a café melody. Delayed speech adds space. A hyperbolic tangent limits peaks before the 16-bit stereo WAV is written.

[soundtrack.py](source/soundtrack.py) · lines 12–29

```python
def sine(f):return np.sin(6.2831853*f)
bg=np.zeros((len(t),2))
bg[:len(orig)]=orig/32768*.27
s=env(26.3,29.54,.32)*(.046*sine(62*t+4*sine(.51*t))+.021*noise(100,2800)+.033*sine(187*t+6*sine(.51*t)))
for a in [26.31,29.51]:
 u=(t-a).clip(0);s+=env(a,a+.46,.004)*np.exp(-u*15)*(.19*noise(35,185)+.13*sine(86*u))
for j in range(2):
 crowd=noise(220,1400)*.49+noise(900,3300)*.18+noise(90,355)*.48
 bg[:,j]+=crowd*env(27.1,59.8,2)*(.023+.096*env(35,38.3,.65)+.045*env(51.6,53.2,.38))
for a in [35.2,35.41,35.72,36.24,36.5,37.2,51.84,52.04]:
 u=(t-a).clip(0);s+=env(a,a+.22,.003)*np.exp(-u*32)*noise(620,6400)*.09
for a,f in [(29.6,1180),(29.8,870),(41.1,1570),(42.7,1814),(52,685),(52.18,512),(56.83,669),(57,501)]:
 u=(t-a).clip(0);s+=env(a,a+1,.005)*np.exp(-u*6)*.064*(sine(f*u)+.42*sine(f*2.01*u))
for j in range(52):
 a=28+j*.536;u=(t-a).clip(0);f=[293.66,349.23,440,523.25,440,392,329.63,220,261.63,329.63,392,493.88,392,329.63,293.66,220][j%16]
 idx=(t>=a)&(t<a+1.5);u=u[idx];s[idx]+=.034*sat(u*150)*np.exp(-u*3.6)*(sine(f*u)+.28*sine(f*2.008*u)+.47*sine(f*u/2))
for j in range(2):bg[:,j]+=s+.94*v+.052*np.roll(v,5100+128*j)
write('finalmix.wav',r,(np.tanh(bg*1.14)*env(0,60,.37)[:,None]*31000).astype('int16'))
```

# 24. CPU parallelism and storage

![Workers produce independent frames](diagrams/parallel.svg)

Absolute-time animation allows OpenMP to dispatch frames dynamically to seven exterior or six interior workers. Each worker owns its buffers. The assembler reads numbered files in order. GCC uses -O3, native CPU instructions, relaxed floating-point optimisations and OpenMP. Architecture and compiler differences can change individual pixels.

[pt.cpp](source/pt.cpp) · lines 177–180

```cpp
  #pragma omp parallel for schedule(dynamic) num_threads(7)
 for(int i=1;i<argc;i++){
 int f=atoi(argv[i]);auto p=new Frame;p->render(f);ofstream("pt/"+to_string(f),ios::binary).write((char*)p->out,sizeof p->out);delete p;}
}
```

One RGB frame is 1920 × 810 × 3 = 4,665,600 bytes. All 1,440 would take 6,718,464,000 bytes, about 6.26 GiB. Exterior frames were rendered at 2304 × 972 and reduced using Lanczos filtering. The interior uses the delivery resolution directly. A full rebuild also needs intermediate audio, both frame directories and encoded movies.

# 25. Compositing and encoding

Pillow draws the broadcaster's mark on the new sequence until frame 1246, clearing the scoreboard for the punchline. The last 16 frames fade to black. The joiner sends RGB bytes directly to FFmpeg. H.264 at CRF 16, YUV 4:2:0, 192 kbps AAC and selectable mov_text subtitles share an MP4 with faststart enabled. Appendix C includes both encoding commands.

[join.py](source/join.py) · lines 1–17

```python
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
```

# 26. Quality control

![Interior test frames from the camera review](images/cafe.jpg)

Contact sheets revealed a foreground rock obstructing the rover, high ridges hiding lightning, a clipped comb, cropped lettering, partially hidden pastry and branding over the scoreboard. Camera and overlay changes fixed those issues before delivery. The final file measured 60 seconds for video and audio, with 1,440 video frames, 2,814 AAC packets reported as frames and 27 timed text packets ending at 59.7 seconds. A full decode completed without errors.

    ffprobe -v error -show_entries stream=codec_name,duration,nb_frames -of csv Sagres-17-Years.mp4
    ffmpeg -v error -i Sagres-17-Years.mp4 -f null -

# 27. Finding the actual code

Appendix A links every production source file. Start with rover.py and portugal.py for geometry, pt.cpp for the exterior, cafe.cpp for the interior and screens.py for the match. sound.py, extra.py, voice.py, soundtrack.py and subs.py generate audio and captions. ptpost.py and join.py assemble the two cuts. Earlier renderers and one-off editing scripts document development. Use the checked-in final versions for a rebuild. Historical patch scripts can overwrite newer work.

# 28. Engine limits

The renderer supports animated meshes, cameras, depth testing, perspective textures, exterior shadows, terrain, fog and a lightweight dust approximation. Facial expressions, full skeletal rigs, rigid bodies, sophisticated collisions, global illumination, physical reflections, GPU acceleration and an interactive editor fall outside its implementation. The captain's response relies on helmet and arm movements. The football animation is scripted. Voice quality reflects a lightweight speech engine.

# 29. Developing a reusable production system

![Reusable scene components](diagrams/assets.svg)

A future scene format could separate timing and direction from the renderer. For example, a proposed shot description might look like this.

~~~yaml
episode:
  title: 17 Years of Silence
  fps: 24
  duration: 60
shots:
  - id: rover_approach
    start: 0
    end: 6
    camera: {type: tracking, target: rover, offset: [-17, -24, 10]}
  - id: sardine_reveal
    start: 11
    end: 17
    camera: {type: aerial, altitude_start: 12, altitude_end: 39}
  - id: cafe_reveal
    start: 26
    end: 34
    doors: open
  - id: football
    start: 34
    end: 38
    match: {home: Benfica, away: Porto, score: [1, 1]}
~~~

Independent shot rendering would let an editor change one camera without re-rendering adjacent scenes. Future additions could include Lisbon trams, fishing boats, village squares and recurring reporters. Physically based materials, ambient occlusion, volumetric light, depth of field and motion blur would improve visual depth. GPU rendering, skeletal animation and neural speech would address performance and character acting. These are proposals.

# 30. A possible PrompTugal.news workflow

![Proposed editorial workflow](diagrams/future.svg)

Verified public data could feed a structured screenplay, animated graphics, scene descriptions and narration. Editors would review the assembled film before publication. Each episode could retain its data snapshot, source history, voice script, render settings and asset versions.

Possible formats include *Galo em Marte* for comedy, *O Tempo com o Galo* for weather, *Portugal em 60 Segundos* for news, *O Café das Notícias* for discussion, *Portugal em Dados* for statistics, *A Câmara Municipal do Futuro* for local satire and *Notícias do Ano 2186* for speculative fiction.

The practical lesson from this film is the door transition. A shared texture, a known frame number and matching camera geometry let two independent programs tell one continuous story. That same separation makes an individual shot easier to revise.


# Appendix A · Production files

- [cafe.cpp](source/cafe.cpp)
- [changes.py](source/changes.py)
- [check.py](source/check.py)
- [detail](source/detail)
- [eng.srt](source/eng.srt)
- [extra.py](source/extra.py)
- [film.cpp](source/film.cpp)
- [finish.py](source/finish.py)
- [hdpost.py](source/hdpost.py)
- [join.py](source/join.py)
- [makepost.py](source/makepost.py)
- [model.py](source/model.py)
- [new.cpp](source/new.cpp)
- [portugal.py](source/portugal.py)
- [post.py](source/post.py)
- [pt.cpp](source/pt.cpp)
- [ptpost.py](source/ptpost.py)
- [review.py](source/review.py)
- [rover.py](source/rover.py)
- [sample.py](source/sample.py)
- [screens.py](source/screens.py)
- [sound.py](source/sound.py)
- [soundtrack.py](source/soundtrack.py)
- [subs.py](source/subs.py)
- [try.sh](source/try.sh)
- [upgrade.py](source/upgrade.py)
- [voice.py](source/voice.py)

# Appendix B · All production stills

[494.jpg](images/494.jpg)  
[612.jpg](images/612.jpg)  
[680.jpg](images/680.jpg)  
[83.jpg](images/83.jpg)  
[Galo.jpg](images/Galo.jpg)  
[Sagres-Comparison.jpg](images/Sagres-Comparison.jpg)  
[cafe.jpg](images/cafe.jpg)  
[check.jpg](images/check.jpg)  
[end.jpg](images/end.jpg)  
[pre.jpg](images/pre.jpg)  
[pt.jpg](images/pt.jpg)  
[ptshot186.jpg](images/ptshot186.jpg)  
[ptshot243.jpg](images/ptshot243.jpg)  
[ptshot301.jpg](images/ptshot301.jpg)  
[ptshot387.jpg](images/ptshot387.jpg)  
[ptshot437.jpg](images/ptshot437.jpg)  
[ptshot541.jpg](images/ptshot541.jpg)  
[ptshot612.jpg](images/ptshot612.jpg)  
[ptshot680.jpg](images/ptshot680.jpg)  
[ptshot83.jpg](images/ptshot83.jpg)  
[v186.jpg](images/v186.jpg)  
[v243.jpg](images/v243.jpg)  
[v345.jpg](images/v345.jpg)  
[v494.jpg](images/v494.jpg)  
[v612.jpg](images/v612.jpg)  
[v680.jpg](images/v680.jpg)  
[v83.jpg](images/v83.jpg)  
[var.jpg](images/var.jpg)  

# Appendix C · Complete build sequence

[rebuild.sh](rebuild.sh) is a new convenience script assembled from the production commands. Its shell syntax was checked. The full render was not repeated for this archive.

```bash
#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
work=$(mktemp -d "$PWD/render-XXXXXX")
echo "Rendering in $work"
cp source/* assets/* "$work/"
cd "$work"
mkdir pt inside
if [[ ${REMODEL:-0} == 1 ]]; then
  blender -b -t 5 --python-exit-code 1 -P rover.py
  python3 portugal.py
  cat mesh galo > ptmesh
  python3 screens.py
fi
for f in pt cafe; do
  g++ -O3 -march=native -ffast-math -fopenmp "$f.cpp" -o "run-$f"
done
python3 sound.py
python3 extra.py
python3 voice.py
python3 soundtrack.py
python3 subs.py
./run-pt $(seq 0 647)
python3 ptpost.py | ffmpeg -loglevel error -f rawvideo -pix_fmt rgb24 -s 2304x972 -r 24 -i - -i pt.wav -vf scale=1920:810:flags=lanczos -filter_threads 2 -c:v libx264 -crf 16 -preset fast -threads 4 -pix_fmt yuv420p -c:a aac -b:a 192k -movflags faststart Sagres-Volto-Ja.mp4
./run-cafe $(seq 624 1439)
python3 join.py | ffmpeg -loglevel error -f rawvideo -pix_fmt rgb24 -s 1920x810 -r 24 -i - -i finalmix.wav -i eng.srt -map 0:v -map 1:a -map 2:s -c:v libx264 -crf 16 -preset veryfast -threads 7 -pix_fmt yuv420p -c:a aac -b:a 192k -c:s mov_text -metadata:s:s:0 language=eng -disposition:s:0 0 -movflags +faststart Sagres-17-Years.mp4
ffprobe -v error -show_entries stream=codec_name,duration,nb_frames -of csv Sagres-17-Years.mp4
echo "$work/Sagres-17-Years.mp4"

```
