from brush import *
S=(900,600)
def new(seed):
    p=Paint(*S,seed,paper='#f1f4f2');return p
def snowground(p,y,k=.4):
    p.wash([(-40,y),(300,y-14),(940,y+4),(940,y+46),(400,y+40),(-40,y+50)],SHADE,k,12,9,.1)
def flakes(p,n=70):
    for _ in range(n):
        a,b=p.rng.uniform(0,900),p.rng.uniform(0,600);r=p.rng.uniform(1.3,3.4);p.lift([(a-r,b),(a,b-r),(a+r,b),(a,b+r)],.9,0,.7)
def sky(p,c='#b9c8d2',k=.45):p.wash([(-60,-60),(960,-60),(960,250),(450,330),(-60,230)],c,k,40,24,0,fade=(-20,330))
# 1 heat or drain: chimney smoke over a roofline
p=new(1);sky(p);mountain(p,ridge(p,-40,940,330,170,5,10),480,'#8fa6b5',.45)
p.wash([(690,250),(640,190),(690,130),(610,70),(560,95),(610,150),(575,205),(640,262)],'#8b98a3',.4,16,9,.12);p.wash([(620,80),(480,30),(360,55),(470,82),(590,110)],'#8b98a3',.26,16,12,.05)
hanok(p,150,500,400)
p.lift([(640,262),(712,262),(716,520),(634,520)],1,1,smooth=False);p.wash([(640,262),(712,262),(716,520),(634,520)],'#b08a6c',.55,2,smooth=False)
for i in range(13):
    y=275+i*19;p.line([(638,y),(714,y+1)],1.6,k=.5)
    for x in((655,690) if i%2 else (672,)):p.line([(x,y),(x,y+18)],1.4,k=.4)
p.line([(638,262),(633,520)],3);p.line([(713,262),(717,520)],3);p.wash([(626,240),(727,240),(720,264),(633,264)],'#4a535c',.85,1.5,smooth=False);p.lift([(622,241),(675,220),(731,241)],1,1.5);p.line([(622,241),(650,226),(700,226),(731,241)],2,k=.6)
snowground(p,535);flakes(p);p.save('spot-heat-or-drain.webp')
# 2 drain-down: onggi jars in snow
def jar(p,x,y,w,h):
    o=[(x-w*.3,y),(x-w*.46,y-h*.35),(x-w*.5,y-h*.62),(x-w*.36,y-h*.9),(x+w*.36,y-h*.9),(x+w*.5,y-h*.62),(x+w*.46,y-h*.35),(x+w*.3,y)]
    p.lift(o,1,1);p.wash(o,'#6b4530',.88,2,vary=.8);p.wash([(x+w*.12,y-4),(x+w*.3,y-h*.45),(x+w*.3,y-h*.85),(x+w*.46,y-h*.62),(x+w*.42,y-h*.3),(x+w*.28,y-3)],'#2d211c',.5,3,4)
    p.lift([(x-w*.33,y-h*.36),(x-w*.37,y-h*.6),(x-w*.3,y-h*.76),(x-w*.31,y-h*.55)],.45,2,3)
    for f in(.52,.57):p.line([(x-w*.485,y-h*f),(x,y-h*f+h*.045),(x+w*.485,y-h*f)],2,k=.6)
    p.line(o[:4],3.5);p.line(o[4:],4.5);p.line([(x-w*.3,y),(x,y+h*.02),(x+w*.3,y)],3)
    p.wash([(x-w*.43,y-h*.89),(x+w*.43,y-h*.89),(x+w*.38,y-h*.99),(x-w*.38,y-h*.99)],'#4a3226',.95,1,smooth=False);p.line([(x-w*.44,y-h*.88),(x,y-h*.86),(x+w*.44,y-h*.88)],3)
    p.lift([(x-w*.42,y-h*.97),(x-w*.25,y-h*1.11),(x+w*.02,y-h*1.15),(x+w*.27,y-h*1.1),(x+w*.42,y-h*.97),(x,y-h*.95)],1,1.5);p.line([(x-w*.42,y-h*.975),(x-w*.22,y-h*1.115),(x+w*.05,y-h*1.15),(x+w*.3,y-h*1.09),(x+w*.42,y-h*.975)],2,k=.6)
p=new(2);sky(p);mountain(p,ridge(p,-40,940,330,140,17,10),470,'#8fa6b5',.4)
for a in((560,455,150,170),(300,450,170,200),(730,470,140,150)):jar(p,*a)
snowground(p,470);jar(p,430,530,230,280);jar(p,640,545,150,165);jar(p,235,545,130,140)
p.wash([(120,556),(420,546),(800,556),(780,582),(300,584)],SHADE,.45,8,6,.1);flakes(p);p.save('spot-drain-down.webp')
# 3 thermostat: sun and winter mountains with pine
p=new(9);sky(p,'#d9c3a6',.35);p.dot(300,112,62,'#d2581c',.72);mountain(p,ridge(p,-40,940,360,200,8,10),520,'#8fa6b5',.5);mountain(p,ridge(p,-40,940,470,190,31,9),600,IND,.62,2.4)
p.wash([(420,600),(560,520),(760,500),(960,480),(960,620),(420,620)],'#5d6670',.5,10,3);p.lift([(440,585),(570,512),(760,490),(960,468),(960,500),(760,520),(580,545)],.95,5,2);pine(p,690,515,400,-.12);flakes(p,40);p.save('spot-thermostat-settings.webp')
# 4 insurance: closed gate with ring handles
p=new(4);sky(p,k=.35)
def tiles(a,b,y,h):
    T=np.linspace(0,1,20);e=lambda t:(a-26+(b-a+52)*t,y-20*4*(t-.5)**2*.6);q=lambda t:(a+34+(b-a-68)*t,y-h-10*4*(t-.5)**2)
    o=[q(t) for t in T]+[e(t) for t in T[::-1]];p.lift(o,1,1,smooth=False);p.wash(o,SHADE,.3,2,fade=(y+10,y-h*1.4),smooth=False)
    for i in range(int((b-a)/19)+1):
        t=i/int((b-a)/19);c,d=np.array(q(t)),np.array(e(t));p.line([c+(d-c)*p.rng.uniform(.3,.6),d],3.4,'#3a444e',.85);p.dot(d[0],d[1]+3,5,'#2b3138',.9)
    p.line([e(t) for t in T],5);p.line([(u,v-3) for u,v in map(q,T)],12,'#2b3138',.9,.1,(1,1));p.lift([(u,v-22) for u,v in map(q,T)]+[(u,v-7) for u,v in map(q,T[::-1])],1,1,smooth=False);p.line([(u,v-22) for u,v in map(q,T)],1.6,k=.6)
def stones(a,b,y0,y1):
    p.lift([(a,y0),(b,y0),(b,y1),(a,y1)],1,1,smooth=False);p.wash([(a,y0),(b,y0),(b,y1),(a,y1)],'#a89d8b',.45,3,smooth=False)
    H=26;r=0;y=y0+16
    while y<y1:
        x=a+(r%2)*18
        while x<b-16:
            w=min(p.rng.uniform(34,60),b-x-4);p.wash([(x,y-9),(x+w*.5,y-12),(x+w-6,y-8),(x+w-7,y+9),(x+w*.4,y+11),(x+2,y+8)],'#6f7678',.6,2);x+=w
        y+=H;r+=1
stones(-10,262,330,520);stones(638,910,330,520);tiles(-30,262,330,42);tiles(638,930,330,42)
p.lift([(280,190),(620,190),(620,530),(280,530)],1,1,smooth=False)
for a,b in((300,449),(451,600)):
    p.wash([(a,205),(b,205),(b,520),(a,520)],WOOD,.8,1.5,smooth=False)
    for x in np.linspace(a,b,6):p.line([(x,206),(x+1,519)],2,k=.65)
    for y in(260,470):
        p.wash([(a,y-9),(b,y-9),(b,y+9),(a,y+9)],'#4b3a2e',.6,1,smooth=False)
        for x in np.linspace(a+16,b-16,5):p.dot(x,y,4.5,'#23282e',.95)
for x in(420,480):
    p.dot(x,360,12,'#2b3138',.95);t=np.linspace(0,6.28,16);p.line(np.c_[x+17*np.cos(t),380+19*np.sin(t)],5,'#2b3138',.95,.05,(1,1))
for x in(284,616):p.wash([(x-13,190),(x+13,190),(x+13,528),(x-13,528)],'#5f4535',.9,1.5,smooth=False);p.line([(x-13,190),(x-13,528)],3);p.line([(x+13,190),(x+13,528)],3)
p.wash([(262,516),(638,516),(638,532),(262,532)],'#4b3a2e',.8,1,smooth=False);p.wash([(270,188),(630,188),(630,206),(270,206)],'#4b3a2e',.85,1,smooth=False)
tiles(238,662,188,86);snowground(p,555);flakes(p);p.save('spot-vacant-home-insurance.webp')
# 5 alarms: punggyeong wind bell under an eave
p=new(5);sky(p,k=.4);mountain(p,ridge(p,-40,940,470,190,12,10),620,'#8fa6b5',.42)
for i,(ex,ey) in enumerate([(700-i*62,118+i*2.2-i*i*.9) for i in range(13)]):
    p.wash([(ex-20,ey-150),(ex+16,ey-150),(ex+22,ey),(ex-18,ey)],'#56616b',.7,2,smooth=False);p.line([(ex-19,ey-150),(ex-17,ey)],4);p.dot(ex+2,ey+2,24,'#3a444e',.9);p.dot(ex+2,ey+2,13,'#8a969f',.0);p.lift([(ex-26,ey-60),(ex,ey-46-p.rng.random()*24),(ex+28,ey-60),(ex+28,ey-160),(ex-26,ey-160)],1,3)
p.wash([(-40,60),(690,140),(735,120),(735,150),(690,168),(-40,96)],WOOD,.75,2,smooth=False);p.line([(-40,97),(690,169),(738,148)],5)
p.line([(610,160),(612,228)],3);b=[(586,228),(576,268),(552,322),(668,322),(646,268),(638,228)]
p.lift(b,1,1);p.wash(b,'#5a7f74',.9,2);p.wash([(618,232),(634,232),(642,268),(662,318),(626,320)],'#24423d',.55,3,4);p.line(b[:3],4);p.line(b[3:],4.5);p.line([(550,322),(610,330),(670,322)],5);p.line([(577,262),(612,267),(645,262)],2.5);p.dot(612,224,11,'#3b544d',.9)
p.line([(611,328),(613,392)],2.5)
f=[(548,428),(580,402),(628,398),(662,416),(692,398),(686,430),(698,456),(660,440),(622,456),(578,450)]
p.lift(f,1,1);p.wash(f,'#5a7f74',.85,1.5);p.line(f[:4]+[f[4]],3.5);p.line([f[4],f[5],f[6]],3);p.line([f[6],f[7],f[8],f[9],f[0]],3.5);p.dot(570,424,4,'#23282e',1)
for x in(595,612,629,645):p.line([(x,408),(x+7,425),(x,444)],2,k=.65)
flakes(p,90);p.save('spot-leak-freeze-alarms.webp')
# 6 house checks: magpie on a persimmon branch
p=new(6);sky(p,k=.35);p.line([(-20,470),(170,400),(380,392),(600,330),(780,340),(930,290)],24,dry=.4,taper=(1,.5))
p.lift([(40,440),(175,386),(330,378),(300,390),(170,402)],1,2)
tips=[]
for x,y,a,L in((250,395,-1.0,105),(620,330,-.9,100),(730,338,.5,95),(470,366,.9,90)):branch(p,x,y,a,L,9,3,tips)
for i in p.rng.choice(len(tips),8,replace=False):persimmon(p,tips[i][0],tips[i][1]+24,25)
magpie(p,440,318,125,1);flakes(p);p.save('spot-house-checks.webp')
# 7 reopening: plum blossom
p=new(7);sky(p,'#e3c9c4',.4);p.line([(-20,560),(120,470),(230,430),(330,300),(480,270)],34,dry=.45,taper=(1,.5));p.line([(230,430),(400,440),(560,390),(740,400)],16,dry=.4,taper=(1,.4))
tw=[]
for x,y,a,L in((330,300,-1.7,95),(480,270,-.35,120),(480,270,-1.1,90),(560,390,-.8,95),(650,392,.35,80),(120,470,-1.4,110)):branch(p,x,y,a,L,8,3,tw)
def plum(x,y,r):
    o=p.rng.random()*6
    for i in range(5):
        a=o+i*1.257;p.dot(x+r*.62*np.cos(a),y+r*.62*np.sin(a),r*.52,'#d9707a',.62)
    p.dot(x,y,r*.22,'#a8323f',.8)
    for a in np.linspace(0,6.28,9)[:-1]:
        q=(x+r*.6*np.cos(a),y+r*.6*np.sin(a));p.line([(x,y),q],1.3,'#7a2430',.7);p.dot(*q,2.2,OCH,.9)
for i,(x,y) in enumerate(tw):
    if i%2==0:plum(x,y,p.rng.uniform(19,30))
    else:p.dot(x,y,8,'#c74f5c',.85)
for x,y in((345,290),(585,382),(215,425),(690,398)):plum(x,y,28)
p.save('spot-reopening.webp')
