"""Silent walkthrough loop from a church's photos: slow camera moves with cross-fades.
usage: walk.py out.mp4 photo1 [photo2 ...]   (also writes out.jpg, the poster)"""
import sys,os,subprocess
import cv2,numpy as np
from PIL import Image,ImageOps
W,H,FPS=1280,720,25
SHOT,FADE=5.0,1.2
def load(p):
    im=ImageOps.exif_transpose(Image.open(p)).convert('RGB');a=np.asarray(im)
    return a
def ease(t): return t*t*(3-2*t)*.5+t*.5
def path(a,k):
    """start and end windows (cx,cy,w) in source pixels: tall photos tilt, wide ones pan, others push in"""
    h,w=a.shape[:2];r=W/H
    base=min(w,h*r)
    if w/h<1.15:   # tilt up, floor to vault
        ww=base;hh=ww/r;return (w/2,min(h*.58,h-hh/2),ww),(w/2,max(hh/2,h*.27),ww*.95)
    if w/h>2.0:    # pan along
        ww=base;return (ww/2,h/2,ww),(w-ww/2,h/2,ww)
    s=(w/2,h/2,base);e=(w/2,h*.47,base*.84)
    return (s,e) if k%2==0 else ((w*.47,h*.48,base*.86),(w/2,h/2,base))
def frame(a,p,t):
    s,e=p;t=ease(min(max(t,0),1));cx,cy,ww=[s[i]+(e[i]-s[i])*t for i in range(3)]
    h,w=a.shape[:2];hh=ww*H/W;cx=min(max(cx,ww/2),w-ww/2);cy=min(max(cy,hh/2),h-hh/2);z=W/ww
    M=np.float32([[z,0,W/2-cx*z],[0,z,H/2-cy*z]])
    return cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_CUBIC if z>1 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def main(out,ps):
    A=[]
    for p in ps:
        a=load(p);h,w=a.shape[:2];base=min(w,h*W/H)
        if base>1900: s=1900/base;a=cv2.resize(a,None,fx=s,fy=s,interpolation=cv2.INTER_AREA)
        A.append(a)
    if len(A)==1: A=A*2;P=[path(A[0],0)];P.append((P[0][1],P[0][0]));shot=6.5
    else: P=[path(a,k) for k,a in enumerate(A)];shot=SHOT if len(A)<5 else 4.2
    N=len(A);step=shot-FADE;tot=int(round(N*step*FPS))
    ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-an','-c:v','libx264','-preset','medium','-b:v','1100k','-maxrate','1800k','-bufsize','3600k','-pix_fmt','yuv420p','-movflags','+faststart',out],stdin=subprocess.PIPE)
    for i in range(tot):
        t=i/FPS+FADE;k=int(t//step);u=t-k*step
        f=frame(A[k%N],P[k%N],(u+0)/shot)
        if u<FADE:   # previous shot is still finishing (wraps, so the loop has no seam)
            j=(k-1)%N;g=frame(A[j],P[j],(u+step)/shot);x=u/FADE;f=cv2.addWeighted(f,x,g,1-x,0)
        if i==0: Image.fromarray(f).save(out[:-4]+'.jpg',quality=82)
        ff.stdin.write(f.tobytes())
    ff.stdin.close();ff.wait()
if __name__=='__main__': main(sys.argv[1],sys.argv[2:])
