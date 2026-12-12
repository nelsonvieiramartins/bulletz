import numpy as np,cv2,sys
im=cv2.imread('out/holo_raw.png').astype(np.float32)/255
lum=im.max(2,keepdims=True); br=im*np.clip((lum-0.35)/0.65,0,1)
bloom=cv2.GaussianBlur(br,(0,0),6)*0.55+cv2.GaussianBlur(br,(0,0),22)*0.45+cv2.GaussianBlur(br,(0,0),60)*0.25
out=im+bloom
# chromatic aberration
sh=3; b,g,r=cv2.split(out)
M=np.float32([[1,0,sh],[0,1,0]]); r=cv2.warpAffine(r,M,(r.shape[1],r.shape[0]),borderMode=cv2.BORDER_REFLECT)
M=np.float32([[1,0,-sh],[0,1,0]]); b=cv2.warpAffine(b,M,(b.shape[1],b.shape[0]),borderMode=cv2.BORDER_REFLECT)
out=cv2.merge([b,g,r])
h,w=out.shape[:2]
scan=np.ones((h,1,1),np.float32); scan[::3]=0.82; out*=scan
yy,xx=np.mgrid[0:h,0:w]; vig=1-0.45*(((xx-w/2)/(w/2))**2+((yy-h/2)/(h/2))**2)/2; out*=vig[...,None]
out+=np.random.default_rng(1).normal(0,0.012,out.shape).astype(np.float32)
cv2.imwrite(sys.argv[1],np.clip(out*255,0,255).astype(np.uint8))
