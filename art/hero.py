from brush import *
p=Paint(2400,1000,7)
W=2400
p.wash([(900,-40),(2450,-40),(2450,420),(1500,330)],'#b9c8d2',.5,40,30,0,fade=(-40,440))
p.dot(1210,170,62,'#d9b27a',.22)
mountain(p,ridge(p,500,2450,430,270,5,13),640,'#8fa6b5',.5)
mountain(p,ridge(p,880,2450,520,260,11,12),730,IND,.6,2.2)
mountain(p,ridge(p,-60,1300,690,120,3,11),830,'#8fa6b5',.42)
mountain(p,ridge(p,1350,2460,640,170,21,9),800,PINE,.5,2)
for i in range(70):
    x=p.rng.uniform(1380,2380);y=690+p.rng.normal(0,14)
    p.line([(x,y+16),(x+p.rng.normal(0,2),y-p.rng.uniform(14,40))],p.rng.uniform(4,11),'#3f5a50',.35,.6,(.8,.1))
p.lift([(1200,770),(1700,715),(2450,720),(2450,1010),(1100,1010)],.8,20,22)
pine(p,2250,860,430,-.12)
hanok(p,1420,850,620)
# snow ground, wall
p.wash([(1050,930),(1500,908),(2420,915),(2420,960),(1700,950)],SHADE,.45,14,9,.1)
p.wash([(-40,900),(500,872),(1050,925),(700,960),(-40,985)],SHADE,.4,14,10,.1)
def wall(a,b,y,h):
    p.lift([(a,y-h),(b,y-h),(b,y),(a,y)],1,2,smooth=False);p.wash([(a,y-h),(b,y-h),(b,y),(a,y)],'#a89d8b',.42,3,smooth=False)
    for r in range(3):
        x=a+(r%2)*14
        while x<b-14:
            q=p.rng.uniform(22,40);cy=y-h*(r+.5)/3
            p.wash([(x,cy-h*.12),(x+q*.5,cy-h*.15),(x+q-4,cy-h*.1),(x+q-4,cy+h*.12),(x+q*.4,cy+h*.14)],'#6f7678',.55,1.5);x+=q
    x=a-10
    p.line([(a-14,y-h),(b+14,y-h)],7,k=.85,taper=(1,1))
    while x<b+12:p.dot(x,y-h+7,3.6,'#2b3138',.8);x+=13
    p.lift([(a-16,y-h-3),((a+b)/2,y-h-19),(b+16,y-h-3)],1,2,smooth=True);p.line([(a-16,y-h-4),(a+(b-a)*.3,y-h-15),(b-(b-a)*.3,y-h-15),(b+16,y-h-4)],1.6,k=.5,dry=.7)
wall(2110,2430,935,66)
wall(940,1350,938,62)
# persimmon tree
tips=[];x,y=1130,968
p.line([(x,y),(x+8,y-110),(x-14,y-230)],25,k=.88,dry=.45,taper=(1,.8))
for a,L in((-2.25,120),(-1.62,135),(-1.02,125)):branch(p,x-14,y-226,a,L,14,5,tips)
branch(p,x+4,y-150,-.55,95,10,4,tips)
q=min(tips,key=lambda t:t[1]+abs(t[0]-930)*.6);p.line([(q[0]-60,q[1]+6),(q[0]+30,q[1]-3),(q[0]+70,q[1]+10)],5);magpie(p,q[0]-6,q[1]-26,54,-1)
tips=[t for t in tips if np.hypot(t[0]-q[0],t[1]-q[1])>90]
for i in p.rng.choice(len(tips),9,replace=False):persimmon(p,tips[i][0],tips[i][1]+11,10)
p.lift([(1050,972),(1100,948),(1132,938),(1165,950),(1215,970),(1130,996)],1,3,3);p.wash([(1140,962),(1180,958),(1225,974),(1150,980)],SHADE,.4,5,4,.1)
# stepping stones, dry grass
for i,(a,b,r) in enumerate([(1730,935,20),(1700,960,25),(1650,990,31)]):p.wash([(a-r*1.5,b),(a,b-r*.4),(a+r*1.5,b),(a,b+r*.4)],'#7d8486',.6,2)
for _ in range(40):
    a=p.rng.choice([900,2070,560])+p.rng.normal(0,26);b=960+p.rng.normal(0,12);p.line([(a,b),(a+p.rng.normal(0,5),b-20),(a+p.rng.normal(3,14),b-p.rng.uniform(26,52))],2,OCH,.8,.3)
for _ in range(330):
    a,b=p.rng.uniform(700,2400),p.rng.uniform(0,960);r=p.rng.uniform(1.2,3.6);p.lift([(a-r,b),(a,b-r),(a+r,b),(a,b+r)],.9,0,.8)
p.save('hero.webp',84);p.save('hero.png')
# more empty sky on the left for the headline
p.im=np.hstack([p.im[:,480:50:-1],p.im[:,50:]]);p.save('hero.webp',84)
