import cv2,numpy as np
def soft(m):return cv2.GaussianBlur(m.astype(np.float32),(0,0),1.2)[...,None]
for n,boxes in dict(k_shock=[(20,590,190,780),(260,640,450,830)],k_scared=[(150,560,330,720),(350,560,520,720)]).items():
    a=cv2.imread(f"k/{n}.png");h=cv2.cvtColor(a,cv2.COLOR_BGR2HSV);m=np.zeros(a.shape[:2],bool)
    for x0,y0,x1,y1 in boxes:m[y0:y1,x0:x1]=True
    m&=(h[...,0]>32)&(h[...,0]<105)&(h[...,1]>40);b=h.copy();b[...,0]=17;b[...,1]=np.clip(h[...,1].astype(int)*1.3+50,0,255);b=cv2.cvtColor(b,cv2.COLOR_HSV2BGR);k=soft(m)
    cv2.imwrite(f"k/{n}f.png",a*(1-k)+b*k);print(n,m.sum())
for n in("s10a","s10b","s10c","s11a"):
    a=cv2.imread(f"k/{n}.png");h=cv2.cvtColor(a,cv2.COLOR_BGR2HSV);m=(h[...,0]>85)&(h[...,0]<135)&(h[...,1]>45);m[:150]=0;m[620:]=0;m[:,540:]=0
    b=h.copy();b[...,0]=9;b=cv2.cvtColor(b,cv2.COLOR_HSV2BGR);k=soft(m);cv2.imwrite(f"k/{n}f.png",a*(1-k)+b*k);print(n,m.sum())
