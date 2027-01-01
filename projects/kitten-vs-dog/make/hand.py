import cv2,numpy as np
a=cv2.imread("k/s3.png");m=np.zeros(a.shape[:2],np.uint8)
E=((92,279,36),(297,284,46))
for x,y,r in E:cv2.ellipse(m,(x,y),(r,30),0,0,360,255,-1)
b=cv2.inpaint(a,m,9,cv2.INPAINT_TELEA);g=np.random.default_rng(2)
for x,y,r in E:                       # fur strokes, then a happy closed-eye curve
    for _ in range(150):
        px,py=x+g.uniform(-r,r),y+g.uniform(-26,26)
        if ((px-x)/r)**2+((py-y)/28)**2<1:
            c=b[int(py),int(px)].astype(float)*g.uniform(.82,1.15);cv2.line(b,(int(px),int(py)),(int(px+g.uniform(-4,4)+(px-x)*.12),int(py+g.uniform(7,15))),c.clip(0,255).tolist(),2,cv2.LINE_AA)
    t=np.linspace(0,np.pi,30);rr=r-8
    o=[(x-rr*np.cos(q),y+10-20*np.sin(q)) for q in t];i=[(x-rr*np.cos(q),y+10-12*np.sin(q)) for q in t[::-1]]
    cv2.fillPoly(b,[np.int32(np.array(o+i)*16)],(14,18,38),cv2.LINE_AA,4)
cv2.imwrite("k/closed.png",b)
# furry leg
S=3;h,w=a.shape[:2];L=np.zeros((h*S,w*S,3),np.uint8);A=np.zeros((h*S,w*S),np.uint8)
n=90;u=np.linspace(0,1,n);cx=190+u*350+30*np.sin(u*3);cy=548+u*500;hw=36+u*48;dx,dy=np.gradient(cx),np.gradient(cy);q=np.hypot(dx,dy);nx,ny=-dy/q,dx/q
jag=lambda:np.where(g.random(n)<.16,g.uniform(3,7,n),0)*(u>.1)
l=np.c_[cx+nx*(hw+jag()),cy+ny*(hw+jag())];r=np.c_[cx-nx*(hw+jag()),cy-ny*(hw+jag())];P=np.int32(np.r_[l,r[::-1]]*S)
def paint(p,c):cv2.fillPoly(L,[p],c,cv2.LINE_AA);
cv2.polylines(A,[P],True,255,9*S,cv2.LINE_AA);cv2.fillPoly(A,[P],255);L[:]=(30,34,50);paint(P,(240,246,250))
l0=np.c_[cx+nx*hw,cy+ny*hw];sh=np.int32(np.r_[l0,(l0-np.c_[nx,ny]*(hw*.55)[:,None])[::-1]]*S);paint(sh,(198,200,214))
for s,e in((.42,.5),(.58,.68),(.77,.9)):
    i=[k for k in range(n) if s<u[k]<e];c=np.c_[cx,cy];k1=[c[k]-np.array([nx[k],ny[k]])*hw[k] for k in i];k2=[c[k]+np.array([nx[k],ny[k]])*hw[k]*(.55*np.sin(np.pi*(j+.5)/len(i))-.35) for j,k in enumerate(i)]
    paint(np.int32(np.array(k1+k2[::-1])*S),(52,60,78))
for x,y,rx in((163,552,21),(186,532,22),(216,530,21)):
    for z,c,v in((A,255,4),):cv2.ellipse(z,(x*S,y*S),((rx+v)*S,(21+v)*S),0,0,360,c,-1,cv2.LINE_AA)
    cv2.ellipse(L,(x*S,y*S),((rx+4)*S,25*S),0,0,360,(30,34,50),-1,cv2.LINE_AA);cv2.ellipse(L,(x*S,y*S),(rx*S,21*S),0,0,360,(246,250,253),-1,cv2.LINE_AA)
cv2.ellipse(L,(204*S,566*S),(33*S,27*S),0,0,360,(244,249,252),-1,cv2.LINE_AA)
L=cv2.resize(L,(w,h),interpolation=cv2.INTER_AREA);A=cv2.resize(A,(w,h),interpolation=cv2.INTER_AREA)[...,None]/255.
cv2.imwrite("k/boop2.png",(a*(1-A)+L*A).astype(np.uint8))
