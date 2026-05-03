import math, os, random
from PIL import Image, ImageDraw, ImageFilter

W, H = 1920, 1080
CX, CY = W//2, H//2
FRAMES = 60
OUT = "/tmp/jarvis_final"
os.makedirs(OUT, exist_ok=True)

random.seed(77)

# Particules orbitales
orb = [{'a':random.random()*math.pi*2,'dist':2.2+random.random()*2.0,
         'phi':(random.random()-0.5)*math.pi,
         'spd':(random.random()*0.012+0.004)*(1 if random.random()<0.5 else -1),
         'yo':(random.random()-0.5)*80} for _ in range(200)]

# Poussière volante
fly = [{'x':(random.random()-0.5)*W,'y':(random.random()-0.5)*H,'z':(random.random()-0.5)*800,
         'vx':(random.random()-0.5)*1.5,'vy':(random.random()-0.5)*0.9} for _ in range(300)]

# Traînées rapides
streak = [{'a':random.random()*math.pi*2,'r':300+random.random()*400,
            'y':(random.random()-0.5)*H*0.7,
            'spd':(random.random()*0.02+0.01)*(1 if random.random()<0.5 else -1)} for _ in range(150)]

# Étincelles lointaines
spark = [{'x':(random.random()-0.5)*W*2,'y':(random.random()-0.5)*H*2,
           'vx':(random.random()-0.5)*0.5,'vy':(random.random()-0.5)*0.3,
           'life':random.random()*math.pi*2} for _ in range(400)]

# Éclairs holographiques pré-générés par frame
random.seed(42)
bolts_per_frame = []
for _ in range(FRAMES):
    bolts = []
    if random.random() < 0.4:
        for _ in range(random.randint(1,3)):
            pts = []
            sx=(random.random()-0.5)*W; sy=(random.random()-0.5)*H
            ex=(random.random()-0.5)*W; ey=(random.random()-0.5)*H
            segs=20
            for j in range(segs+1):
                tt=j/segs
                jit=(1-abs(tt-0.5)*2)*80
                pts.append((int(CX+sx+(ex-sx)*tt+(random.random()-0.5)*jit),
                             int(CY+sy+(ey-sy)*tt+(random.random()-0.5)*jit)))
            col_choice=random.random()
            if col_choice<0.3: col=(0,255,238,int(120+random.random()*100))
            elif col_choice<0.6: col=(0,136,255,int(100+random.random()*80))
            else: col=(0,221,255,int(110+random.random()*90))
            bolts.append((pts,col))
    bolts_per_frame.append(bolts)

def project(x3,y3,z3,fov=800):
    scale=fov/(fov+z3+400)
    return int(CX+x3*scale), int(CY+y3*scale*0.38), scale

def draw_frame(idx):
    t=idx/FRAMES
    img=Image.new("RGBA",(W,H),(0,0,5,255))
    d=ImageDraw.Draw(img)

    # Fond dégradé
    for y in range(0,H,2):
        b=int(5+(y/H)*12)
        d.line([(0,y),(W,y)],fill=(0,0,b,255))

    # Vignette
    for r in range(min(W,H)//2,0,-20):
        alpha=int(50*(1-r/(min(W,H)/2)))
        cx0,cy0=CX-r*2,CY-r
        cx1,cy1=CX+r*2,CY+r
        if cx1>cx0 and cy1>cy0:
            d.ellipse([cx0,cy0,cx1,cy1],outline=(0,0,20,alpha))

    # Glow central
    pulse=0.5+math.sin(t*math.pi*2)*0.15
    for gr in range(350,0,-14):
        alpha=int(4*pulse*(1-gr/350))
        d.ellipse([CX-gr*1.8,CY-gr,CX+gr*1.8,CY+gr],fill=(0,int(40*pulse),int(120*pulse),alpha))

    # Grille perspective
    for i in range(0,28):
        ratio=i/28
        y=int(CY+(H-CY)*(ratio**1.4))
        spread=int(W*ratio*0.85)
        alpha=int(50*ratio)
        d.line([(CX-spread,y),(CX+spread,y)],fill=(0,60,160,alpha),width=1)
    for i in range(-14,15):
        d.line([(CX,CY),(CX+i*70,H)],fill=(0,50,140,25),width=1)

    # Étincelles lointaines
    for p in spark:
        p['x']+=p['vx']; p['y']+=p['vy']; p['life']+=0.06
        if abs(p['x'])>W: p['vx']*=-1
        if abs(p['y'])>H: p['vy']*=-1
        alpha=int(abs(math.sin(p['life']))*70)
        px,py=int(CX+p['x']*0.5),int(CY+p['y']*0.5)
        if 0<px<W and 0<py<H:
            d.ellipse([px-1,py-1,px+1,py+1],fill=(0,80,200,alpha))

    # Poussière volante
    for p in fly:
        p['x']+=p['vx']; p['y']+=p['vy']
        if p['x']<-W/2: p['x']=W/2
        if p['x']>W/2: p['x']=-W/2
        if p['y']<-H/2: p['y']=H/2
        if p['y']>H/2: p['y']=-H/2
        px,py=int(CX+p['x']),int(CY+p['y'])
        if 0<px<W and 0<py<H:
            d.ellipse([px-1,py-1,px+1,py+1],fill=(0,120,220,60))

    # Traînées rapides
    for p in streak:
        p['a']+=p['spd']
        px=int(CX+math.cos(p['a'])*p['r'])
        py=int(CY+p['y']*0.3)
        if 0<px<W and 0<py<H:
            d.ellipse([px-1,py-1,px+2,py+2],fill=(0,200,255,50))

    # Anneaux
    R1,R2,R3=320,260,200
    a1=t*math.pi*0.9; a2=-t*math.pi*1.3; a3=t*math.pi*0.7
    for R,ang,col,alpha,ry in [(R1,a1,(0,120,255),45,0.35),(R2,a2,(0,180,255),60,0.35),(R3,a3,(0,80,200),70,0.35)]:
        pts=[(int(CX+R*math.cos(math.radians(i)+ang)),int(CY+R*ry*math.sin(math.radians(i)+ang))) for i in range(361)]
        d.line(pts,fill=(*col,alpha),width=1)

    # Tirets anneaux
    for i in range(0,360,18):
        a=math.radians(i)+a1
        x1=int(CX+(R1-10)*math.cos(a)); y1=int(CY+(R1-10)*0.35*math.sin(a))
        x2=int(CX+(R1+10)*math.cos(a)); y2=int(CY+(R1+10)*0.35*math.sin(a))
        d.line([(x1,y1),(x2,y2)],fill=(0,180,255,140),width=2)
    for i in range(0,360,45):
        a=math.radians(i)+a3
        x1=int(CX+(R3-7)*math.cos(a)); y1=int(CY+(R3-7)*0.35*math.sin(a))
        x2=int(CX+(R3+7)*math.cos(a)); y2=int(CY+(R3+7)*0.35*math.sin(a))
        d.line([(x1,y1),(x2,y2)],fill=(0,150,255,120),width=2)

    # Sphère
    baseR=130
    for layer in range(baseR,0,-5):
        ratio=layer/baseR
        plasma=math.sin(ratio*6+t*math.pi*2.5)*math.sin(ratio*5+t*math.pi*1.8)*0.5+0.5
        r_c=int(plasma*20); g_c=int(ratio*80+plasma*40); b_c=int(150+ratio*50+plasma*30)
        alpha=int(210*(1-ratio*0.15))
        x0,y0,x1,y1=CX-layer,CY-layer,CX+layer,CY+layer
        if x1>x0 and y1>y0:
            d.ellipse([x0,y0,x1,y1],fill=(r_c,g_c,b_c,alpha))

    # Blob sphère
    blob=[]
    for i in range(120):
        a=(i/120)*math.pi*2
        w=math.sin(a*3+t*math.pi*1.8)*0.06+math.cos(a*4+t*math.pi*2.1)*0.05+math.sin(a*5+t*math.pi*2.8)*0.04
        r=baseR*(1+w)
        blob.append((CX+r*math.cos(a),CY+r*math.sin(a)))
    pulse_b=int(150+math.sin(t*math.pi*4)*30)
    d.polygon(blob,outline=(0,pulse_b,255,200))

    # Anneau intérieur pulsant
    R_in=int(baseR*1.2)
    for th in range(0,360,2):
        a=math.radians(th)
        px=int(CX+R_in*math.cos(a)); py=int(CY+R_in*math.sin(a))
        d.ellipse([px-1,py-1,px+1,py+1],fill=(0,int(180+math.sin(t*math.pi*3+th*0.05)*40),255,90))

    # Particules orbitales
    for p in orb:
        p['a']+=p['spd']
        scale=800/(800+p['dist']*80+400)
        px=int(CX+math.cos(p['a'])*math.cos(p['phi'])*p['dist']*110*scale)
        py=int(CY+math.sin(p['phi'])*p['dist']*55*scale+p['yo']*scale)
        alpha=int(180*abs(math.sin(t*math.pi*2+p['dist'])))
        r=max(1,int(2*scale))
        if 0<px<W and 0<py<H:
            d.ellipse([px-r,py-r,px+r,py+r],fill=(0,150,255,alpha))

    # Éclairs holographiques
    for pts,col in bolts_per_frame[idx]:
        if len(pts)>1:
            d.line(pts,fill=col,width=1)
            # Double trait pour glow
            d.line(pts,fill=(col[0],col[1],col[2],col[3]//3),width=3)

    # Scan lines
    for y in range(0,H,3):
        d.line([(0,y),(W,y)],fill=(0,50,130,5))

    img=img.filter(ImageFilter.GaussianBlur(0.4))
    img.save(f"{OUT}/frame_{idx:04d}.png",optimize=True)
    print(f"  Frame {idx+1}/{FRAMES}",end="\r")

print("Génération des frames JARVIS final...")
for i in range(FRAMES):
    draw_frame(i)
print("\nTerminé !")
