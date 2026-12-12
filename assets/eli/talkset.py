import cv2, numpy as np
im=cv2.imread('sprites/happy.png',cv2.IMREAD_UNCHANGED)
bgr=im[:,:,:3].copy(); a=im[:,:,3]
def comp_mask(img, seeds, thr=80):
    b,g,r=[img[:,:,i].astype(int) for i in range(3)]
    nonblue=(((b-r)<thr)&(a>200)).astype(np.uint8)
    n,lab=cv2.connectedComponents(nonblue)
    m=np.zeros(img.shape[:2],np.uint8)
    for (x,y) in seeds:
        l=lab[y,x]
        if l>0: m[lab==l]=255
    return m
def inpaint_comp(img, seeds, dil=9):
    m=cv2.dilate(comp_mask(img,seeds),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(dil,dil)))
    return cv2.inpaint(img,m,7,cv2.INPAINT_TELEA)
INK=(23,14,10); NAVY=(138,63,11); TONG=(122,107,255); WHITE=(250,250,250)
SS=4
def draw_on(base, fn):
    """draw antialiased by supersampling a mouth layer"""
    H,W=base.shape[:2]
    lay=np.zeros((H*SS,W*SS,3),np.uint8); msk=np.zeros((H*SS,W*SS),np.uint8)
    fn(lay,msk)
    lay=cv2.resize(lay,(W,H),interpolation=cv2.INTER_AREA); msk=cv2.resize(msk,(W,H),interpolation=cv2.INTER_AREA)[:,:,None]/255.
    return (base*(1-msk)+lay*msk).astype(np.uint8)
def P(x,y): return (int(x*SS),int(y*SS))
def dshape(w,h,cx=748,cy=800):
    # D-shaped mouth: flat-ish top, round bottom
    top=[(cx-w/2+t*w, cy+ 6*np.sin(np.pi*t)) for t in np.linspace(0,1,30)]
    bot=[(cx+w/2*np.cos(t), cy+h*np.sin(t)) for t in np.linspace(0,np.pi,40)]
    return np.array([P(x,y) for x,y in top+bot],np.int32)
def mouth_D(w,h,teeth=True,tongue=True):
    def f(lay,msk):
        pts=dshape(w,h)
        for L,(col,th) in ((lay,(INK,-1)),(msk,(255,-1))): cv2.fillPoly(L,[pts],col if L is lay else 255,cv2.LINE_AA)
        if tongue and h>40:
            tm=np.zeros_like(msk); cv2.ellipse(tm,P(748,812+h*0.78),(int(w*0.30*SS),int(h*0.42*SS)),0,0,360,255,-1,cv2.LINE_AA)
            inside=np.zeros_like(msk); cv2.fillPoly(inside,[pts],255,cv2.LINE_AA); tm=cv2.bitwise_and(tm,inside)
            lay[tm>0]=TONG
        if teeth and h>40:
            cv2.ellipse(lay,P(746,820),(int(w*0.36*SS),int(h*0.16*SS)),0,0,180,WHITE,-1,cv2.LINE_AA)
        cv2.polylines(lay,[pts],True,INK,int(7*SS),cv2.LINE_AA); cv2.polylines(msk,[pts],True,255,int(7*SS),cv2.LINE_AA)
    return f
def mouth_closed():
    def f(lay,msk):
        pts=np.array([P(746+x, 822+ 0.0042*x*x*-1+ 28 - 0.0*x) for x in np.linspace(-70,70,40)],np.int32)
        pts=np.array([P(748+x, 822 - 28*(1-(x/70)**2)*-1 - 28) for x in np.linspace(-70,70,40)],np.int32)
        cv2.polylines(lay,[pts],False,INK,int(11*SS),cv2.LINE_AA); cv2.polylines(msk,[pts],False,255,int(11*SS),cv2.LINE_AA)
    return f
nomouth=inpaint_comp(bgr,[(748,829),(748,850),(748,800)])
out={}
out['mouth_closed']=draw_on(nomouth,mouth_closed())
out['mouth_slight']=draw_on(nomouth,mouth_D(120,38,teeth=False,tongue=False))
out['mouth_mid']=draw_on(nomouth,mouth_D(190,95))
out['mouth_open']=bgr
# blink: inpaint eyes region and draw closed-eye arcs
def eyes_region(img):
    b,g,r=[img[:,:,i].astype(int) for i in range(3)]
    return img
em=comp_mask(nomouth,[(630,684),(843,659),(630,640),(843,620)])
em=cv2.dilate(em,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(11,11)))
ring=cv2.dilate(em,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(41,41)))&~em
noeyes=nomouth.copy()
n,lab=cv2.connectedComponents(em)
for l in range(1,n):
    comp=(lab==l); rr=cv2.dilate(comp.astype(np.uint8)*255,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(41,41)))>0
    rr&=~comp; rr&=(a>200)
    col=np.median(nomouth[rr],axis=0); noeyes[comp]=col
noeyes=cv2.inpaint(noeyes,cv2.dilate(em,np.ones((3,3),np.uint8))-cv2.erode(em,np.ones((9,9),np.uint8)),5,cv2.INPAINT_TELEA)
def blink_arcs(lay,msk):
    for cx,cy in ((630,700),(843,676)):
        pts=np.array([P(cx+x, cy+ 22*(1-(x/70)**2)) for x in np.linspace(-70,70,40)],np.int32)
        cv2.polylines(lay,[pts],False,INK,int(11*SS),cv2.LINE_AA); cv2.polylines(msk,[pts],False,255,int(11*SS),cv2.LINE_AA)
out['blink']=draw_on(draw_on(noeyes,blink_arcs),mouth_closed())
for k,v in out.items():
    cv2.imwrite(f'sprites/{k}.png',np.dstack([v,a]))
tiles=[]
for k,v in out.items():
    bg=np.full(v.shape,(23,14,10),np.uint8); al=a[:,:,None]/255.
    c=(v*al+bg*(1-al)).astype(np.uint8)[450:1150,350:1050]
    cv2.putText(c,k,(20,60),cv2.FONT_HERSHEY_SIMPLEX,1.6,(200,200,200),3); tiles.append(cv2.resize(c,(350,350)))
cv2.imwrite('talk_check.png',np.hstack(tiles))
