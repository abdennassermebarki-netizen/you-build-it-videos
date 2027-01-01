import cv2,numpy as np,sys,subprocess,os,math
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
W,H,FPS,D=1080,1920,24,29.1
F=ImageFont.truetype("/usr/share/fonts/opentype/inter/InterDisplay-Bold.otf",74)
def up(a):
    a=cv2.resize(a,(W,H),interpolation=cv2.INTER_LANCZOS4);b=cv2.GaussianBlur(a,(0,0),2.2);return cv2.addWeighted(a,1.55,b,-.55,0)
@lru_cache(40)
def K(n):
    f=f"k/{n}.png";f=f if os.path.exists(f) else f"k/{n}_src.jpg"
    return up(cv2.imread(f)) if os.path.exists(f) else np.full((H,W,3),90,np.uint8)
@lru_cache(4)
def R(f,x):
    a=cv2.imread(f"src/{int(f):03d}.png")[:,int(x):int(x)+608];return cv2.resize(a,(W,H),interpolation=cv2.INTER_LANCZOS4)
def cam(a,z=1,cx=.5,cy=.5,dx=0,dy=0,rot=0):
    M=cv2.getRotationMatrix2D((cx*W,cy*H),rot,z);M[0,2]+=dx;M[1,2]+=dy
    return cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def ez(x):x=min(1,max(0,x));return x*x*(3-2*x)
def sh(t,a):return a*math.sin(t*71)+a*.5*math.sin(t*113),a*math.cos(t*83)
yy,xx=np.mgrid[:H,:W].astype(np.float32)
def lines(a,seed,cx=.55,cy=.45,op=.75,col=255,n=90,inner=.36):
    r=np.random.default_rng(seed);m=np.zeros((H,W),np.uint8);c=np.array([cx*W,cy*H])
    for _ in range(n):
        th=r.uniform(0,2*np.pi);w=r.uniform(.003,.016);s=r.uniform(inner,inner+.25)*H;e=1.3*H
        p=[c+s*np.array([math.cos(th),math.sin(th)]),c+e*np.array([math.cos(th-w),math.sin(th-w)]),c+e*np.array([math.cos(th+w),math.sin(th+w)])]
        cv2.fillPoly(m,[np.int32(p)],255,cv2.LINE_AA)
    m=(m/255*op)[...,None];return (a*(1-m)+col*m).astype(np.uint8)
def burst(a,x,y,r,rot):
    p=[(x+(r if i%2 else r*.45)*math.cos(rot+i*math.pi/8),y+(r if i%2 else r*.45)*math.sin(rot+i*math.pi/8)) for i in range(16)]
    a=a.copy();cv2.fillPoly(a,[np.int32(p)],(235,250,255),cv2.LINE_AA);cv2.polylines(a,[np.int32(p)],True,(30,40,70),5,cv2.LINE_AA);return a
def glow(a,x,y,r,g,col=(90,200,255)):
    m=(np.exp(-((xx-x)**2+(yy-y)**2)/(2*r*r))*g)[...,None];return np.clip(a+m*np.array(col,np.float32),0,255).astype(np.uint8)
def dark(a,k,fromtop=True):
    g=(1-yy/H) if fromtop else np.ones((H,W),np.float32);m=(1-k*np.clip(.35+g,0,1))[...,None];return (a*m).astype(np.uint8)
@lru_cache(1)
def ink():
    a=cv2.GaussianBlur(cv2.cvtColor(K("boop2"),cv2.COLOR_BGR2GRAY),(0,0),3)
    b=cv2.adaptiveThreshold(a,255,cv2.ADAPTIVE_THRESH_GAUSSIAN_C,cv2.THRESH_BINARY,81,9);b[a<62]=0
    b=cv2.medianBlur(b,9);b=cv2.GaussianBlur(b,(0,0),1.5);r=np.random.default_rng(5)
    for _ in range(70):
        x,y=int(r.normal(.62*W,220)),int(r.normal(.38*H,300));cv2.circle(b,(x,y),int(abs(r.normal(0,11))+2),0,-1,cv2.LINE_AA)
    return cv2.cvtColor(b,cv2.COLOR_GRAY2BGR)
PAW={"p1":(.8,.42),"p2":(.78,.42),"p3":(.78,.33),"p4":(.74,.28),"p5":(.46,.28),"s4f":(.80,.47),"s4a":(.72,.40),"s4b":(.72,.42),"s4c":(.6,.42),"s4d":(.6,.42),"s4e":(.55,.42)}
def pic(t):
    if t<1.8:                       # REAL
        u=t/1.8;return R(round(48+u*53),round(430+ez(u)*520))
    if t<2.95:                      # T1 melt into anime, same pose, then push in
        a=cam(K("A"),1+.16*ez((t-2.15)/.9),.62,.3)
        k=ez((t-1.8)/.32);return a if k>=1 else cv2.addWeighted(R(101,950),1-k,a,k,0)
    if t<4.3:
        u=(t-2.95)/1.35;a=cam(K("k_up"),1.05+.13*u,.4,.45);return a
    if t<6.3:
        u=(t-4.3)/2;n="closed" if 4.75<t<4.95 or t>6.15 else "s3";return cam(K(n),1.12-.1*ez(u*1.4),.42,.45,0,-40*(1-ez(u*2)))
    if t<6.9:
        u=(t-6.3)/.6;dx,dy=sh(t,8);return lines(cam(K("s2b"),1.12+.25*u,.38,.72,dx,dy),int(t*12),.38,.68,.7,255,90,.3)
    if t<9.2:
        k=int((t-6.9)*12);Q=["p3","p5","p4"];n=Q[k%3];dx,dy=sh(t,13);dx-=85 if n=="p3" else 0;a=cam(K(n),1.2,.5,1.0,dx,dy)
        a=cv2.addWeighted(a,.8,cam(K(Q[(k-1)%3]),1.2,.5,1.0,dx,dy),.2,0);a=lines(a,k,op=.7);g=np.random.default_rng(k);x,y=PAW[n]
        for _ in range(2):a=burst(a,x*W+g.normal(0,60),y*H+g.normal(0,90),g.uniform(60,125),g.uniform(0,3))
        return a
    if t<11.4:
        u=(t-9.2)/2.2;return cam(K("closed"),1.25+.06*u,.42,.42,9*math.sin(t*13),7*math.sin(t*6.5),1.2*math.sin(t*6.5))
    if t<12.35:
        u=(t-11.4)/.95;dx,dy=sh(t,5);a=cam(K("k_eye"),1+.22*ez(u),.48,.42,dx,dy)
        z=1+.22*ez(u);r=int(92*z);cx=int(.48*W+(.487*W-.48*W)*z+dx);cy=int(.42*H+dy)   # dog reflected in the eye
        d=cv2.resize(K("s3")[330:330+1080],(2*r,2*r));q=np.zeros((2*r,2*r),np.float32);cv2.circle(q,(r,r),r-8,1,-1);q=cv2.GaussianBlur(q,(0,0),9)[...,None]*.72
        s=a[cy-r:cy+r,cx-r:cx+r];a[cy-r:cy+r,cx-r:cx+r]=(s*(1-q)+d*q*.9).astype(np.uint8);return a
    if t<13.4:
        u=(t-12.35)/1.05;dx,dy=sh(t,7);return lines(cam(K("k_shockf"),1.05+.12*u,.45,.55,dx,dy),int(t*12),.45,.58,.8,20,70,.42)
    if t<16.6:
        u=(t-13.4)/3.2;a=cam(K("k_leap"),.98+.42*u*u+.04,.5,.33,0,260*(1-ez(u*2.2))*1-20*u,-5+9*u)
        px,py=.5*W+(.5-.02)*0+(.487*W-.5*W)*(1.02+.42*u*u),.33*H+(.135*H-.33*H)*(1.02+.42*u*u)+260*(1-ez(u*2.2))-20*u
        if u>.3:a=glow(a,px,py,60+150*u,1.5*ez((u-.3)/.5))
        r=np.random.default_rng(9)
        for i in range(40):
            x=r.uniform(0,W);y=(r.uniform(0,H)+t*r.uniform(150,500))%H;s=r.uniform(3,9)*(1+.5*math.sin(t*9+i));cv2.circle(a,(int(x),int(y)),int(s),(190,240,255),-1,cv2.LINE_AA)
        if u>.55:a=lines(a,int(t*12),.5,.35,.65,255,80,.4)
        if u>.94:a=np.clip(a.astype(np.float32)+255*(u-.94)/.06,0,255).astype(np.uint8)
        return a
    if t<17.5:
        a=cam(ink(),1.06-.05*ez((t-16.6)/.5),.6,.4);return 255-a if 16.9<t<17.0 else a
    if t<20:
        u=(t-17.5)/2.5;a=cam(K("boop2"),1.01);x=.72*W+120*math.sin(t*2.6);y=.1*H+u*.72*H;r=np.random.default_rng(1)
        for i in range(26):
            th=r.uniform(-1.1,1.1)+.5*math.sin(t*2.6);l=r.uniform(25,60);p=(int(x+r.normal(0,7)),int(y+r.normal(0,7)));cv2.line(a,p,(int(p[0]+l*math.sin(th)),int(p[1]-l*math.cos(th))),(45,int(r.uniform(85,130)),int(r.uniform(170,220))),4,cv2.LINE_AA)
        return a
    if t<20.75:u=(t-20)/.75;return dark(cam(K("s10af"),1.04+.05*u,.4,.4),.15+.25*u)
    if t<21.75:u=(t-20.75);dx,dy=sh(t,4);return dark(cam(K("k_scaredf"),1.02+.08*u,.5,.65,dx,dy),.35+.4*u)
    if t<22.6:
        u=(t-21.75)/.85;dx,dy=sh(t,6*u);return dark(cam(K("s10bf" if u<.5 else "s10cf"),1.05+.2*u,.45,.5,dx,dy),.5-.1*u)
    if t<23.15:
        u=(t-22.6)/.55;return cam(K("s11af"),1.05+.25*u,.3,.6,0,40*ez(u))
    if t<24.4:
        u=(t-23.15)/1.25;v=ez(u/.72);top=int(H*(1.05-1.25*v))          # giant tongue sweeps bottom -> top
        st=1+.16*math.sin(math.pi*min(1,u/.8));a=K("k_scaredf");M=np.float32([[1,0,0],[0,st,H*.72*(1-st)-30*v]])
        a=cam(cv2.warpAffine(a,M,(W,H),borderMode=cv2.BORDER_REPLICATE),1.1,.5,.6)
        c=W*.54+30*math.sin(t*9);hw=270;S=np.zeros((H*2,W,4),np.uint8)
        for col,g in(((45,20,70),14),((135,115,240),0)):
            pts=[(c-hw-g,H*2)]+[(c-hw*math.cos(q)-(g if q<1.57 else -g),max(0,top)-0+ (hw-hw*math.sin(q))*1.0+(top if top<0 else 0)-g) for q in np.linspace(0,np.pi,40)]+[(c+hw+g,H*2)]
            cv2.fillPoly(a,[np.int32(pts)],col,cv2.LINE_AA)
        cv2.line(a,(int(c),max(0,top+120)),(int(c+15),H),(95,75,205),16,cv2.LINE_AA);cv2.line(a,(int(c-hw*.55),max(0,top+190)),(int(c-hw*.5),H),(190,180,252),26,cv2.LINE_AA)
        if u>.72:                                      # tongue leaves upward: wet spiky kitten
            q=ez((u-.72)/.08);b=cam(K("k_scaredf"),1.1,.5,.6,10*math.sin(t*60)*(1-u),0);cut=int(H*(1-q));a[cut:]=b[cut:]
        g=np.random.default_rng(4)
        for _ in range(26):
            x0,y0=c+g.normal(0,300),H*.55-v*300+g.normal(0,260);cv2.circle(a,(int(x0),int(y0+500*max(0,u-.5)**2)),int(g.uniform(6,18)),(250,235,215),-1,cv2.LINE_AA)
        return a
    if t<27.4:
        if t<26.4:n="s12a"
        else:return cam(K("B"),1+.09*(1-ez((t-26.4)/.96)),.5,.75)
        return cam(K(n),1.05,.5,.6,0,14*math.exp(-(t-24.4)*6)*math.sin(t*50))
    return R(min(228,210+int((t-27.4)*30/2.6)),500)        # T2 snap to REAL
SUB=[(2.2,4.3,"So. You are the final boss."),(5.0,6.3,"I'm the dog."),(6.4,8.4,"Hundred Paw Storm!"),(9.45,11.4,"Lower. A little to the left."),(11.6,13.4,"He feels nothing?!"),(13.6,14.7,"My Secret Art..."),(14.9,16.6,"Heaven's Tiny Claw!"),(20.45,22.6,"So this is how it ends..."),(23.4,24.4,"Bath time."),(25.65,27.8,"He fled. I win.")]
def frame(t):
    a=pic(t)
    for s,e,x in SUB:
        if s<=t<e:
            im=Image.fromarray(a[...,::-1]);ImageDraw.Draw(im).text((W/2,H*.775),x,font=F,fill="white",stroke_width=7,stroke_fill="black",anchor="mm");a=np.array(im)[...,::-1]
    return np.ascontiguousarray(a)
if __name__=="__main__":
    if sys.argv[1]=="sheet":
        T=[23.45,23.7,.1,1.0,1.75,1.95,2.12,2.9,3.6,4.85,5.5,6.6,7.3,7.9,8.5,10,11.9,13,14,15.6,16.8,18.7,20.5,21.5,22.1,22.5,22.9,23.3,24.2,24.6,25.6,26.9,27.38,27.42,28.2,29]
        I=[cv2.resize(frame(t),(216,384)) for t in T];I+=[I[0]*0]*(-len(I)%9);cv2.imwrite("sheet.jpg",np.vstack([np.hstack(I[i:i+9]) for i in range(0,len(I),9)]))
    else:
        a,b,o=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
        p=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p {o}".split(),stdin=subprocess.PIPE)
        for i in range(a,b):p.stdin.write(frame(i/FPS).tobytes())
        p.stdin.close();p.wait()
