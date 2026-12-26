"""Lights the drawn figure for the X-ray style: masks from the page -> normals -> key/rim lights -> bloom -> film tone.
All shapes are our own drawings; no footage. TH holds the game's colours (set by make_styled_short.py)."""
import base64, numpy as np, cv2
F=np.float32; W,H=1080,1920; TH={}
hexc=lambda s:np.array([int((s if len(s)==7 else '#'+''.join(c*2 for c in s[1:]))[i:i+2],16) for i in(1,3,5)],F)/255
lin=lambda c:np.power(np.asarray(c,F),2.2)
cl=lambda a,l=0.,h=1.:np.clip(a,l,h)
A3=lambda v:np.array(v,F)
def G(a,s):
    if s<7: return cv2.GaussianBlur(a,(0,0),s)
    k=2 if s<16 else 4 if s<40 else 8; h,w=a.shape[:2]; b=cv2.resize(a,(max(2,w//k),max(2,h//k)),interpolation=cv2.INTER_AREA); return cv2.GaussianBlur(cv2.resize(cv2.GaussianBlur(b,(0,0),s/k),(w,h),interpolation=cv2.INTER_LINEAR),(0,0),k*.8)
def dec(s): return cv2.imdecode(np.frombuffer(base64.b64decode(s),np.uint8),cv2.IMREAD_UNCHANGED)
def normal(m,sc=1.):
    R=max(3,float(cv2.distanceTransform(np.pad((m>.5).astype(np.uint8),2),cv2.DIST_L2,5).max())); pad=int(R*2.6)+20; q=cv2.copyMakeBorder(m,pad,pad,pad,pad,cv2.BORDER_CONSTANT)
    nx=np.zeros_like(q);ny=np.zeros_like(q)
    for k,w in((.22,.22),(.5,.38),(.95,.40)):
        s=R*k*sc; b=G(q,s); gx=cv2.Sobel(b,cv2.CV_32F,1,0,ksize=3)/8; gy=cv2.Sobel(b,cv2.CV_32F,0,1,ksize=3)/8; nx-=gx*s*3.0*w; ny-=gy*s*3.0*w
    return nx[pad:-pad,pad:-pad],ny[pad:-pad,pad:-pad],R
def folds(h,w,nx_,ny_,amp,seed,shear=0):
    r=np.random.default_rng(seed); a=cv2.resize(r.random((ny_,nx_)).astype(F),(w,h),interpolation=cv2.INTER_CUBIC); b=cv2.resize(r.random((ny_*2,nx_*2)).astype(F),(w,h),interpolation=cv2.INTER_CUBIC)
    q=1-np.abs(a*2-1)**.8+.35*(1-np.abs(b*2-1))
    if shear: M=np.array([[1,shear,-shear*h/2],[0,1,0]],F); q=cv2.warpAffine(q,M,(w,h),borderMode=cv2.BORDER_REFLECT)
    q=G(q,5); return cv2.Sobel(q,cv2.CV_32F,1,0,ksize=5)/64*amp,cv2.Sobel(q,cv2.CV_32F,0,1,ksize=5)/64*amp
def unit(v): v=np.array(v,F); return v/np.linalg.norm(v)
def light(b,L,amb,spec=.35,albedo=None):
    # L: list of (dir toward light, colour, strength, kind)
    C=b['C'] if albedo is None else albedo; n=b['n']; out=C*np.array(amb,F)*b['AO'][...,None]*(.6+.4*(-n[...,1:2]*.5+.5))
    for d,c,s,kind in L:
        d=unit(d); c=np.array(c,F); nd=(n*d).sum(-1)
        if kind=='key': f=cl(nd*.93+.07)**1.25; h=unit(d+np.array([0,0,1],F)); sp=cl((n*h).sum(-1))**(26)*b['S']*spec; out+= (C*f[...,None]+sp[...,None]*.5)*c*s*(b['AO']**1.2)[...,None]
        else: fr=(1-n[...,2])**kind; out+=(C*.55+.45)*(fr*cl(nd*1.25+.1))[...,None]*c*s*(b['AO']**.5)[...,None]
    return out
def sphere(cx,cy,r,rot=(.5,.4,.2)):
    y,x=np.mgrid[int(cy-r-3):int(cy+r+4),int(cx-r-3):int(cx+r+4)].astype(F); u=(x-cx)/r;v=(y-cy)/r;q=u*u+v*v; a=cl((1-np.sqrt(q))*r+.5); z=np.sqrt(np.maximum(0,1-q)); P=np.dstack([u,v,z])
    cx_,sx=np.cos(rot[0]),np.sin(rot[0]);cy_,sy=np.cos(rot[1]),np.sin(rot[1]);cz,sz=np.cos(rot[2]),np.sin(rot[2])
    M=np.array([[1,0,0],[0,cx_,-sx],[0,sx,cx_]])@np.array([[cy_,0,sy],[0,1,0],[-sy,0,cy_]])@np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]]); O=(P@M.astype(F))
    d=np.minimum(np.abs(O[...,0]),np.abs(O[...,1])); 
    for s in(1,-1): d=np.minimum(d,np.abs(np.sqrt((O[...,0]*1)**2*1.0+0)*0+np.hypot(O[...,1]*1.0,O[...,2])*0+ (O[...,0]*s-.62+.0)*1.0*.0+np.abs(np.sqrt(np.maximum(0,(O[...,0]-s*1.18)**2+(O[...,1]*1.0)**2*1.15+ (O[...,2]*.55)**2))-.86)))
    seam=cl((.034-d)/.012); peb=G(np.random.default_rng(1).random(u.shape).astype(F),1.5); peb=(peb-peb.mean())/peb.std(); gx=cv2.Sobel(peb,cv2.CV_32F,1,0)*.018; gy=cv2.Sobel(peb,cv2.CV_32F,0,1)*.018
    n=P.copy(); n[...,0]+=gx*(1-seam); n[...,1]+=gy*(1-seam); n/=np.linalg.norm(n,axis=-1,keepdims=True)
    C=lin([.84,.38,.13])*(1-seam[...,None])+lin([.09,.06,.07])*seam[...,None]
    return dict(A=a,n=n.astype(F),C=C.astype(F),AO=np.ones_like(a),S=np.full_like(a,.6)),(slice(int(cy-r-3),int(cy-r-3)+a.shape[0]),slice(int(cx-r-3),int(cx-r-3)+a.shape[1]))
def tone(img): x=img*.9; x=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14); return cl(np.power(cl(x),1/2.2))
def build(ps,K='#3a4660'):
    X0=min(p['x'] for p in ps)-60;Y0=min(p['y'] for p in ps)-60; X1=max(0,0); q=[]
    for p in ps: a=dec(p['m'])[:,:,3].astype(F)/255; q.append((p,p['x']-X0,p['y']-Y0,a))
    w=max(x+a.shape[1] for _,x,_,a in q)+60; h=max(y+a.shape[0] for _,_,y,a in q)+60
    A=np.zeros((h,w),F);N=np.zeros((h,w,2),F);C=np.zeros((h,w,3),F);AO=np.ones((h,w),F);S=np.zeros((h,w),F); gs=[]
    for t in q:
        if not gs or gs[-1][0]!=t[0]['g']: gs.append((t[0]['g'],[]))
        gs[-1][1].append(t)
    for g,pp in gs:
        full=np.zeros((h,w),F); un={}
        for p,x,y,a in pp:
            if p['f']=='bump': continue
            v=full[y:y+a.shape[0],x:x+a.shape[1]]; np.maximum(v,a,out=v)
            if not p['d']: u=un.setdefault(p['f'],np.zeros((h,w),F)); v=u[y:y+a.shape[0],x:x+a.shape[1]]; np.maximum(v,a,out=v)
        if g!='hg': sh=G(np.roll(full,(13,-5),(0,1)),10)*.62+G(full,30)*.25; AO*=1-cl(sh)*(1-full)*A
        AO=AO*(1-full)+full; UN={}
        for f,u in un.items():
            ys=np.where(u.max(1)>.1)[0];xs=np.where(u.max(0)>.1)[0]
            if not len(ys): continue
            y0,y1,x0,x1=ys[0],ys[-1]+1,xs[0],xs[-1]+1; nx,ny,_=normal(u[y0:y1,x0:x1]); M=np.zeros((h,w,2),F); M[y0:y1,x0:x1,0]=nx; M[y0:y1,x0:x1,1]=ny; UN[f]=M
        skin=sum((v for k,v in un.items() if k not in(K,'#fff','#fbfaf6',*TH.get('gear',()))),np.zeros((h,w),F))
        for p,x,y,a in pp:
            hh,ww=a.shape; sl=(slice(y,y+hh),slice(x,x+ww)); al=a[...,None]
            if p['f']=='bump':
                nx,ny,r=normal(a); s=cl(G(np.pad(a,20),max(1,r*.45))[20:-20,20:-20]*2.1-1.1)*S[sl]*skin[sl]; N[sl][...,0]+=nx*.42*s; N[sl][...,1]+=ny*.42*s; continue
            col=lin(hexc(p['f']))
            if p['d']: C[sl]=C[sl]*(1-al)+col*al; continue
            arm=g in('far','nar'); limb=(arm or g in('lf','ln')) and p['i']<2; cloth=p['f']==K; nx,ny,r=normal(a); wp=.3 if limb else .75 if arm else .5; n=np.stack([nx,ny],-1)*wp+UN[p['f']][sl]*(1-wp)
            if cloth:
                fx,fy=folds(hh,ww,7 if g=='tor' else 6,3,1.5,11 if g=='tor' else 23 if g=='sn' else 31,.12); ed=cl(G(a,7)*1.6-.6); n[...,0]-=fx*ed; n[...,1]-=fy*ed
            N[sl]=N[sl]*(1-al)+n*al; C[sl]=C[sl]*(1-al)+col*al; S[sl]=S[sl]*(1-a)+(0. if cloth else .5 if p['f'].startswith('#f') else 1.)*a
            if arm and not limb: e=G(a,1.5); AO[sl]*=1-.35*cl((1-a)*e*2)*A[sl]
        A=np.maximum(A,full)
    m=np.hypot(N[...,0],N[...,1]); N*=np.where(m>.985,.985/np.maximum(m,1e-6),1)[...,None]; nz=np.sqrt(np.maximum(.02,1-(N**2).sum(-1)))
    # crop to screen
    x0,y0=max(0,-X0),max(0,-Y0); x1,y1=max(x0,min(w,W-X0)),max(y0,min(h,H-Y0))
    c=(slice(y0,y1),slice(x0,x1)); return dict(A=A[c],n=np.dstack([N,nz]).astype(F)[c],C=C[c],AO=AO[c],S=S[c]),(slice(Y0+y0,Y0+y1),slice(X0+x0,X0+x1))
def sph(img,b,shade):
    cx,cy,r,rot=b[:4]; d,s=sphere(cx,cy,r,(.5+rot*.15,-.5,.35+rot)); y0=max(0,-s[0].start);x0=max(0,-s[1].start); y1=min(s[0].stop,H)-s[0].start; x1=min(s[1].stop,W)-s[1].start
    if y1<=y0 or x1<=x0: return
    c=(slice(y0,y1),slice(x0,x1)); d={k:v[c] for k,v in d.items()}; shade(img[s[0].start+y0:s[0].start+y1,s[1].start+x0:s[1].start+x1],d)
yy,xx=np.mgrid[0:H,0:W].astype(F)
def bokeh(seed,cols,w,h,rows,blur):
    r=np.random.default_rng(seed); q=np.zeros((h//4,w//4,3),F)
    for k in range(rows):
        s=13+18*k/(rows-1); y=h*(.03+.94*k/(rows-1))
        for i in range(int(w/(s*2.1))+3):
            x=(i+.5*(k%2))*s*2.1+r.normal(0,s*.25)-s; a=y+r.normal(0,s*.25); c=np.array(cols[r.integers(len(cols))],F)*r.uniform(.5,1.2)
            cv2.ellipse(q,(int(x/4),int((a+s*1.9)/4)),(int(s*1.05/4)+1,int(s*1.5/4)+1),0,0,360,(c*.75).tolist(),-1,cv2.LINE_AA); cv2.circle(q,(int(x/4),int(a/4)),max(1,int(s*.52/4)),(np.array([[.22,.13,.09],[.33,.2,.14],[.14,.08,.06],[.42,.28,.21]][r.integers(4)],F)*r.uniform(.6,1.1)).tolist(),-1,cv2.LINE_AA)
    return cv2.resize(cv2.GaussianBlur(q,(0,0),blur/4),(w,h),interpolation=cv2.INTER_CUBIC)
lin=lin
CROWD=None
def make_crowd():
    global CROWD
    CROWD=bokeh(8,[A3(c) for c in TH['crowd']],1900,1500,14,15)*.75*np.minimum(1,np.minimum(np.arange(1500)/200,(1500-np.arange(1500))/420)).astype(F)[:,None,None]
def beam(x,y,ang,sp,col,s):
    m=np.zeros((H//4,W//4),F); L=2300; p=[(x,y),(x+np.sin(ang-sp)*L,y+np.cos(ang-sp)*L),(x+np.sin(ang+sp)*L,y+np.cos(ang+sp)*L)]; cv2.fillPoly(m,[np.array([[int(a*4),int(b*4)] for a,b in p])],1.,cv2.LINE_AA,4); d=np.hypot(xx[::4,::4]-x,yy[::4,::4]-y); return (cv2.GaussianBlur(m,(0,0),11)*np.exp(-d/1050)*s)[...,None]*np.array(col,F)
_n=np.random.default_rng(9).random((14,14)).astype(F); smoke=cv2.resize(np.tile(_n,(3,3)),(W//2*3,H//2*3),interpolation=cv2.INTER_CUBIC)[H//2:H,W//2:W]
def night(t,wx,cam,gy,k=1.,zoom=1.):
    img=np.zeros((H,W,3),F)+np.array(TH['dark'],F); sx=-410-(-wx)*-.35*1+cam[0]*.3; M=np.array([[zoom,0,-410+np.clip(wx,-1150,1150)*-.30+cam[0]*.3-(zoom-1)*950],[0,zoom,60+cam[1]*.35-(zoom-1)*500]],F); cr=cv2.warpAffine(CROWD,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT); img+=cr*(1.0*np.exp(-((yy-H*.40-cam[1]*.3)/620)**2)+.10)[...,None]
    q=beam(125+20*np.sin(t*1.1),-250,.17+.03*np.sin(t*1.3),.10,[1,.84,.58],.23*k)+beam(925,-250,-.27+.03*np.sin(t*1.1+1),.12,TH['beam'],.26*k)+beam(575,-350,-.03+.02*np.sin(t),.17,TH['mid'],.11*k)
    sm=np.roll(smoke,(int(-t*14),int(t*22)),(0,1))[::2,::2]; img+=cv2.resize(q*(.55+.8*sm[...,None]),(W,H)); img+=(np.exp(-np.hypot((xx-440-cam[0])/310,(yy-880-cam[1])/580)**2))[...,None]*np.array(TH['haze'],F)*k
    hz=gy-140; d=np.maximum(1,yy-hz); u=((xx-540)/d*.5+wx*WXF-cam[0]*WXF)*1.; row=np.floor(u*9); br=np.sin(row*12.9898)*43758.5453; br=br-np.floor(br); g=np.exp(-((xx-440-cam[0])/290)**2)*np.exp(-((yy-gy-30)/125)**2); f=(lin([.32,.2,.18])*((.8+.32*br)*(.05+1.2*g))[...,None])*np.array([1,.93,.92],F); a=cl((yy-hz)/130)[...,None]; return img*(1-a)+f*a
rd=np.random.default_rng(12); DU=[(rd.uniform(0,W),rd.uniform(0,H),rd.choice([1,1,2,2,3]),rd.uniform(.05,.45),rd.uniform(-14,14),rd.uniform(6,26)) for _ in range(150)]
def dust(img,t,k=1.):
    d=np.zeros((H,W),F)
    for x,y,r,a,vx,vy in DU: cv2.circle(d,(int(((x+vx*t)%W)*8),int(((y-vy*t)%H)*8)),int(r*8),float(a),-1,cv2.LINE_AA,3)
    img+=cv2.GaussianBlur(d,(0,0),.9)[...,None]*np.array([1,.75,.6],F)*(.1+.8*np.exp(-((xx-450)/450)**2))[...,None]*k
KB=[((-.8,-.8,.1),[1,.72,.46],1.5,'key'),((.9,-.5,-.1),[1,.8,.55],5,3),((-.8,-.7,-.1),[1,.66,.38],6,3)]
def ov(v,col,a): v[:]=v*(1-a[...,None])+col*a[...,None]
def ln(im,p,w,al=1.): cv2.polylines(im,[np.array([[int(a*16),int(b*16)] for a,b in p],np.int32)],False,float(al),w,cv2.LINE_AA,4)
def xbg(t,cam,gy,k=1.):
    img=np.zeros((H,W,3),F)+np.array(TH['xdark'],F)+(np.exp(-(((xx-475-cam[0])/550)**2+((yy-1000-cam[1])/750)**2)))[...,None]*np.array(TH['xglow'],F); q=np.zeros((H,W),F); hz=gy-215; vx=450+cam[0]*.4
    for i in range(-18,19): ln(q,[(vx+i*47+cam[0]*.05,hz),(vx+i*285+cam[0]*1.2,H+150)],1,.4)
    for j in range(10): y=hz+(H-hz)*(((j+ (0))/9)**2.1); ln(q,[(0,y),(W,y)],1,.4)
    img+=(q*cl((yy-hz)/250+.1))[...,None]*np.array(TH['grid'],F)*k; q2=np.zeros((H,W),F); ln(q2,[(vx+cam[0]*.8+(np.sin(a)*750+130),hz+30+(1-np.cos(a))*380) for a in np.linspace(-1.5,1.5,70)],4); return img+q2[...,None]*np.array(TH['arc'],F)*k
def xfig(b,c1,c2,k=1.,inner=.05): f=1-b['n'][...,2]; lum=b['C'].mean(-1,keepdims=True); return ((f**2.4)[...,None]*np.array(c1,F)*1.5+(f**9)[...,None]*np.array(c2,F)*3.2+inner*np.array(c1,F))*b['A'][...,None]*k*(.75+.5*(lum>.5))
def xball(fl=1.):
    def s(v,d):
        f=1-d['n'][...,2]; q=((f**1.8)[...,None]*np.array([1,.42,.1],F)*2.2+(f**6)[...,None]*2+((d['C'].mean(-1)<.05)*.8)[...,None]*np.array([1.2,.6,.25],F)+.04)*fl+(fl-1)*np.array([.5,.22,.06],F); v[:]=v*(1-d['A'][...,None]*.9)+q*d['A'][...,None]
    return s
def nball(v,d): ov(v,light(d,KB,[.05,.04,.08]),d['A'])
AMB=[.05,.045,.048];PS,PE=2.9,4.35;HAND='R'
def pulse(t): return 2. if t>PE+.03 else float(np.clip((t-PS)/(PE-PS),0,1.15))
def bones(j,t):
    hL=(j['hip'][0]+9*1,j['hip'][1]);hR=(j['hip'][0]-7,j['hip'][1]); sk=np.zeros((H,W),F)
    for ch in([j['head'],j['neck'],j['hip']],[j['sN'],j['neck'],j['sF']],[j['sF'],j['le'],j['lh']],[j['sN'],j['re'],j['rh']],[hR,j['hip'],hL],[hL,j['lk'],j['aL']],[hR,j['rk'],j['aR']]): ln(sk,ch,2,.7)
    for k in('neck','hip','sN','sF','le','re','lh','rh','lk','rk','aL','aR'): cv2.circle(sk,(int(j[k][0]*8),int(j[k][1]*8)),46,1.,-1,cv2.LINE_AA,3)
    # energy running from the floor to the fingertips
    hot=np.zeros((H,W),F); u=pulse(t)
    if 0<u<1.12:
        for leg in((j['aL'],j['lk'],hL),(j['aR'],j['rk'],hR)):
            ch=list(leg)+[j['hip'],j['neck'],*((j['sF'],j['le'],j['lh']) if HAND=='L' else (j['sN'],j['re'],j['rh'])),j['b']]; P=np.array(ch,F); sg=np.hypot(*(P[1:]-P[:-1]).T); L=np.r_[0,np.cumsum(sg)]; tot=L[-1]; e=min(u,1)*tot; at=lambda s:tuple(np.array([np.interp(s,L,P[:,0]),np.interp(s,L,P[:,1])]))
            for i in range(26):
                s0=e-(i+1)*11
                if s0<0: break
                ln(hot,[at(s0),at(s0+11)],max(2,int(13*(1-i/26))),1-i/26)
            if u<=1.02: a=at(e); cv2.circle(hot,(int(a[0]*8),int(a[1]*8)),110,1.,-1,cv2.LINE_AA,3)
    return sk,hot
def bloom(img,th,s,k): 
    hi=np.maximum(0,img-th); hi=cv2.resize(hi,(W//4,H//4),interpolation=cv2.INTER_AREA); return img+sum(cv2.resize(cv2.GaussianBlur(hi,(0,0),q/4),(W,H))*w for q,w in zip(s,k))
VG=(1-.45*cl(np.hypot((xx-W/2)/(W*.75),(yy-H/2)/(H*.68))-.35)**1.6)[...,None]; GR=[np.random.default_rng(i).normal(0,.007,(H,W,1)).astype(F) for i in range(4)]
def over_png(img,s,gain=1.,add=False):
    p=dec(s).astype(F)/255; a=p[...,3:]; c=np.power(p[...,2::-1],2.2)*gain
    return img+c*a if add else img*(1-a)+c*a
def make_fx(im,v,cx,cy,rx=130,ry=38):
    """the moment it drops: rings off the rim, sparks, a white flash"""
    q=np.zeros((H,W),F)
    for i in range(2):
        w=v-i*.1
        if 0<w<.8: cv2.ellipse(q,(int(cx),int(cy)),(int(rx+w*1000),int(ry+w*330*(ry/38)**.6)),0,0,360,float(1-w/.8),max(1,int(16*(1-w/.8))),cv2.LINE_AA)
    s=np.zeros((H,W),F); g=np.random.default_rng(4)
    for i in range(70):
        a=g.uniform(0,2*np.pi); sp=g.uniform(200,900); x=cx+np.cos(a)*sp*(1-np.exp(-v*3))/1.6; y=cy+30+np.sin(a)*sp*.7*(1-np.exp(-v*3))/1.6+v*v*320; f=max(0,1-v/g.uniform(.5,1.25))
        if f>0: cv2.circle(s,(int(x*8),int(y*8)),int(8*g.uniform(1.2,3.6)),float(f),-1,cv2.LINE_AA,3)
    return im+G(q,3)[...,None]*np.array(TH['ring'],F)*.8+s[...,None]*np.array(TH['ring']*1.5,F)
def warp_fig(b,s,w):
    """stretch the lit dunker toward the lens (same map as mapU in finish.js, run backwards)"""
    fx,fy,fs=w['flat']; ex,ey=w['e']; k=(yy-w['at'][1])/(w['F']*w['s0']); d=(np.sqrt(np.maximum(1e-6,1+2*w['a']*k))-1)/w['a']; S=w['s0']*(1+w['a']*d)
    X=ex+(xx-w['at'][0]-w['kx']*w['s0']*np.maximum(0,d))/S; Y=ey+d; mx=(X*fs+fx-s[1].start).astype(F); my=(Y*fs+fy-s[0].start).astype(F); o={}
    for q,v in b.items(): o[q]=cv2.remap(v,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=0)
    return o
def under_scene(r,t):
    """one lit frame from a moving-camera ending: under the net (dunk), above the rim (floater), behind the glass (reverse)"""
    v=r['v']; hx,hy=r['hp']; view=r.get('view','under'); X=r['x']; cut=r.get('cut',5); ft={f['k']:build(f['p'],TH['kit'] if f['k']=='star' else '#3a4660') for f in r['figs']}; ft={k:q for k,q in ft.items() if q[0]['A'].size}; J={f['k']:f['j'] for f in r['figs']}
    st,ss=ft['star']
    if r.get('warp'): st,ss=warp_fig(st,ss,r['warp']),(slice(0,H),slice(0,W))
    if X:
        beat=np.exp(-((t-TX)%.625)*5); im=np.zeros((H,W,3),F)+np.array(TH['xdark'],F)+(np.exp(-(((xx-hx)/560)**2+((yy-hy)/680)**2)))[...,None]*np.array(TH['xglow']*1.15,F)
        if view!='over':
            q=np.zeros((H,W),F)
            for i in range(30): a=i*2*np.pi/30+.05; ln(q,[(hx+np.cos(a)*230,hy+np.sin(a)*230),(hx+np.cos(a)*2100,hy+np.sin(a)*2100)],1,.45)
            for i in range(8): rr=190*1.5**((i+(t*1.6)%1)); cv2.ellipse(q,(int(hx),int(hy)),(int(rr),int(rr)),0,0,360,.42,1,cv2.LINE_AA)
            im+=(q*cl((np.hypot(xx-hx,yy-hy)-200)/420))[...,None]*np.array(TH['grid'],F)
        else: im=over_png(im,r['fl'],1.2,True)
        shade=xball(1.25)
    elif view=='over':
        fl=1+2.*np.exp(-max(0,v)*4.5); im=over_png(np.zeros((H,W,3),F),r['fl'],1.); im*=(.1+1.05*np.exp(-(((xx-hx)/470)**2+((yy-hy-240)/760)**2)))[...,None]*np.array([1.,.93,.9],F)*fl; im+=(np.exp(-np.hypot((xx-hx)/360,(yy-hy)/420)**2))[...,None]*np.array(TH['haze'],F)*.7*fl; shade=nball
    elif view=='glass':
        k=1+2.4*np.exp(-max(0,v)*4.5); im=night(t,0,(60,60),2300,k,1.3); im+=(np.exp(-np.hypot((xx-hx)/430,(yy-hy)/560)**2))[...,None]*np.array(TH['haze']*1.6,F)*(.5+1.8*np.exp(-max(0,v)*4)); shade=nball
    else:
        z=1.35; im=np.zeros((H,W,3),F)+np.array(TH['dark'],F); cr=cv2.warpAffine(CROWD,np.array([[z,0,-560],[0,z,-120]],F),(W,H),flags=cv2.INTER_LINEAR); im+=cr*(.55*np.exp(-((yy-1500)/620)**2)+.05)[...,None]
        sm=np.roll(smoke,(int(-t*14),int(t*22)),(0,1))[::2,::2]; k=1+2.6*np.exp(-max(0,v)*4); q=beam(180,-260,.12,.13,[1,.84,.58],.3*k)+beam(900,-260,-.16,.15,TH['beam'],.34*k); im+=cv2.resize(q*(.55+.8*sm[...,None]),(W,H)); im+=(np.exp(-np.hypot((xx-hx)/430,(yy-hy)/560)**2))[...,None]*np.array(TH['haze']*2,F)*(.5+2.2*np.exp(-max(0,v)*4))
        rl=np.zeros((H,W),F)
        for i in range(9):
            a=-2.9+i*.34
            for j in(-1,0,1): x=hx+np.cos(a)*690+j*34*-np.sin(a); y=hy-60+np.sin(a)*640+j*34*np.cos(a); cv2.circle(rl,(int(x*8),int(y*8)),88,1.,-1,cv2.LINE_AA,3)
        im+=rl[...,None]*np.array([1.5,1.35,1.1],F)+G(rl,26)[...,None]*np.array([1.4,1.05,.7],F)*1.6; shade=nball
    gain={'hb':1.5,'hm':1.5,'hf':1.6,'gl':1.5} if X else dict.fromkeys(('hb','hm','hf','gl'),1.1+1.3*np.exp(-max(0,v)*5))
    if r.get('guide') and X:
        g=np.zeros((H,W),F)
        for x_,y_,a in r['guide']: cv2.circle(g,(int(x_*8),int(y_*8)),32,float(a),-1,cv2.LINE_AA,3)
    else: g=None
    ops=r.get('ops') or (['hb','star','ball','hm','hf'] if v<0 else ['hb','star','hm','hf','fx','ball'] if r.get('top') else ['hb','star','hm','ball','hf'])
    if v>=0 and 'fx' not in ops: ops=[*ops,'fx']
    for o in ops:
        if o=='star':
            if X:
                im[ss]*=1-.85*st['A'][...,None]; im[ss]+=xfig(st,*TH['XC'],.86+.22*beat,.026); sk,hot=bones(J['star'],t); im=im*(1-.6*sk[...,None])+sk[...,None]*np.array([1.4,1.35,1.5],F)*.9; hs=G(hot,5); im+=hot[...,None]*np.array([2.4,2.1,1.7],F)+hs[...,None]*np.array([1.6,.7,.2],F)
            else: ov(im[ss],light(st,TH['K1'],AMB,spec=.15),st['A'])
        elif o=='def':
            if 'def' not in ft: continue
            d,s=ft['def']
            if X: im[s]*=1-.6*d['A'][...,None]; im[s]+=xfig(d,*TH['XD'],.52,.02)
            else: dd=light(d,TH['KD'],TH['damb'],albedo=d['C']*0+A3(TH['dalb'])); q=np.dstack([dd*d['A'][...,None],d['A']]); q=cv2.GaussianBlur(q,(0,0),1.6); im[s]=im[s]*(1-q[...,3:])+q[...,:3]
        elif o=='ball':
            if r.get('ball'): sph(im,r['ball'],shade)
        elif o=='fx': im=make_fx(im,v,hx,hy,210 if view!='glass' else 150,150 if view=='under' else 190 if view=='over' else 40); dust(im,t)
        else: im=over_png(im,r[o],gain[o],bool(X))
    if g is not None: im+=g[...,None]*np.array([1.7,.65,.14],F)
    im=bloom(im,.35 if X else .72,(7,25,70),(.5,.36,.24) if X else (.36,.28,.22))
    return im+np.array([1.3,1.25,1.15],F)*np.exp(-max(0,v)*16)*(v>=0)+np.array([.5,.6,.9],F)*np.exp(-(t-cut)*16)*(v<0)
def body_scene(r,t):
    cam=r['cam'];gy=r['gy'];x=r['x'];fy=r.get('fy',gy); ft={f['k']:build(f['p'],TH['kit'] if f['k']=='star' else '#3a4660') for f in r['figs']}; ft={k:q for k,q in ft.items() if q[0]['A'].size}; J={f['k']:f['j'] for f in r['figs']}; N=X=None   # a player still off screen has nothing to light
    if x<1:
        v_=r.get('v'); k_=1 if v_ is None else 1+2.2*np.exp(-v_*4.5); im=night(t,r['world'],cam,gy,k_,1+(r.get('zoom',1)-1)*.6)
        if r.get('bk'): im=over_png(im,r['bk'],1.)
        st,ss=ft['star']; mid=(ss[1].start+ss[1].stop)/2; im*=(1-.6*np.exp(-(((xx-mid)/210)**2+((yy-fy-4)/26)**2)*1.5)*r.get('gr',1.))[...,None]
        def guard():
            if 'def' in ft: d,s=ft['def']; dd=light(d,TH['KD'],TH['damb'],albedo=d['C']*0+A3(TH['dalb'])); q=np.dstack([dd*d['A'][...,None],d['A']]); q=cv2.GaussianBlur(q,(0,0),2.4); im[s]=im[s]*(1-q[...,3:])+q[...,:3]
        if not r.get('dfront'): guard()
        lit=light(st,TH['K1'],AMB,spec=.15)
        # floor reflection
        y1=ss[0].stop; h=min(H-int(fy)-4,300)
        if h>10 and y1>int(fy)-h: 
            ref=np.zeros((h,ss[1].stop-ss[1].start,4),F); src=np.dstack([lit*st['A'][...,None],st['A']])
            for i in range(h):
                yy0=int(fy)-i-ss[0].start
                if 0<=yy0<src.shape[0]: ref[i]=src[yy0]
            ref=G(ref,8)*np.linspace(.4,0,h,dtype=F)[:,None,None]; v=im[int(fy)+4:int(fy)+4+h,ss[1]]; v[:]=v*(1-ref[...,3:]*.6)+ref[...,:3]
        if r.get('bf'): sph(im,r['ball'],nball)
        if r.get('fk'): im=over_png(im,r['fk'],1.)
        ov(im[ss],lit,st['A'])
        if r.get('dfront'): guard()
        if r.get('ball') and not r.get('bf'):
            b=r['ball']
            if b[4]:
                tr=np.zeros((H,W),F)
                for i in range(9): cv2.line(tr,(int(b[0]+i*34),int(b[1]-i*6)),(int(b[0]+i*34+34),int(b[1]-i*6-6)),float(.5*(1-i/9)),int(b[2]*1.7*(1-i/12)),cv2.LINE_AA)
                im+=G(tr,7)[...,None]*np.array([1,.5,.2],F)*.55
            sph(im,b,nball)
        if v_ is not None: im=make_fx(im,v_,*r['fx'],150,40)+np.array([1.2,1.15,1.05],F)*np.exp(-v_*16)
        dust(im,t); N=bloom(im,.75,(7,25,70),(.34,.26,.2))
    if x>0:
        beat=np.exp(-((t-TX)%.625)*5); im=xbg(t,cam,gy,.9+.35*beat); 
        if r.get('xk'): im=over_png(im,r['xk'],1.5,True)
        if r.get('bf') and r.get('xf'): sph(im,r['ball'],xball(1.2))
        if r.get('xf'): im=over_png(im,r['xf'],1.6,True)
        if 'def' in ft: d,s=ft['def']; im[s]+=xfig(d,*TH['XD'],.52,.02)
        st,ss=ft['star']; im[ss]*=1-.82*st['A'][...,None]; im[ss]+=xfig(st,*TH['XC'],.86+.22*beat,.026); sk,hot=bones(J['star'],t); im=im*(1-.6*sk[...,None])+sk[...,None]*np.array([1.4,1.35,1.5],F)*.9; hs=G(hot,5); im+=hot[...,None]*np.array([2.4,2.1,1.7],F)+hs[...,None]*np.array([1.6,.7,.2],F)
        if r.get('path'):
            px,py,vx,vy,g,v=r['path'][:6]; pa=np.zeros((H,W),F)
            for i in range(1,60):
                a=i*.026
                if a<r['path'][6]: cv2.circle(pa,(int((px+vx*a)*8),int((py+vy*a+g*a*a)*8)),int(8*(5 if a<v else 3.6)),1. if a<v else .45,-1,cv2.LINE_AA,3)
            im+=pa[...,None]*np.array([1.7,.65,.14],F)
        if r.get('guide'):
            g=np.zeros((H,W),F)
            for x_,y_,a in r['guide']: cv2.circle(g,(int(x_*8),int(y_*8)),int(8*4),float(a),-1,cv2.LINE_AA,3)
            im+=g[...,None]*np.array([1.7,.65,.14],F)
        if r.get('v') is not None: im=make_fx(im,r['v'],*r['fx'],150,40)+np.array([1.2,1.15,1.05],F)*np.exp(-r['v']*16)
        u=pulse(t); fl=1+2.2*np.exp(-((t-PE)/.09)**2)+(.9*np.exp(-(t-PE)*2.5) if t>PE else 0); 
        if r.get('ball') and not(r.get('bf') and r.get('xf')): sph(im,r['ball'],xball(fl))
        X=bloom(im,.35,(7,25,70),(.5,.36,.24))
    if N is None: return X
    if X is None: return N
    # scan line climbs the body and turns night into X-ray
    ln_=H*1.02-(H*1.1)*(x**1.25); m=cl((yy-ln_)/26)[...,None]; return N*(1-m)+X*m+(np.exp(-((yy-ln_)/7)**2)*2.6+np.exp(-((yy-ln_)/60)**2)*.35)[...,None]*np.array([.75,.85,1.5],F)
TX=2.5; WXF=.0036
def hoop_scene(r,t):
    hx,hy,z=r['hoop']
    if r['x']:
        u=r['u']; im=np.zeros((H,W,3),F)+np.array(TH['xdark'],F)+(np.exp(-(((xx-hx)/520)**2+((yy-hy)/600)**2)))[...,None]*np.array(TH['xglow']*1.2,F); q=np.zeros((H,W),F)
        for i in range(30): a=i*2*np.pi/30+.05; ln(q,[(hx+np.cos(a)*(150+u*120),hy-60+np.sin(a)*(150+u*120)),(hx+np.cos(a)*1900,hy-60+np.sin(a)*1900)],1,.45)
        for i in range(9): rr=120*1.55**((i+(t*2.6)%1)); cv2.ellipse(q,(int(hx),int(hy-60)),(int(rr),int(rr)),0,0,360,.42,1,cv2.LINE_AA)
        im+=(q*cl((np.hypot(xx-hx,yy-hy+60)-130)/420))[...,None]*np.array(TH['grid'],F); im=over_png(im,r['hb'],1.5,True); g=np.zeros((H,W),F)
        for x,y,a in r['guide']: cv2.circle(g,(int(x*8),int(y*8)),int(8*(3+7*a)),1.,-1,cv2.LINE_AA,3)
        im+=g[...,None]*np.array([1.6,.6,.12],F)*.8
        if r['front']: sph(im,r['ball'],xball(1.2)); im=over_png(im,r['hf'],1.7,True)
        else: im=over_png(im,r['hf'],1.7,True); sph(im,r['ball'],xball(1.2))
        return bloom(im,.35,(7,25,70),(.5,.36,.24))
    v=r['v']; k=1+3.2*np.exp(-v*4.5); im=night(t,0,(100,0),2300,k,1.25); im+=(np.exp(-np.hypot((xx-540)/420,(yy-830)/520)**2))[...,None]*np.array(TH['haze']*2,F)*(.5+2.4*np.exp(-v*4)); 
    q=np.zeros((H,W),F)
    for i in range(2):
        w=v-i*.1
        if 0<w<.8: cv2.ellipse(q,(540,930),(int(130+w*1000),int(38+w*330)),0,0,360,float(1-w/.8),max(1,int(16*(1-w/.8))),cv2.LINE_AA)
    im+=G(q,3)[...,None]*np.array(TH['ring'],F)*.8; im=over_png(im,r['hb'],1.15+1.2*np.exp(-v*5)); 
    if r['ball'][1]<2050: sph(im,r['ball'],nball)
    im=over_png(im,r['hf'],1.15+1.5*np.exp(-v*5)); s=np.zeros((H,W),F); g=np.random.default_rng(4)
    for i in range(70):
        a=g.uniform(0,2*np.pi); sp=g.uniform(200,900); x=540+np.cos(a)*sp*(1-np.exp(-v*3))/1.6; y=960+np.sin(a)*sp*.7*(1-np.exp(-v*3))/1.6+v*v*320; f=max(0,1-v/g.uniform(.5,1.25))
        if f>0: cv2.circle(s,(int(x*8),int(y*8)),int(8*g.uniform(1.2,3.6)),float(f),-1,cv2.LINE_AA,3)
    im+=s[...,None]*np.array(TH['ring']*1.5,F); dust(im,t); im=bloom(im,.7,(7,25,70),(.36,.3,.26)); return im+np.array([1.3,1.25,1.15],F)*np.exp(-v*16)

def arc_scene(r,t):
    v=r['v']; sn=v-2.5; im=over_png(xbg(t,(0,0),1770,.9),r['art'],1.7,True)
    if r['drop'] and sn>-.25:
        y0=r['drop']; u=float(np.clip((sn+.25)/.25,0,1)); y=y0-(1-u)*1500*(1-u*.2) if sn<0 else y0; rad=250*(1.12 if 0<sn<.05 else 1)+10*max(0,sn); sph(im,(540,y,rad,1+t*3.2),xball(1.15+1.6*np.exp(-max(0,sn)*5)*(sn>0)))
    if sn>0: im=im+A3(TH['ring'])*.8*np.exp(-sn*14)
    return bloom(im,.35,(7,25,70),(.5,.36,.24))
def final_scene(r,t):
    v=r['v']; x,y,rad=r['by']; im=xbg(t,(0,0),1700,.9); sph(im,(x,y,rad+8*v,t*1.7),xball(1.05+1.2*np.exp(-v*5))); return bloom(im,.35,(7,25,70),(.5,.36,.24))+A3(TH['ring'])*.6*np.exp(-v*14)
SCENES={'body':body_scene,'under':under_scene,'hoop':hoop_scene,'arc':arc_scene,'final':final_scene}
def frame(r,i,flip=False):
    """r = what the page returned for this frame -> finished RGB picture"""
    t=r['t']; p=dec(r['txt'])
    if r['mode']=='card': return p[:,:,2::-1].copy()
    im=tone(SCENES[r['mode']](r,t))*VG+GR[i%4]
    if flip and r['mode'] in('body','hoop','under'): im=im[:,::-1]
    p=p.astype(F)/255; a=p[...,3:]; return (cl(im*(1-a)+p[...,2::-1]*a)*255+.5).astype(np.uint8)
