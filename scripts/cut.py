import numpy as np, cv2
from PIL import Image

def cutout(path, thr=248, feather=2.0):
    """Flood-fill from the borders: only white connected to the frame edge becomes transparent.
    Keeps white plates / rice inside the food silhouette."""
    im = Image.open(path).convert("RGB")
    a  = np.asarray(im).astype(np.float32)
    gray = a.min(axis=2)                      # darkest channel
    white = (gray >= thr).astype(np.uint8)
    h, w = white.shape
    flood = np.zeros((h+2, w+2), np.uint8)
    mask = white.copy()
    cv2.floodFill(mask, flood, (0,0), 1, loDiff=0, upDiff=0, flags=4|cv2.FLOODFILL_MASK_ONLY|(255<<8))
    bg = (mask == 1)                           # background reachable from the corner
    alpha = (~bg).astype(np.float32)
    # feather the edge a little using distance from white
    d = cv2.distanceTransform((~bg).astype(np.uint8), cv2.DIST_L2, 5)
    soft = np.clip(d/feather, 0, 1)
    alpha = alpha*soft + alpha*(1-soft)*0.0
    alpha = np.clip(alpha*255, 0, 255).astype(np.uint8)
    rgba = np.dstack([a.astype(np.uint8), alpha])
    return Image.fromarray(rgba, "RGBA")

def trim(img, pad=0):
    a = np.asarray(img)[:,:,3]
    ys, xs = np.where(a > 8)
    if not len(xs): return img
    b = (xs.min(), ys.min(), xs.max()+1, ys.max()+1)
    b = (max(0,b[0]-pad), max(0,b[1]-pad), min(img.width,b[2]+pad), min(img.height,b[3]+pad))
    return img.crop(b)

def ascii_view(img, cols=56):
    g = np.asarray(img.convert("RGBA"))
    a = g[:,:,3].astype(float)
    rgb = g[:,:,:3].astype(float)
    lum = (0.299*rgb[:,:,0]+0.587*rgb[:,:,1]+0.114*rgb[:,:,2])
    lum[a<40] = 255
    rows = int(cols * lum.shape[0]/lum.shape[1])
    small = cv2.resize(lum, (cols, max(rows,1)), interpolation=cv2.INTER_AREA)
    ramp = " .:-=+*#%@"
    out=[]
    for r in small:
        out.append("".join(ramp[min(9,int((255-v)/25.6))] for v in r))
    return "\n".join(out)
