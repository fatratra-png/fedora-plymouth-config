import math, os, random
from PIL import Image, ImageDraw, ImageFilter

W, H = 1920, 1080
CX, CY = W//2, H//2
FRAMES = 60
OUT = "/tmp/jarvis_v3"
os.makedirs(OUT, exist_ok=True)

random.seed(42)
particles = [{'angle': random.random()*math.pi*2, 'dist': 150+random.random()*300,
              'speed': (random.random()*0.006+0.002)*(1 if random.random()<0.5 else -1),
              'size': random.random()*2+0.5, 'opacity': random.random()*0.5+0.2} for _ in range(60)]

def draw_frame(idx):
    t = idx / 60
    img = Image.new("RGBA", (W, H), (0, 0, 5, 255))
    d = ImageDraw.Draw(img)

    for y in range(H):
        b = int(5 + (y/H)*8)
        d.line([(0,y),(W,y)], fill=(0,0,b,255))

    pulse = 0.5 + math.sin(t*math.pi*2)*0.15
    for gr in range(300, 0, -12):
        alpha = int(3*pulse*(1-gr/300))
        d.ellipse([CX-gr,CY-gr,CX+gr,CY+gr], fill=(0,int(40*pulse),int(120*pulse),alpha))

    R1 = 320
    angle1 = t*math.pi*0.8
    pts1=[]
    for i in range(361):
        a=math.radians(i)+angle1
        pts1.append((CX+R1*math.cos(a), CY+R1*0.35*math.sin(a)))
    d.line(pts1, fill=(0,120,255,40), width=1)
    for i in range(4):
        a=math.radians(i*90)+angle1
        x1=(R1-8)*math.cos(a); y1=(R1-8)*0.35*math.sin(a)
        x2=(R1+8)*math.cos(a); y2=(R1+8)*0.35*math.sin(a)
        d.line([(CX+x1,CY+y1),(CX+x2,CY+y2)], fill=(0,150,255,130), width=2)

    R2 = 235
    angle2 = -t*math.pi*1.2
    pts2=[]
    for i in range(361):
        a=math.radians(i)+angle2
        pts2.append((CX+R2*math.cos(a), CY+R2*0.35*math.sin(a)))
    d.line(pts2, fill=(0,160,255,55), width=1)
    for i in range(8):
        a=math.radians(i*45)+angle2
        bright=180 if i%2==0 else 80
        x1=(R2-5)*math.cos(a); y1=(R2-5)*0.35*math.sin(a)
        x2=(R2+5)*math.cos(a); y2=(R2+5)*0.35*math.sin(a)
        d.line([(CX+x1,CY+y1),(CX+x2,CY+y2)], fill=(0,180,255,bright), width=2)

    baseR = 110
    blob=[]
    for i in range(120):
        a=(i/120)*math.pi*2
        w=math.sin(a*2+t*math.pi*2)*0.06+math.cos(a*3+t*math.pi*3.1)*0.04+math.sin(a*5+t*math.pi*1.7)*0.02
        r=baseR*(1+w)
        blob.append((CX+r*math.cos(a), CY+r*math.sin(a)))

    for layer in range(baseR, 0, -4):
        ratio = layer/baseR
        r_c=int(20*ratio); g_c=int(80*ratio); b_c=int(200*ratio)
        alpha=int(220*(1-ratio*0.2))
        x0=CX-layer; y0=CY-layer; x1=CX+layer; y1=CY+layer
        if x1>x0 and y1>y0:
            d.ellipse([x0,y0,x1,y1], fill=(r_c,g_c,b_c,alpha))

    d.polygon(blob, outline=(0,int(150+math.sin(t*math.pi*4)*30),255,200))

    R3=int(baseR*1.18)
    pulse_r=int(180+math.sin(t*math.pi*3)*30)
    for th in range(0,360,3):
        a=math.radians(th)
        px=CX+R3*math.cos(a); py=CY+R3*math.sin(a)
        d.ellipse([px-1,py-1,px+1,py+1], fill=(0,pulse_r,255,80))

    for p in particles:
        p['angle']+=p['speed']
        px=CX+p['dist']*math.cos(p['angle'])
        py=CY+p['dist']*0.35*math.sin(p['angle'])
        life=0.3+abs(math.sin(t*math.pi*2+p['dist']*0.01))*0.5
        alpha=int(p['opacity']*life*200)
        r=max(1,int(p['size']))
        d.ellipse([px-r,py-r,px+r,py+r], fill=(0,160,255,alpha))

    for y in range(0,H,4):
        d.line([(0,y),(W,y)], fill=(0,60,150,6))

    img=img.filter(ImageFilter.GaussianBlur(0.5))
    img.save(f"{OUT}/frame_{idx:04d}.png", optimize=True)
    print(f"  Frame {idx+1}/{FRAMES}", end="\r")

print("Génération...")
for i in range(FRAMES):
    draw_frame(i)
print("\nTerminé !")
