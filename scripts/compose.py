import sys; sys.path.insert(0,"/tmp")
from cut import *
import numpy as np, cv2
from PIL import Image

def largest_only(img):
    a=(np.asarray(img)[:,:,3]>10).astype(np.uint8)
    n,lab,stats,cent=cv2.connectedComponentsWithStats(a,8)
    if n<=2: return img
    keep=1+int(np.argmax(stats[1:,cv2.CC_STAT_AREA]))
    out=np.asarray(img).copy(); out[lab!=keep,3]=0
    return trim(Image.fromarray(out,"RGBA"))

def place(canvas, img, x, y, w):
    h=int(round(w*img.height/img.width))
    r=img.resize((w,h), Image.LANCZOS)
    canvas.alpha_composite(r,(x,y))
    return (x,y,x+w,y+h)

def composite(spec, out, size=1024):
    c=Image.new("RGBA",(size,size),(255,255,255,255))
    boxes=[]
    for path,w,anchor in spec:          # anchor: (fx, fy) normalised target for the item's bbox
        im=trim(cutout(path))
        h=int(round(w*im.height/im.width))
        x=int(round(anchor[0]*size-w/2)); y=int(round(anchor[1]*size-h/2))
        boxes.append(place(c,im,x,y,w))
    # pure white bg (no alpha) for JPEG
    bg=Image.new("RGB",(size,size),(255,255,255)); bg.paste(c,(0,0),c)
    bg.save(out,"JPEG",quality=95)
    a=np.asarray(bg.convert("RGB")).astype(int); nw=(a.min(axis=2)<238)
    ys,xs=np.where(nw)
    print(f"{out}: content bbox=({xs.min()},{ys.min()})-({xs.max()},{ys.max()}) "
          f"w={(xs.max()-xs.min())/size:.2f}C h={(ys.max()-ys.min())/size:.2f}C "
          f"ratio={(xs.max()-xs.min())/(ys.max()-ys.min()):.2f} fill={nw.mean()*100:.1f}%")
    return bg

J="food/jb/"
# 1-pc Chickenjoy + Palabok  (official Jollibee photos, official layout geometry)
composite([(J+"1_pc_chickenjoy_solo.img", 690, (0.373,0.755)),
           (J+"pork_free_palabok_solo.img",620, (0.664,0.402))], J+"jb_cj_palabok.jpg")
# 1-pc Chickenjoy + Jolly Spaghetti
sp=largest_only(cutout(J+"jolly_spaghetti_solo.img"))
sp.save("/tmp/_sp.png")
composite([(J+"1_pc_chickenjoy_solo.img", 660, (0.360,0.760)),
           ("/tmp/_sp.png",                 600, (0.668,0.400))], J+"jb_cj_spaghetti.jpg")
