import math
W,H=1920,440
def star(x,y,r,fill):
    pts=[]
    for i in range(10):
        a=-math.pi/2+i*math.pi/5; rr=r if i%2==0 else r*0.42
        pts.append(f"{x+rr*math.cos(a):.1f},{y+rr*math.sin(a):.1f}")
    return f'<polygon points="{" ".join(pts)}" fill="{fill}"/>'
def base(extra):
    grid="".join(star(110+40*c+(20 if r%2 else 0),40+21*r,5,"#ffffff") for r in range(6) for c in range(5 if r%2 else 6))
    lines="".join(f'<path d="M0 {y} C 600 {y-40}, 1300 {y+30}, 1920 {y-20}" stroke="#ffffff" stroke-opacity="0.05" fill="none" stroke-width="2"/>' for y in range(70,330,45))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice">
<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b1a38"/><stop offset="1" stop-color="#132447"/></linearGradient></defs>
<rect width="{W}" height="{H}" fill="url(#g)"/>{lines}
<g opacity="0.12">{grid}</g>
<path d="M0 300 C 500 270, 1200 250, 1920 280 L1920 440 L0 440Z" fill="#0f2547"/>
<path d="M0 345 C 600 330, 1300 300, 1920 330 L1920 440 L0 440Z" fill="#16305a"/>
<path d="M0 395 C 700 375, 1300 360, 1920 385 L1920 440 L0 440Z" fill="#1f3a6c"/>
{extra}</svg>'''
LINE='stroke="#e8e4da" stroke-width="2" fill="none"'
GOLD="#d6b24a"
def fan(dots,stars,mirror=False):
    out=""
    for (dx,dy) in dots:
        for (sx,sy) in stars:
            pass
    pairs=list(zip(dots*2,stars))
    # each star connects to one dot and the dot below it
    for i,(sx,sy) in enumerate(stars):
        d=dots[i%len(dots)]
        cx=(sx+d[0])/2+(-60 if not mirror else 60); cy=(sy+d[1])/2+40
        out+=f'<path d="M{d[0]} {d[1]} Q {cx} {cy} {sx} {sy}" {LINE} stroke-opacity="0.85"/>'
        out+=f'<path d="M{dots[0][0]} {dots[0][1]+0} Q {cx} {cy+60} {sx} {sy}" {LINE} stroke-opacity="0.35"/>'
    for d in dots: out+=f'<circle cx="{d[0]}" cy="{d[1]}" r="11" fill="{GOLD}"/>'
    for s in stars: out+=star(s[0],s[1],13,"#f4f1e8")
    return out
def mirror_pts(p): return [(W-x,y) for x,y in p]
L_d=[(205,437),(273,398),(342,355)]; L_s=[(448,70),(506,150),(568,230),(618,308)]
blogs=fan(L_d,L_s)+fan(mirror_pts(L_d),mirror_pts(L_s),True)
open('banner-blogs.svg','w').write(base(blogs))
# analysis: gold star left, fan of lines right
an=""
for (ex,ey) in [(1720,95),(1720,160),(1920,250),(1300,440),(1920,120)]:
    an+=f'<path d="M150 162 Q {(150+ex)/2} {(162+ey)/2+ (20 if ey>162 else -10)} {ex} {ey}" {LINE} stroke-opacity="0.6"/>'
an+=star(150,162,20,GOLD)+star(1720,95,12,"#f4f1e8")+star(1720,160,12,"#f4f1e8")
open('banner-analysis.svg','w').write(base(an))
# model un: orbit rings with gold dot
mu=f'<ellipse cx="1600" cy="210" rx="210" ry="210" {LINE} stroke-opacity="0.5"/><ellipse cx="1600" cy="210" rx="95" ry="210" {LINE} stroke-opacity="0.5"/><path d="M1390 210 H1810 M1415 110 H1785 M1415 310 H1785" {LINE} stroke-opacity="0.5"/>'
mu+=f'<circle cx="1660" cy="140" r="14" fill="{GOLD}"/>'+star(240,150,18,GOLD)
mu+=f'<path d="M240 150 Q 800 120 1390 210" {LINE} stroke-opacity="0.45"/>'
open('banner-model-un.svg','w').write(base(mu))
# political provenance: rising stairs of stars
pp=""; prev=None
pts=[(1150,400),(1300,330),(1450,260),(1600,190),(1750,110)]
for i,(x,y) in enumerate(pts):
    if prev: pp+=f'<path d="M{prev[0]} {prev[1]} L{x} {prev[1]} L{x} {y}" {LINE} stroke-opacity="0.7"/>'
    prev=(x,y)
pp+=f'<circle cx="1150" cy="400" r="11" fill="{GOLD}"/>'+star(1750,85,22,"#f4f1e8")
pp+="".join(f'<circle cx="{x}" cy="{y}" r="6" fill="#f4f1e8"/>' for x,y in pts[1:-1])
open('banner-political-provenance.svg','w').write(base(pp))
# home: both fans, softer
H_d=[(120,437),(170,398),(225,355)]; H_s=[(250,90),(300,165),(350,240),(400,312)]
open('banner-home.svg','w').write(base(fan(H_d,H_s)+fan(mirror_pts(H_d),mirror_pts(H_s),True)))

# icons: navy rounded tile, cream line art, gold dot
def tile(inner):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 200 200"><rect width="200" height="200" rx="26" fill="#13203f"/><g stroke="#f3ecdc" stroke-width="7" fill="none" stroke-linecap="round" stroke-linejoin="round">{inner}</g></svg>'''
doc='<path d="M50 38 H118 a8 8 0 0 1 8 8 V160 a8 8 0 0 1 -8 8 H50 a8 8 0 0 1 -8 -8 V46 a8 8 0 0 1 8 -8Z"/><path d="M62 66 H106 M62 88 H106 M62 110 H96 M62 132 H84"/><path d="M160 72 L174 82 L128 154 L112 162 L114 144Z"/><path d="M154 82 L168 92"/></g><circle cx="98" cy="132" r="8" fill="#d6b24a"/><g>'
globe='<circle cx="100" cy="88" r="52"/><ellipse cx="100" cy="88" rx="24" ry="52"/><path d="M48 88 H152 M56 62 H144 M56 114 H144"/><path d="M100 140 V164 M72 166 H128"/></g><circle cx="130" cy="58" r="9" fill="#d6b24a"/><g>'
stairs='<path d="M44 160 H156 V70 H130 V96 H104 V120 H78 V144 H52"/><path d="M44 160 V150"/></g><circle cx="58" cy="128" r="9" fill="#d6b24a"/><g fill="none" stroke="#f3ecdc" stroke-width="6" stroke-linejoin="round">'+star(140,40,20,"none").replace('fill="none"','')+'</g><g>'
open('icon-analysis.svg','w').write(tile(doc))
open('icon-model-un.svg','w').write(tile(globe))
open('icon-political-provenance.svg','w').write(tile(stairs))
