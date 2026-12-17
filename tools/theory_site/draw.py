"""Line drawings in the style of dieabdulhadi.com/theory: thin strokes on the dark card, small mono labels,
rose and violet for the two sides of an idea. Every function returns an <svg> string with a text description."""
import html, textwrap
ROSE,VIOLET,GOLD,RED,GREEN,DIM,FAINT,FG,LINE='#e8899f','#9d86ea','#e3c27e','#e06a6a','#7fc6a0','#9a90a3','#6d6475','#efe9f1','#3a3242'
MONO="IBM Plex Mono,ui-monospace,Menlo,Consolas,monospace"; SERIF="Cormorant Garamond,Georgia,serif"
E=html.escape
def svg(w,h,body,desc):
    return (f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{E(desc)}" xmlns="http://www.w3.org/2000/svg">'
            f'<defs><marker id="ah" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
            f'<path d="M1 1 9 5 1 9" fill="none" stroke="{DIM}" stroke-width="1.2"/></marker></defs>{body}</svg>')
def t(x,y,s,size=11,col=DIM,anchor='middle',font=MONO,italic=False,weight=None):
    st=' font-style="italic"' if italic else ''; wt=f' font-weight="{weight}"' if weight else ''
    return f'<text x="{x:.1f}" y="{y:.1f}" font-family="{font}" font-size="{size}" fill="{col}" text-anchor="{anchor}"{st}{wt}>{E(str(s))}</text>'
def lines(x,y,s,width,size=11,col=DIM,anchor='middle',lh=None,font=MONO,maxl=7,italic=False):
    lh=lh or size*1.45; out=[]; L=textwrap.wrap(str(s),width)
    if len(L)>maxl: L=L[:maxl]; L[-1]=L[-1].rstrip(',.;')+' …'
    for i,l in enumerate(L): out.append(t(x,y+i*lh,l,size,col,anchor,font,italic))
    return ''.join(out), len(L)*lh
def box(x,y,w,h,col=LINE,r=8,fill='none',dash=None):
    d=f' stroke-dasharray="{dash}"' if dash else ''
    return f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{fill}" stroke="{col}" stroke-width="1"{d}/>'
def arrow(x1,y1,x2,y2,col=DIM,dash=None):
    d=f' stroke-dasharray="{dash}"' if dash else ''
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{col}" stroke-width="1"{d} marker-end="url(#ah)"/>'
def line(x1,y1,x2,y2,col=LINE,dash=None,w=1):
    d=f' stroke-dasharray="{dash}"' if dash else ''
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{col}" stroke-width="{w}"{d}/>'
def dot(x,y,r=3,col=FG,op=1): return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{col}" fill-opacity="{op}"/>'
def ring(x,y,r,col=LINE,dash=None):
    d=f' stroke-dasharray="{dash}"' if dash else ''
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="none" stroke="{col}" stroke-width="1"{d}/>'
def cloud(x,y,r,n,col,seed=1,op=.8):
    import random; R=random.Random(seed); o=[]
    for i in range(n):
        a=R.random()*6.283; rr=r*R.random()**.5; o.append(dot(x+rr*__import__('math').cos(a),y+rr*__import__('math').sin(a),1.4,col,op*(.5+.5*R.random())))
    return ''.join(o)

# ---------- 1. two ways: the standard answer beside hers ----------
def two_ways(left_title,left_steps,right_title,right_steps,middle='tested against',desc=None):
    W=640; colw=250; lx=40; rx=350; y0=58; out=[t(lx+colw/2,28,left_title,12,FG),t(rx+colw/2,28,right_title,12,VIOLET)]
    def column(x,steps,col):
        y=y0; o=[]
        for i,s in enumerate(steps):
            body,hh=lines(x+colw/2,y+22,s,34,11,col if i==len(steps)-1 and col!=DIM else DIM)
            h=max(40,hh+22); o.append(box(x,y,colw,h,col if col!=DIM else LINE)); o.append(body)
            if i<len(steps)-1: o.append(arrow(x+colw/2,y+h+2,x+colw/2,y+h+20))
            y+=h+24
        return ''.join(o),y
    a,ya=column(lx,left_steps,DIM); b,yb=column(rx,right_steps,VIOLET); H=max(ya,yb)+18
    out+= [a,b,line(320,48,320,H-30,LINE,'3 4'),t(320,H-12,middle,10,FAINT)]
    return svg(W,H,''.join(out),desc or f'{left_title}: {"; ".join(left_steps)}. {right_title}: {"; ".join(right_steps)}.')

# ---------- 2. result bars ----------
def bars(rows,unit='',lower_better=False,note='',desc=None,maxv=None,minv=0):
    """rows: (label, value, shown_text, kind) kind in hers|rival|best"""
    W=640; top=20; rh=34; H=top+rh*len(rows)+46; x0=min(300,max(120,int(max(len(r[0]) for r in rows)*6.8)+24)); x1=570
    mv=maxv or max(r[1] for r in rows)*1.08 or 1; o=[]
    for i,(lab,v,shown,kind) in enumerate(rows):
        y=top+i*rh; col={'hers':VIOLET,'best':ROSE}.get(kind,'#4a4252')
        o.append(t(x0-12,y+15,lab,11,FG if kind=='hers' else DIM,'end'))
        w=max(2,(x1-x0)*(v-minv)/max(1e-9,mv-minv)); o.append(f'<rect x="{x0}" y="{y+4}" width="{w:.1f}" height="16" rx="3" fill="{col}" fill-opacity="{.85 if kind!="rival" else .55}"/>')
        o.append(t(x0+w+8,y+16,shown,11,FG if kind!='rival' else DIM,'start'))
    o.append(line(x0,top,x0,top+rh*len(rows),LINE))
    if minv: note=(note+'; ' if note else '')+'bars start at %g, not 0, so small gaps show'%minv
    foot=(('lower is better' if lower_better else 'higher is better')+('; '+unit if unit else '')+('; '+note if note else ''))
    if len(foot)>96: H+=12
    ft,_=lines(20,H-26 if len(foot)>96 else H-14,(('lower is better' if lower_better else 'higher is better')+('; '+unit if unit else '')+('; '+note if note else '')),96,10,FAINT,'start',maxl=2); o.append(ft)
    return svg(W,H,''.join(o),desc or '; '.join(f'{r[0]} {r[2]}' for r in rows))

# ---------- 3. pipeline: steps left to right ----------
def pipeline(steps,desc=None,accent_last=True):
    n=len(steps); W=640; gap=14; bw=(W-40-gap*(n-1))/n; o=[]; hmax=0; parts=[]
    for i,s in enumerate(steps):
        body,hh=lines(20+i*(bw+gap)+bw/2,44,s,max(8,int(bw/7.2)),11,VIOLET if (accent_last and i==n-1) else DIM); parts.append((body,hh)); hmax=max(hmax,hh)
    h=hmax+30
    for i,(body,hh) in enumerate(parts):
        x=20+i*(bw+gap); o.append(box(x,20,bw,h,VIOLET if (accent_last and i==n-1) else LINE)); o.append(t(x+12,14+0,str(i+1),10,ROSE,'start')); o.append(body)
        if i<n-1: o.append(arrow(x+bw+1,20+h/2,x+bw+gap-1,20+h/2))
    return svg(W,h+40,''.join(o),desc or ' then '.join(steps))

# ---------- 4. the family: members that see differently, one answer only when all agree ----------
def family(members=('raw view','coarse view','wider net'),inp='a new moment',agree='all agree: answer',disagree='they disagree: "I don\'t know"',desc=None):
    W=640; H=300; o=[]; cxs=[190,290,390]; cols=[VIOLET,ROSE,GOLD]
    o.append(dot(90,150,5,FG)); o.append(t(90,182,inp,11,FG))
    for i,(x,m) in enumerate(zip(cxs,members)):
        y=[80,150,220][i]; o.append(line(96,150,x-34,y,LINE)); o.append(cloud(x,y,24,46,cols[i],seed=i+3)); o.append(ring(x,y,30,cols[i])); o.append(t(x,y+46 if i==2 else y-38,m,10,cols[i]))
        o.append(line(x+32,y,468,150,LINE))
    o.append(ring(480,150,12,FG)); o.append(t(480,154,'?',11,FG))
    o.append(arrow(494,140,540,104,GREEN)); a1,_=lines(630,86,agree,26,10,GREEN,'end',maxl=3); o.append(a1)
    o.append(arrow(494,160,540,196,GOLD)); a2,_=lines(630,216,disagree,26,10,GOLD,'end',maxl=3); o.append(a2)
    return svg(W,H,''.join(o),desc or f'One moment goes to three members who see it differently: {", ".join(members)}. When all agree she answers; when they disagree she says she does not know.')

# ---------- 5. memory lanes: lived, kept, replayed in sleep ----------
def lanes(rows,desc=None,mid='the same handing over'):
    """rows: [(name, [steps...], colour)]"""
    W=640; o=[]; y=40
    for name,steps,col in rows:
        o.append(t(20,y+4,name,12,col,'start')); n=len(steps); x0=130; step=(W-x0-30)/max(1,n-1)
        for i,s in enumerate(steps):
            x=x0+i*step; o.append(dot(x,y,4,col)); o.append(t(x,y+24,s,10,DIM))
            if i<n-1: o.append(arrow(x+8,y,x+step-10,y,col))
        y+=78
    o.append(t(W/2,y-18,mid,10,FAINT))
    return svg(W,y,''.join(o),desc or '; '.join(f'{n}: {" then ".join(s)}' for n,s,c in rows))

# ---------- 6. a scale of dots: the scoreboard ----------
def tally(groups,desc=None):
    """groups: [(label, count, colour)]"""
    W=640; o=[]; x=30; y=40; per=17
    for lab,c,col in groups:
        o.append(t(30,y,f'{lab}: {c}',12,col,'start')); rows=(c+per-1)//per
        for i in range(c): o.append(dot(36+(i%per)*34,y+22+(i//per)*24,7,col,.85))
        y+=40+rows*24
    return svg(W,y,''.join(o),desc or ', '.join(f'{c} {l}' for l,c,_ in groups))

# ---------- 7. two distributions: the lived and the new ----------
def shift(left='the lived world',right='the world now',note='',desc=None):
    import math
    W=640; H=230; o=[]
    def curve(mu,sd,col,dash=None):
        pts=[]; 
        for i in range(0,121):
            x=40+i*4.6; z=(i/120*10-mu)/sd; y=180-130*math.exp(-z*z/2); pts.append(f'{x:.1f},{y:.1f}')
        d=f' stroke-dasharray="{dash}"' if dash else ''
        return f'<polyline points="{" ".join(pts)}" fill="none" stroke="{col}" stroke-width="1.4"{d}/>'
    o+= [line(40,180,600,180,LINE),curve(4,1.1,VIOLET),curve(6.2,1.3,ROSE,'4 3'),t(220,40,left,11,VIOLET),t(450,40,right,11,ROSE)]
    if note: o.append(t(320,212,note,10,FAINT))
    return svg(W,H,''.join(o),desc or f'Two hills: {left} and {right}, moved apart. {note}')

# ---------- 8. peers around her ----------
def peers(n=8,bad=(2,5),desc=None,centre='her lived moments'):
    import math
    W=640; H=300; o=[]; cx,cy,R=320,150,110
    o.append(cloud(cx,cy,30,60,VIOLET,7)); o.append(ring(cx,cy,36,VIOLET)); o.append(t(cx,cy+56,centre,10,VIOLET))
    for i in range(n):
        a=-math.pi/2+i*2*math.pi/n; x,y=cx+R*math.cos(a)*1.6,cy+R*math.sin(a); liar=i in bad
        o.append(arrow(x-(x-cx)*.18,y-(y-cy)*.18,cx+(x-cx)*.42,cy+(y-cy)*.42,RED if liar else DIM,'3 3' if liar else None))
        o.append(dot(x,y,6,RED if liar else FG,.9)); o.append(t(x,y-12 if y<cy else y+20,'lies' if liar else 'peer',10,RED if liar else DIM))
    return svg(W,H,''.join(o),desc or f'{n} peers send lessons to her; {len(bad)} lie. She checks each lesson against her own lived moments.')

# ---------- 9. an image and a small push ----------
def attack(desc=None):
    W=640; H=250; o=[]
    def digit(x,y,s,col,noise=False):
        import random; R=random.Random(4); g=[]
        pat=["..##..",".#..#.","....#.","...#..","..#...",".####."]
        for r,row in enumerate(pat):
            for c,ch in enumerate(row):
                v=1 if ch=='#' else 0
                if noise: v=min(1,max(0,v+R.uniform(-.25,.25)))
                g.append(f'<rect x="{x+c*s:.1f}" y="{y+r*s:.1f}" width="{s-1:.1f}" height="{s-1:.1f}" fill="{col}" fill-opacity="{.08+.85*v:.2f}"/>')
        return ''.join(g)
    o+= [digit(40,60,16,FG),t(88,180,'a 2',11,FG),t(160,128,'+',18,DIM),digit(190,60,16,RED,True),t(238,180,'+ a push no eye sees (eps)',10,RED),arrow(300,110,350,110)]
    o.append(family.__wrapped__(380,110) if hasattr(family,'__wrapped__') else '')
    for i,(y,col,lab) in enumerate([(60,VIOLET,'raw: "7"'),(110,ROSE,'coarse: "2"'),(160,GOLD,'wider: "2"')]):
        o.append(ring(400,y,14,col)); o.append(t(424,y+4,lab,10,col,'start'))
        o.append(line(414,y,520,110,LINE))
    o+= [ring(530,110,11,FG),t(530,114,'?',10,FG),arrow(542,110,600,110,GOLD),t(600,138,'refuse',11,GOLD,'end')]
    return svg(W,H,''.join(o),desc or 'A digit with a tiny push added. Her three members are fooled differently, they disagree, so she refuses instead of answering wrongly.')

# ---------- 10. scales: where a verdict or a novelty sits ----------
def scales(rows,desc=None):
    """rows: [(title, [stops...], index_of_marker or None, colour)]"""
    W=640; o=[]; y=40
    for title,stops,k,col in rows:
        o.append(t(20,y-14,title,11,FG,'start')); x0,x1=40,600; n=len(stops)
        o.append(line(x0,y+6,x1,y+6,LINE))
        for i,s in enumerate(stops):
            x=x0+(x1-x0)*i/(n-1); on=(k==i)
            o.append(dot(x,y+6,7 if on else 3,col if on else FAINT,1 if on else .8))
            if on: o.append(ring(x,y+6,12,col))
            o.append(t(x,y+34,s,10,col if on else DIM,'middle' if 0<i<n-1 else ('start' if i==0 else 'end')))
        y+=78
    return svg(W,y-10,''.join(o),desc or '; '.join(f'{r[0]}: {r[1][r[2]] if r[2] is not None else "unknown"}' for r in rows))

# ---------- 11. a strip of scenes ----------
def strip(items,desc=None):
    """items: [(label, colour)] one mark per scene"""
    W=640; n=len(items); o=[]; step=(W-60)/max(1,n-1) if n>1 else 0
    o.append(line(30,40,W-30,40,LINE))
    for i,(lab,col) in enumerate(items):
        x=30+i*step; o.append(dot(x,40,5,col,.9))
    o.append(t(30,74,'first scene',10,FAINT,'start')); o.append(t(W-30,74,'last scene',10,FAINT,'end'))
    return svg(W,90,''.join(o),desc or f'{n} scenes')
