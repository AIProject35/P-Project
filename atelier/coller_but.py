import sys, numpy as np, os
from PIL import Image
from scipy.ndimage import distance_transform_edt as edt
S=sys.argv[1]+'/'; D=sys.argv[2]+'/'   # dossier des rangees rendues par planche_but.js, dossier assets
M=np.array(Image.open(D+'foule-m.webp').convert('RGB')); L=np.array(Image.open(D+'foule-l.webp').convert('RGB')); print(M.shape,L.shape)
for r in (13,14,15,17):
    a=np.array(Image.open(S+f'r{r}_a.png').convert('RGBA')).astype(np.float64); l=np.array(Image.open(S+f'r{r}_l.png').convert('RGBA')).astype(np.float64)
    al=(a[...,3:]>127)*1.; f=lambda x:x.reshape(112,4,2048,4,-1).mean((1,3)); w=f(al)[...,0]; ca=f(a[...,:3]*al)/np.maximum(w,1e-6)[...,None]; cl=f(l[...,:3]*al)/np.maximum(w,1e-6)[...,None]
    ok=w>.35
    # dans chaque case, la couleur déborde sur le fond pour des contours propres
    for k in range(32):
        s=slice(k*64,k*64+64); j=edt(~ok[:,s],return_distances=False,return_indices=True)
        for c in (ca,cl): c[:,s]=c[:,s][j[0],j[1]]
    y=r*112; M[y:y+112]=np.clip(ca,0,255); L[y:y+112,:,0]=np.clip(cl[...,0],0,255); L[y:y+112,:,1]=np.clip(w*255,0,255); L[y:y+112,:,2]=np.clip(cl[...,1],0,255)
    haut=[int(np.where(w[:,k*64:k*64+64].max(1)>.3)[0].min()) for k in range(8,16)]; print(r,'haut',haut)
Image.fromarray(M).save(D+'foule-m.webp',quality=88,method=6); Image.fromarray(L).save(D+'foule-l.webp',quality=88,method=6); print([os.path.getsize(D+f'foule-{q}.webp')//1024 for q in 'ml'])
