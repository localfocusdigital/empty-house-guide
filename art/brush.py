import numpy as np, cv2
INK=(35,40,46)[::-1]; 
def bgr(h): h=h.lstrip('#'); return np.array([int(h[i:i+2],16) for i in(4,2,0)],np.float32)/255
def noise(h,w,scale,rng,oct=4):
    out=np.zeros((h,w),np.float32);amp=1;tot=0
    for o in range(oct):
        s=max(2,scale/2**o);g=rng.random((int(h/s)+3,int(w/s)+3)).astype(np.float32)
        b=cv2.resize(g,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC)[:h,:w];out+=amp*b;tot+=amp;amp*=.55
    return out/tot
def curve(p,n=24,closed=False):
    p=np.array(p,np.float32)
    P=np.vstack([p[-1:],p,p[:2]]) if closed else np.vstack([2*p[:1]-p[1:2],p,2*p[-1:]-p[-2:-1]])
    out=[];t=np.linspace(0,1,n,endpoint=False)[:,None]
    for i in range(len(P)-3):
        a,b,c,d=P[i:i+4];out.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t**2+(3*b-a-3*c+d)*t**3))
    if not closed: out.append(p[-1:])
    return np.vstack(out)
class Paint:
    def __init__(s,w,h,seed=1,paper='#f3f4f0'):
        s.w,s.h=w,h;s.rng=np.random.default_rng(seed)
        s.grain=noise(h,w,5,s.rng,2);f=noise(h,w,60,s.rng,3)
        s.im=np.ones((h,w,3),np.float32)*bgr(paper)*(1+(s.grain-.5)*.03+(f-.5)*.02)[...,None]
        for _ in range(w*h//9000):   # mulberry fibres in the paper
            x,y=s.rng.integers(0,w),s.rng.integers(0,h);a=s.rng.random()*6.3;L=s.rng.integers(12,45)
            q=curve([(x,y),(x+L*np.cos(a)*.5+s.rng.normal(0,5),y+L*np.sin(a)*.5+s.rng.normal(0,5)),(x+L*np.cos(a),y+L*np.sin(a))],8)
            m=np.zeros((h,w),np.uint8) if False else None
            x0,y0=np.maximum(q.min(0).astype(int)-3,0);x1,y1=np.minimum(q.max(0).astype(int)+4,[w,h])
            if x1-x0<2 or y1-y0<2:continue
            m=np.zeros((y1-y0,x1-x0),np.uint8);cv2.polylines(m,[((q-[x0,y0])*16).astype(np.int32)],False,255,1,cv2.LINE_AA,4)
            s.im[y0:y1,x0:x1]*=1-(m/255*.045)[...,None]
    def roi(s,q,pad):
        x0,y0=np.maximum(np.floor(q.min(0)).astype(int)-pad,0);x1,y1=np.minimum(np.ceil(q.max(0)).astype(int)+pad,[s.w,s.h]);return x0,y0,x1,y1
    def lay(s,box,d,color):
        x0,y0,x1,y1=box;s.im[y0:y1,x0:x1]*=1-np.clip(d,0,1)[...,None]*(1-bgr(color))
    def wash(s,pts,color,k=.6,wob=6,soft=1.2,edge=.5,fade=None,smooth=True,closed=True,vary=.6):
        """fade=(ytop,ybottom): pigment thins from full at ytop to nothing at ybottom"""
        q=curve(pts,16,True) if smooth else np.array(pts,np.float32)
        box=s.roi(q,int(wob*2+12));x0,y0,x1,y1=box;h,w=y1-y0,x1-x0
        if h<3 or w<3:return
        m=np.zeros((h,w),np.uint8);cv2.fillPoly(m,[((q-[x0,y0])*16).astype(np.int32)],255,cv2.LINE_AA,4)
        if wob:
            yy,xx=np.mgrid[0:h,0:w].astype(np.float32);sc=max(8,wob*5)
            m=cv2.remap(m,xx+(noise(h,w,sc,s.rng,3)-.5)*wob*2.6,yy+(noise(h,w,sc,s.rng,3)-.5)*wob*2.6,cv2.INTER_LINEAR)
        m=cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),soft)
        rim=np.clip(m-cv2.GaussianBlur(m,(0,0),max(2,soft*3)),0,1)*m
        pool=noise(h,w,max(20,min(h,w)*.6),s.rng,4)
        d=m*(1-vary/2+vary*(np.clip((pool-.5)*2.2+.5,0,1)-.5)+(s.grain[y0:y1,x0:x1]-.5)*.35)+rim*edge
        if fade:
            y=np.arange(y0,y1,dtype=np.float32)[:,None]+(pool-.5)*abs(fade[1]-fade[0])*.5
            d*=np.clip((fade[1]-y)/(fade[1]-fade[0]),0,1)**1.3
        s.lay(box,d*k,color)
    def lift(s,pts,k=1,wob=3,soft=1,smooth=True,paper='#f6f7f5'):
        q=curve(pts,16,True) if smooth else np.array(pts,np.float32)
        x0,y0,x1,y1=s.roi(q,int(wob*2+6));h,w=y1-y0,x1-x0
        if h<2 or w<2:return
        m=np.zeros((h,w),np.uint8);cv2.fillPoly(m,[((q-[x0,y0])*16).astype(np.int32)],255,cv2.LINE_AA,4)
        yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
        if wob:m=cv2.remap(m,xx+(noise(h,w,20,s.rng,2)-.5)*wob*2,yy+(noise(h,w,20,s.rng,2)-.5)*wob*2,cv2.INTER_LINEAR)
        m=cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),soft)[...,None]*k
        s.im[y0:y1,x0:x1]=s.im[y0:y1,x0:x1]*(1-m)+bgr(paper)*(1+(s.grain[y0:y1,x0:x1,None]-.5)*.03)*m
    def line(s,pts,wd=3,color='#23282e',k=.85,dry=.25,taper=(.4,.15),jit=.6,smooth=True):
        p=np.array(pts,np.float32)+s.rng.normal(0,jit,(len(pts),2))
        q=curve(p,20) if smooth and len(p)>2 else p
        seg=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))];L=seg[-1]
        n=max(4,int(L/max(.5,wd*.22)));t=np.linspace(0,L,n);x=np.interp(t,seg,q[:,0]);y=np.interp(t,seg,q[:,1]);u=t/max(L,1e-3)
        press=np.minimum(1,taper[0]+(1-taper[0])*np.minimum(1,u/.12))*np.minimum(1,taper[1]+(1-taper[1])*np.minimum(1,(1-u)/.3))
        wv=np.interp(u,np.linspace(0,1,8),s.rng.uniform(.75,1.2,8));r=wd/2*press*wv
        box=s.roi(np.c_[x,y],int(wd+4));x0,y0,x1,y1=box
        if x1-x0<2 or y1-y0<2:return
        m=np.zeros((y1-y0,x1-x0),np.uint8)
        for a,b,c in zip(x-x0,y-y0,r):cv2.circle(m,(int(a*16),int(b*16)),max(4,int(c*16)),255,-1,cv2.LINE_AA,4)
        m=m.astype(np.float32)/255;g=s.grain[y0:y1,x0:x1]
        d=m*np.clip(1-dry*np.clip((g-.56)*7,0,1),0,1)
        s.lay(box,d*k,color)
    def dot(s,x,y,r,color,k=.8):
        a=np.linspace(0,6.28,8,endpoint=False);s.wash(np.c_[x+r*np.cos(a)*s.rng.uniform(.85,1.12,8),y+r*np.sin(a)*s.rng.uniform(.85,1.12,8)],color,k,wob=max(.5,r*.08),soft=.8,edge=.7,vary=.5)
    def save(s,f,q=86):
        cv2.imwrite(f,(np.clip(s.im,0,1)*255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,q] if f.endswith('webp') else [])
IND,PINE,PERS,OCH,WOOD,INKC,SHADE='#5b7690','#4d6a58','#d2581c','#b98f4d','#7c5a41','#23282e','#a9bccb'
def ridge(p,x0,x1,base,amp,seed,n=14):
    endx=p.w
    r=np.random.default_rng(seed);xs=np.linspace(x0,x1,n);ys=base-amp*np.abs(np.sin(np.linspace(.3,3.1*n/9,n)+r.random()*3))*r.uniform(.45,1.1,n);
    u=np.linspace(0,1,n);e=np.clip(np.minimum(u/.22 if x0>0 else 1+u,(1-u)/.22 if x1<endx else 1+u),0,1)**.8;ys=base+190-(base+190-ys)*e;return list(zip(xs,ys))
def mountain(p,pts,floor,color,k,ink=0):
    p.wash([*pts,(pts[-1][0],floor),(pts[0][0],floor)],color,k,wob=7,soft=1.5,edge=.55,fade=(min(y for _,y in pts)+10,floor),smooth=False)
    if ink:
        c=curve(pts,10)
        for i in range(0,len(c)-12,9):
            
            pass
def pine(p,x,y,h,lean=.15):
    t=[(x,y),(x+h*lean*.6,y-h*.3),(x+h*lean*.2,y-h*.6),(x+h*lean*1.3,y-h)]
    p.line(t,h*.055,WOOD,.6,.5,(1,.5));p.line([(a-h*.012,b) for a,b in t],h*.018,k=.8,dry=.6)
    c=curve(t,10)
    for f,s,L in[(.45,1,.34),(.55,-1,.36),(.68,1,.36),(.78,-1,.28),(.88,1,.24),(.99,0,.2)]:
        a,b=c[int(f*(len(c)-1))];ex,ey=a+s*h*L,b-h*.03
        p.line([(a,b),((a+ex)/2,b+h*.012),(ex,ey)],h*.018,k=.75)
        for i in range(3 if s else 2):
            cx,cy=a+s*h*L*(.45+.32*i) if s else a+(i-.5)*h*.13,b-h*.045-p.rng.random()*h*.02
            w=h*.115;p.wash([(cx-w,cy+w*.25),(cx-w*.5,cy-w*.35),(cx+w*.4,cy-w*.4),(cx+w,cy+w*.2),(cx,cy+w*.38)],PINE,.62,wob=3)
            for q in np.linspace(-1,1,13):p.line([(cx+q*w*.35,cy+w*.25),(cx+q*w*.95,cy-w*.42+abs(q)*w*.38)],max(1,h*.0045),'#2c3d36',.7,jit=.8)
            p.lift([(cx-w*.8,cy-w*.12),(cx-w*.35,cy-w*.5),(cx+w*.4,cy-w*.52),(cx+w*.85,cy-w*.1),(cx+w*.2,cy-w*.24),(cx-w*.3,cy-w*.22)],.93)
def hanok(p,x,y,w):
    """x,y: bottom left of the stone base; w: wall width"""
    h=w*.30;e=w*.17;top=y-h;rh=w*.25
    X=lambda f:x+f*w
    sag=lambda t:4*(t-.5)**2
    eL,eR=x-e,x+w+e;rL,rR=x+w*.06,x+w*.94
    eave=lambda t:(eL+(eR-eL)*t, top+w*.018-w*.052*sag(t)**1.5)
    rid=lambda t:(rL+(rR-rL)*t, top-rh-w*.026*sag(t))
    # clear what is behind
    p.lift([(X(-.03),y+w*.02),(X(-.03),top),(X(1.03),top),(X(1.03),y+w*.02)],1,1,smooth=False)
    # platform
    p.wash([(X(-.06),y),(X(1.06),y),(X(1.07),y+w*.055),(X(-.07),y+w*.055)],'#8b9496',.5,2,smooth=False)
    for i in range(11):
        a=X(-.06+i*.112);p.line([(a,y+2),(a+p.rng.normal(0,3),y+w*.053)],1.6,k=.5)
    p.line([(X(-.065),y),(X(1.065),y)],3,k=.8)
    # under eave shade, bays
    p.wash([(X(0),top-4),(X(1),top-4),(X(1),top+h*.26),(X(0),top+h*.2)],'#5d6670',.55,3,fade=(top,top+h*.34),smooth=False)
    n=5
    for i in range(n):
        a,b=X(i/n+.02),X((i+1)/n-.02);t,bt=top+h*.24,y-h*.13
        if i in(0,4):
            p.wash([(a,bt-h*.18),(b,bt-h*.18),(b,bt),(a,bt)],WOOD,.4,2,smooth=False);p.line([(a,bt-h*.18),(b,bt-h*.18)],2,k=.7)
            wx=(a+b)/2;ww=w*.045;p.wash([(wx-ww,t+h*.08),(wx+ww,t+h*.08),(wx+ww,bt-h*.27),(wx-ww,bt-h*.27)],OCH,.28,1,smooth=False);P=(wx-ww,wx+ww,t+h*.08,bt-h*.27,4,3)
        else:
            p.wash([(a,t),(b,t),(b,bt),(a,bt)],OCH,.26,1,smooth=False);P=(a,b,t,bt,8,5)
        l,r,u,d,cx,cy=P
        for j in range(cx+1):
            q=l+(r-l)*j/cx;p.line([(q,u),(q,d)],3 if j in(0,cx,cx//2) else 1.2,WOOD if j not in(0,cx) else INKC,.8,.1,jit=.4)
        for j in range(cy+1):
            q=u+(d-u)*j/cy;p.line([(l,q),(r,q)],2.4 if j in(0,cy) else 1.2,WOOD if j not in(0,cy) else INKC,.8,.1,jit=.4)
    for i in range(n+1):
        a=X(i/n);p.wash([(a-w*.011,top),(a+w*.011,top),(a+w*.011,y-3),(a-w*.011,y-3)],WOOD,.85,1,smooth=False);p.line([(a-w*.011,top),(a-w*.011,y-3)],2,k=.85);p.line([(a+w*.011,top+5),(a+w*.011,y-3)],1.3,k=.7)
        p.dot(a,y-1,w*.014,'#7d8486',.7)
    p.wash([(X(-.02),y-h*.13),(X(1.02),y-h*.13),(X(1.02),y-h*.075),(X(-.02),y-h*.075)],WOOD,.7,1.5,smooth=False)
    p.line([(X(-.02),y-h*.13),(X(1.02),y-h*.13)],2.6);p.line([(X(-.02),y-h*.075),(X(1.02),y-h*.075)],2)
    # roof: snow left as paper, tiles showing through
    T=np.linspace(0,1,24)
    outline=[rid(t) for t in T]+[eave(t) for t in T[::-1]]
    p.lift(outline,1,1.5,smooth=False)
    p.wash(outline,SHADE,.34,2,fade=(top+w*.03,top-rh*1.5),smooth=False)
    m=34
    for i in range(m+1):
        t=i/m;a=np.array(rid(t));b=np.array(eave(t));c=a*.5+b*.5+[0,w*.022]
        f0=p.rng.uniform(.3,.72);q=curve([a,c,b],14)
        p.line(q[int(f0*(len(q)-1)):][::3],w*.0045,'#3a444e',.8,.5)
        if p.rng.random()<.3:p.line(q[2:int(f0*20)][::3],1.2,'#6b7a88',.4,.8)
        p.dot(b[0],b[1]+w*.004,w*.0066,'#2b3138',.85)
    p.line([eave(t) for t in T],w*.007,k=.9,jit=.3);p.line([(a,b+w*.017) for a,b in map(eave,T)],w*.004,WOOD,.8,jit=.3)
    p.line([(a,b-w*.004) for a,b in map(rid,T)],w*.02,'#2b3138',.88,.25,(1,1),jit=.4)
    p.lift([(a,b-w*.034) for a,b in map(rid,T)]+[(a,b-w*.009) for a,b in map(rid,T[::-1])],1,1.2,smooth=False)
    p.line([(a,b-w*.034) for a,b in map(rid,T)],1.6,k=.6,dry=.6)
    for s,t in((-1,0),(1,1)):
        a,b=rid(t),eave(t);p.line([a,((a[0]+b[0])/2,(a[1]+b[1])/2+w*.024),b],w*.012,'#2b3138',.88,.2,(1,1))
def branch(p,x,y,a,L,w,d,tips):
    if d==0 or L<8:tips.append((x,y));return
    ex,ey=x+L*np.cos(a),y+L*np.sin(a);mid=((x+ex)/2+p.rng.normal(0,L*.09),(y+ey)/2+p.rng.normal(0,L*.09))
    p.line([(x,y),mid,(ex,ey)],w,k=.85,dry=.35,taper=(1,.65))
    for s in((-1,1) if p.rng.random()<.85 else (p.rng.choice([-1,1]),)):
        branch(p,ex,ey,a+s*p.rng.uniform(.25,.75)+(.0 if a<-1.57 else 0),L*p.rng.uniform(.66,.86),w*.66,d-1,tips)
def persimmon(p,x,y,r):
    p.dot(x,y,r,'#e0702a',.95);p.dot(x+r*.25,y+r*.25,r*.6,PERS,.5)
    for a in(-2.4,-1.57,-.7):p.line([(x,y-r*.8),(x+r*.55*np.cos(a),y-r*.8+r*.25*np.sin(a))],max(1.5,r*.18),k=.85)
def magpie(p,x,y,s,f=1):
    g=lambda pts:[(x+f*a*s,y+b*s) for a,b in pts]
    p.lift(g([(-.32,.0),(.05,-.3),(.42,-.32),(.4,.12),(0,.3)]),1,1)
    p.line(g([(-.25,.12),(-.8,.42),(-1.35,.78)]),s*.17,'#1f3440',.95,.35,(1,.5))
    p.wash(g([(-.34,.1),(-.1,-.22),(.2,-.34),(.3,-.1),(.12,.12),(-.15,.24)]),'#1d2c38',1,1,.7,vary=.2)
    p.wash(g([(.14,-.34),(.3,-.56),(.52,-.55),(.6,-.4),(.5,-.18),(.42,.02),(.22,-.08)]),'#1b1f24',1,.6,.7,.8,vary=.15);p.wash(g([(.2,-.36),(.32,-.52),(.5,-.5),(.56,-.4),(.44,-.1),(.28,-.1)]),'#1b1f24',.9,.6,vary=.1)
    p.line(g([(.58,-.43),(.72,-.39),(.82,-.34)]),s*.075,k=.95,taper=(1,.2))
    p.line(g([(.44,.02),(.4,.24),(.12,.36),(-.12,.28)]),s*.03,k=.7)
    p.wash(g([(-.12,-.06),(.12,-.14),(.16,-.02),(-.06,.1)]),'#ffffff',0,0)
    p.lift(g([(-.14,-.04),(.1,-.13),(.14,-.03),(-.06,.07)]),.95,.6)
    p.lift(g([(.46,-.47),(.49,-.49),(.51,-.465),(.48,-.445)]),1,0,.6)
    for q in(.1,.2):p.line(g([(q,.3),(q+.02,.46)]),s*.035,k=.9)
