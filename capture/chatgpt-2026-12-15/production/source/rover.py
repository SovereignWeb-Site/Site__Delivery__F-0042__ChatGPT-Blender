import bpy as b,random as r,math as m
from mathutils import Vector
b.ops.wm.read_factory_settings(use_empty=True)
r.seed(4)
f=open('mesh','w')
part=1
D='17202a';W='e6dcc3';O='ed5420';G='486071';L='aaffff';R='ff4317';B='10131b'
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
obj((0,0,1.16),(1.39,2.85,.44),D,bev=.26)
obj((0,0,1.8),(1.52,2.89,.57),W,bev=.32)
obj((0,1.45,2.45),(1.37,1.32,.75),"123456",bev=.48)
obj((0,1.42,3.11),(1.24,1.11,.12),W,bev=.1)
for i in [-1,1]:
 obj((i*1.48,0,1.95),(.05,2.55,.13),O)
 obj((i*1.34,1.1,2.57),(.06,.09,.44),W)
 obj((i*1.04,2.86,1.83),(.29,.01,.018),L)
 obj((i*1.04,-2.86,1.84),(.29,.01,.018),R)
 obj((i*.82,-1.34,2.52),(.54,1.14,.28),G,bev=.1)
 for j in range(6):obj((i*.82,-2.31+j*.38,2.79),(.51,.05,.034),D)
 for y in [-2,0,2]:
  rod((i*.94,y+.44,1.3),(i*1.74,y,.78),.14,O)
  obj((i*1.71,y,1.64),(.44,.81,.065),W,bev=.055)
  part=2
  for x,w,h,c in [(1.76,.4,.76,B),(2.16,.035,.52,G),(2.21,.04,.36,D),(2.26,.04,.19,O)]:
   obj((i*x,y,.8),(h,h,w),c,1,(0,m.pi/2,0))
  for j in range(32):
   u=j*m.pi/16
   obj((i*1.76,y-.76*m.sin(u),.8+.76*m.cos(u)),(.429,.042,.044),D,0,(u,0,0))
  part=1
rod((0,-.7,2),(0,-.7,4),.076,G)
obj((0,-.7,3.9),(.38,.23,.17),W,bev=.07)
obj((0,-.46,3.9),(.23,.04,.09),L)
rod((-.91,-2,2.7),(-.91,-2.2,4.6),.025,D)
obj((-.91,-2.2,4.6),(.06,)*3,R,2)
for i in [-1,1]:
 for y in [-2,0,2]:
  part=2
  for x,w,h,c in [(2.18,.02,.59,'34363b'),(2.2,.018,.51,'9f9889'),(2.22,.018,.463,B),(2.24,.02,.27,G),(2.31,.012,.117,D)]:
   obj((i*x,y,.8),(h,h,w),c,1,(0,m.pi/2,0))
  for j in range(10):
   u=j*m.pi/5
   obj((i*2.246,y-.34*m.sin(u),.8+.34*m.cos(u)),(.033,.045,.11),'b4a897',0,(u,0,0))
   obj((i*2.322,y-.157*m.sin(u),.8+.157*m.cos(u)),(.021,.022,.022),W)
  part=1
  obj((i*1.89,y,1.716),(.34,.68,.045),D,bev=.04)
  for j in [-1,1]:
   rod((i*1.51,y+j*.52,2.21),(i*2.12,y+j*.52,1.68),.034,G)
   obj((i*2.155,y+j*.61,1.64),(.017,.083,.036),'ffaa35')
 for j in range(4):
  Y=-2.1+j*.69
  obj((i*1.53,Y,2.21),(.04,.315,.117),G,bev=.032)
  obj((i*1.574,Y,2.21),(.012,.266,.084),W)
  obj((i*1.59,Y,2.21),(.011,.08,.02),D)
 for j in [-1,1]:
  obj((i*1.04,j*2.863,1.83),(.38,.04,.184),B,bev=.032)
  for k in range(4):obj((i*(.81+k*.15),j*2.93,1.84),(.055,.03,.065),L if j==1 else R)
  obj((i*.98,j*2.85,1.27),(.43,.19,.13),G,bev=.073)
  rod((i*1.34,j*2.9,1.19),(i*1.34,j*2.83,2.12),.037,W)
  rod((i*.54,j*2.94,1.22),(i*.54,j*2.94,2.13),.04,G)
  for k in range(6):obj((i*.26,j*2.904,1.48+k*.095),(.25,.04,.032),D)
 rod((i*1.37,2.23,2.27),(i*1.05,2.38,3.16),.061,W)
 rod((i*.86,2.73,2.33),(i*.86,2.38,3.14),.048,G)
 rod((i*1.09,.39,3.28),(i*1.09,2.36,3.28),.044,G)
 for j in range(4):
  obj((i*(.17+j*.21),2.47,3.19),(.092,.11,.07),D)
  obj((i*(.17+j*.21),2.59,3.19),(.065,.018,.039),L)
 for j in [-1,1]:
  rod((i*1.38,-1.42+j*.94,2.23),(i*1.38,-1.42+j*.94,2.96),.04,O)
 rod((i*1.38,-2.36,2.96),(i*1.38,-.48,2.96),.04,O)
 obj((i*.94,-2.72,2.43),(.35,.21,.29),O,bev=.06)
 for j in [-1,1]:obj((i*.94+j*.19,-2.73,2.43),(.038,.229,.305),D)
obj((0,1.31,3.26),(.88,.81,.045),G,bev=.04)
for j in range(7):obj((0,.64+.22*j,3.31),(.83,.085,.014),B)
for j in range(3):obj((0,-.7,3.24+j*.16),(.15,.15,.05),O,1)
for i in [-1,1]:
 obj((i*.19,-.935,3.9),(.121,.055,.121),D,1,(m.pi/2,0,0))
 obj((i*.19,-.99,3.9),(.064,.013,.064),L,1,(m.pi/2,0,0))
part=0
for x,y,h,w in [(0,156,8,11),(-18,165,12,8),(19,163,6,10),(9,178,17,7),(-32,178,5,12)]:
 obj((x,y,h/2),(w,8,h/2),G,bev=1.3)
 for z in [h*.55,h-.8]:
  obj((x,y,z),(w+.16,8.2,.54),D,bev=.32)
  for j in range(-w+1,w):obj((x+j,y-8.23,z),(.38,.06,.22),B)
 for j in range(-w+1,w,4):obj((x+j,y-8,h*.45),(.3,.45,h*.46),W)
 obj((x,y,h+1),(w*.65,5,1.2),D,bev=.5)
 for j in range(4):obj((x+r.uniform(-w,w),y,h+2),(.34,.34,r.uniform(2,5)),G,1)
obj((0,147,3),(4.5,2,3.4),O,bev=.6)
obj((0,144.9,2.6),(3.9,.2,2.6),B)
for x,y,h in [(-12,153,32),(24,161,23),(-38,160,18)]:
 for i in [-1,1]:
  rod((x+i*2,y,0),(x,y,h),.18,D)
  for j in range(12):
   rod((x+i*2*(1-j/12),y,j*h/12),(x-i*2*(1-(j+1)/12),y,(j+1)*h/12),.088,G)
 rod((x,y,0),(x,y,h+4),.12,D)
 obj((x,y,h+4),(.24,)*3,R,2)
 for j in range(3):obj((x,y,h-j*4),(2,.27,.15),W)
for x,y,h in [(15,155,14),(-25,158,9)]:
 rod((x,y,0),(x,y,h),1,D)
 axis=Vector((.56,-.48,.67)).normalized();p=Vector((x,y,h))
 obj(p,(6,6,.85),W,2,axis.to_track_quat('Z','Y').to_euler())
 for i in range(8):
  u=i*m.pi/4;rod(p+axis.to_track_quat('Z','Y')@Vector((5*m.cos(u),5*m.sin(u),0)),p+axis*5,.08,D)
 obj(p+axis*5,(.55,)*3,O,2)
