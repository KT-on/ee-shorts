import cv2, numpy as np
names=["thinking","shocked","happy","dizzy","excited","smug","proud","scared","confused"]
res={}
for i,n in enumerate(names,1):
    im=cv2.imread(f'raw/{i}.png',cv2.IMREAD_UNCHANGED)
    b,g,r,a=cv2.split(im)
    # body-blue mask: blue dominant, fairly saturated
    blue=((b.astype(int)-r.astype(int))>90)&(a>200)&(b>180)
    m=blue.astype(np.uint8)*255
    # remove arms: opening with big disk
    m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(41,41)))
    cn,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    f=np.zeros_like(m); cv2.drawContours(f,cn,-1,255,-1)
    body=cv2.morphologyEx(f,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(301,301)))
    cnts,_=cv2.findContours(body,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    c=max(cnts,key=cv2.contourArea)
    (x,y),rad=cv2.minEnclosingCircle(c)
    # robust: fit circle to contour points (least squares)
    P=c[:,0,:].astype(float); A=np.c_[2*P,np.ones(len(P))]; bb=(P**2).sum(1)
    keep=np.ones(len(P),bool)
    for it in range(6):
        cx,cy,cc=np.linalg.lstsq(A[keep],bb[keep],rcond=None)[0]; R=np.sqrt(cc+cx**2+cy**2)
        d=np.abs(np.hypot(P[:,0]-cx,P[:,1]-cy)-R)
        keep=d<np.percentile(d,60)+3
    res[n]=(cx,cy,R); print(n, round(cx),round(cy),round(R))
np.save('circles.npy',res)
