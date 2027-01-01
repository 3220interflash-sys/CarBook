"""Fills the frames between rendered ones by following the movement in the picture."""
import cv2,numpy as np
D=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
def between(a,b,k=.5):
    g=[cv2.cvtColor(x,cv2.COLOR_BGR2GRAY) for x in(a,b)]; f=D.calc(g[0],g[1],None); r=D.calc(g[1],g[0],None); h,w=g[0].shape; X,Y=np.meshgrid(np.arange(w,dtype=np.float32),np.arange(h,dtype=np.float32))
    A=cv2.remap(a,X-k*f[...,0],Y-k*f[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32); B=cv2.remap(b,X-(1-k)*r[...,0],Y-(1-k)*r[...,1],cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32); return np.clip(A*(1-k)+B*k,0,255).astype(np.uint8)
