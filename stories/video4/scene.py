"""The Vent — 30 fps, Cartesia Vishal 38.48 s. No external models."""
from math import sin, cos, pi, exp
import numpy as np
from engine.core import V, roll, rot, tilt, unit, up
from engine.characters import CharacterSpec, pose
from engine.scene import Scene
from engine.camera import Shot

blue = CharacterSpec("Azure", style="knit", body="#1269cc", hat="#00b4cc", clothes="#fff3bf", skin="#ffdbad")
red = CharacterSpec("Ember", style="swept", body="#ff521b", hair="#421c26", clothes="#ffbc33", skin="#ffd2ac")
sides=(-1,1)

def fade(t,a,b):
    u=min(1,max(0,(t-a)/(b-a)))
    return u*u*(3-2*u)

shader="""
void deform(inout vec3 p,inout vec3 n){}
void paint(inout vec3 col,int k,vec3 p,vec3 n,float nl,float a,float grit){
    float f=.53+.58*max(0.,nl)+.16*n.y;
    if(k==80)col=vec3(.014,.28,1.)*f;
    if(k==81)col=vec3(1.5,.145,.024)*f;
    if(k==82)col=vec3(1.1,1.,.78)*f;
    if(k==83)col=vec3(.022,.035,.082)*f;
    if(k==84)col=vec3(.14,.48,.105)*(.85+.1*sin(p.x*3.+p.z)+.25*grit)*f;
    if(k==85)col=vec3(.24,.083,.024)*f+.15*pow(max(n.y,0.),45.);
    if(k==86)col=vec3(.14,1.65,2.);
    if(k==87)col=mix(vec3(.48,.65,.9),vec3(1.28,1.3,1.38),.5+.5*n.y);
    if(k==88)col=vec3(.035,.22,.15)*f;
}
"""

def world(m):
    rng=np.random.default_rng(50)
    m.box(V(0,-.18,0),(180,.36,170),84)
    for i in range(42):
        x,z=rng.uniform(-38,38),rng.uniform(-25,-9)
        h=rng.uniform(3,10)
        m.rod(V(x,0,z),V(x,h*.6,z),.18,22)
        for j in range(3):
            m.shape(V(x,h*(.2+j*.2),z),[h*(.23-j*.04),.01],[0,h*.45],88,n=10)
    for i in range(90):
        x,z=rng.uniform(-9,9),rng.uniform(-7,3)
        if abs(x)<4 and z> -2.2: continue
        m.ball(V(x,.08,z),(.11,.23,.09),84,n=6,m=4)
        if i%3==0: m.ball(V(x,.27,z),.085,82 if i%2 else 48,n=7,m=5)

    for i in range(36):
        x,y,z=rng.uniform(-45,45),rng.uniform(6,80),rng.uniform(-47,-16)
        for j in range(4):
            r=rng.uniform(1.2,3.5)
            m.ball(V(x+j*2,y,z),(1.45*r,.7*r,r),87,n=12,m=8)

def line(m,a,b,r=.016,k=83):
    m.rod(a,b,r,k,n=7)

def ring(m,c,R,r,width,k):
    a=np.linspace(0,2*pi,65)
    d=np.stack([np.cos(a),np.zeros_like(a),np.sin(a)],axis=1)
    b=np.linspace(0,2*pi,9)[:,None,None]
    q=np.cos(b)*d+np.sin(b)*up
    m.add(c+(r*d+width*q)@R.T,k,n=q@R.T)

def canopy(m,c,R,warm,r,anchors=None):
    # Separate curved gores with scalloped hems and a reinforced crown.
    v=np.linspace(.002 if warm else .205,pi/2,15)[:,None]
    a=np.linspace(0,2*pi,97)[None,:]
    puff=np.sin(8*a)**2
    rad=np.sin(v)*(1+.045*puff*np.sin(v))
    q=r*np.stack([rad*np.cos(a),.66*np.cos(v)-.055*puff*np.sin(v)**5,rad*np.sin(a)],-1)
    normal=unit(q/V(1,.4356,1))
    for j in range(16):
        ix=slice(j*6,j*6+7)
        m.add(c+q[:,ix]@R.T,82 if j%4==1 else 80+warm,n=normal[:,ix]@R.T)
        if anchors is not None:
            line(m,c+R@q[-1,j*6],anchors[int(cos(j*pi/8)>=0)],.012)
    ring(m,c,R,r,.025,83)
    if not warm:
        ring(m,c+R@V(0,.646*r,0),R,.204*r,.05,82)

def jumper(m,t,warm,o,face="smile",bank=0,yaw=0,hands=None,air=False,bob=0,nod=0):
    A=rot(yaw)
    B=A@roll(bank)
    feet=None
    if air:
        feet=[(o+V(.28*d+bank,.15+.12*sin(5*t+d),.23*d+.17*cos(4*t+d)),None) for d in sides]
    if any(abs(t-b)<.057 for b in (1.5,4.51,9.43,13.77,24.9,31.42,36.54)):
        face="blink"
    head,H=pose(m,t,red if warm else blue,o,yaw=yaw,bank=bank,bob=bob,feet=feet,hands=hands,
                expression=face,nod=nod+.045*sin(5*t+warm))
    hip=head-B@V(0,1.49,.082)
    m.box(hip+B@V(0,.6,-.362),(.7,1.02,.4),83,R=B)
    for d in sides:
        line(m,hip+B@V(.15*d,.18,.295),hip+B@V(.29*d,.99,.22),.046)
    m.box(hip+B@V(0,.46,.337),(.52,.105,.06),83,R=B)
    m.box(hip+B@V(0,.46,.38),(.155,.147,.04),48,R=B)
    return head,H

def altitude(t):
    return 3*(31.45-t)

def airflow(m,p,d,t):
    # Moving luminous arrowheads on a curved streamline.
    for j in range(3):
        u=(t*1.12+j/3)%1
        def path(s):
            return p+(V(d*1.55*s,.65*s+1.05*s*s,0) if d else V(0,2.75*s,0))
        a,b=path(u-.16),path(u)
        size=.04*sin(pi*u)+.006
        line(m,a,b,size,86)
        for sign in sides:
            line(m,b,b+roll(.58*sign)@unit(a-b)*size*5,size,86)

def flight(m,t,warm,x,z,dy=0):
    wave=fade(t,10.9,11.32)*(1-fade(t,13.6,14.05))*warm
    phase=2.72*(t-13.87)
    swing=fade(t,13.84,14.57)*warm
    theta=.43*sin(phase)*swing+.026*sin(t*2)
    c=V(x,altitude(t)+6.42+dy,z)
    R=roll(.29*sin(phase+.85)*swing+.025*cos(t))
    o=c+roll(theta)@V(0,-4.18,0)-2.24*up
    anchors=[o+V(.59*d,2.71,0) for d in sides]
    hands=[a.copy() for a in anchors]
    hands[1]+=wave*V(.4+.26*sin(14*t),.53,.13)
    face="surprised" if warm and t>13.85 else "smile"
    jumper(m,t,warm,o,face,bank=theta*.6,hands=hands,air=True,nod=-.18*swing)
    for d,a in zip(sides,anchors):
        line(m,o+V(.3*d,2.24,0),a,.04)
    opening=fade(t,9.39,10.05)
    if opening>0:
        r=2.54*opening*(1+.06*sin(9*(t-10))*exp(-3*max(0,t-10)))
        canopy(m,c,R,warm,r,anchors)
        if warm and 17.48<t<21.8:
            d=-1 if t<19.1 else 1
            airflow(m,c+R@V(d*r,-.18,.15),d,t)
        if not warm and 25.8<t<29.9:
            airflow(m,c+R@V(0,1.05,0),0,t)

def landing(m,t):
    m.ball(V(1.36,-.043,0),(1.72,.08,1.38),85,n=50)
    for warm,contact,x in [(0,31.18,-.88),(1,33.62,1.12)]:
        dt=t-contact
        h=max(0,-dt)*(3.5 if warm else 2.35)
        x+=min(1,h)*(.74*sin(dt*4) if warm else -.22)
        impact=exp(-((dt-.13)/.15)**2)*fade(t,contact,contact+.12)
        sink=fade(t,contact,contact+.29)*warm
        o=V(x,h-1.24*sink,0)
        offer=fade(t,34.68,35.53)
        yaw=(-.66 if warm else .69)*fade(t,33.86,35)
        hands=[None,None]
        if not warm:
            hands[1]=o+V(.55+.55*offer,1.53+.33*offer,.22)
        else:
            hands=[o+V(d*.84,2.28+.44*cos(6*t)*fade(h,0,1),.24) for d in sides]
        head,H=jumper(m,t,warm,o,"sad" if sink else "surprised" if warm else "smile",
                      bank=.18*sin(4*dt)*min(1,h),yaw=yaw,hands=hands,air=h>0,
                      bob=-.26*impact,nod=(-.25 if warm else .29)*offer)
        if dt<1.03:
            c=o+V(0,6.42,-3*fade(dt,.12,1.03))
            canopy(m,c,rot(0),warm,2.54,[o+V(.38*d,2.3,0) for d in sides])
        if sink:
            for dx,dy in [(-.27,-.17),(.25,.29),(.33,-.16)]:
                m.ball(head+H@V(dx,dy,.39),(.096,.075,.083),85)
        if warm and 0<dt<1.25:
            rng=np.random.default_rng(80)
            for j in range(48):
                a,v,w=rng.uniform(0,2*pi),rng.uniform(1,4),rng.uniform(3,10)
                y=.05+dt*(w-9*dt)
                if y>0:
                    m.ball(V(x+v*dt*cos(a),y,v*dt*sin(a)),(.078,.136,.081),85,R=roll(a+dt*7),n=8,m=5)

def animate(m,t):
    s=m.shot
    if s=="hole":
        jumper(m,t,0,V(0,0,0),hands=[V(d*.84,2.57,.74) for d in sides])
        R=tilt(pi/2)
        c=V(0,2.87,-.63)
        canopy(m,c,R,0,2.85)

    elif s in ("laugh","challenge"):
        m.box(V(0,-.105,0),(8,.21,4),35)
        for i in range(9):
            m.box(V(i*.78-3,.012,1.79),(.37,.024,.27),48)
        m.box(V(0,2,-1.85),(9,4,.17),35)
        for x in (-3,-1.5,0,1.5,3):
            m.box(V(x,2.67,-1.7),(1.28,1.65,.15),48)
            m.box(V(x,2.67,-1.6),(1.14,1.51,.12),87)
        jumper(m,t,0,V(-.92,0,0),yaw=.59,nod=.1*sin(4*t))
        point=fade(t,4.62,5.27)
        jumper(m,t,1,V(.88,0,0),"squint" if t<4.4 else "smile",yaw=-.56,
               bob=.07*sin(19*t)*(1-point),hands=[V(.06,2.45-.83*point,.53),None],nod=.22*point)
    elif s=="jump":
        for d in sides:
            u=t-7.76-.15*d
            o=V(1.02*d,altitude(t)+1.25-1.5*u*u,0)
            jumper(m,t,d>0,o,bank=.25*d,air=True,hands=[o+V(j*1.07,2.46+.24*sin(6*t),0) for j in sides])
        m.box(V(0,73.4,-4),(9,.4,5),35)
        m.box(V(0,75.5,-6),(9,4,.2),35)
    elif s in ("grass","mud","offer"):
        landing(m,t)
    elif s in ("vent","steady"):
        flight(m,t,0,0,0)
    elif s in ("wave","spill"):
        flight(m,t,1,0,0)
    else:
        flight(m,t,1,.52,0)
        flight(m,t,0,-2.05,-6,2.4)

def shot(name,start,end,a,b,air=False):
    def key(t,k):
        x,y,z,X,Y,Z,f=k
        h=altitude(t) if air else 0
        return (t,(x,y+h,z),(X,Y+h,Z),f)
    return Shot(name,start,[key(start,a),key(end,b)],sd=.17,
                light="noon" if air else "dawn",shadow=((0,altitude((start+end)/2) if air else 1,0),18))

shots=[
shot("hole",0,3.33,(.02,2.88,2.46,0,2.86,.3,40),(.25,2.92,5.35,0,2.83,.4,44)),
shot("laugh",3.33,4.72,(-.45,2.62,3.65,.87,2.64,0,44),(-.18,2.83,2.96,.86,2.76,0,44)),
shot("challenge",4.72,7.77,(-1.5,2.77,7,0,2.03,0,50),(1,2.11,6.38,0,2.06,0,51)),
shot("jump",7.77,9.4,(1,0,9,0,3,0,53),(-2,5,9,0,-.65,0,56),True),
shot("open",9.4,10.54,(1,1,14,0,3.66,0,57),(2,3,15,0,3.66,0,56),True),
shot("wave",10.54,12.69,(-1.2,1.72,5.8,.14,2.36,0,48),(.62,2.74,5,.17,2.45,0,48),True),
shot("pendulum",12.69,16.39,(-1.7,3,15,0,3.66,0,55),(1.1,4.65,16,0,3.66,0,55),True),
shot("spill",16.39,22.9,(-2.45,2,14,0,3.66,0,55),(2.45,2.85,14,0,3.66,0,54),True),
shot("vent",22.9,26.17,(1,13,2.65,0,7.9,0,53),(.06,10.26,.54,0,8,0,52),True),
shot("steady",26.17,30.3,(2.2,10.8,12,0,3.2,0,59),(-1.2,4,13,0,3.55,0,57),True),
shot("grass",30.3,32.08,(-2,1.25,6.2,-.9,2.14,0,54),(-.8,1.55,5.8,-.9,1.74,0,51)),
shot("mud",32.08,34.64,(1.87,2.1,8.8,.75,3.3,0,56),(.2,1.29,7.8,.45,1.14,0,54)),
shot("offer",34.64,38.5,(-.78,1.7,7.1,.1,1.94,0,51),(.73,2.25,6.75,.1,1.94,0,52))]
scene=Scene(length=38.5,shots=shots,world=world,animate=animate,cast=(blue,red),
            shader=shader,music=0,cues=[(2.47,"chime"),(7.8,"pass"),(9.74,"thump"),
            (13.97,"pass"),(18.04,"pass"),(19.25,"pass"),(24.36,"chime"),
            (31.18,"step"),(33.62,"thump"),(35.45,"chime")])
