import unicodedata
from fontTools.pens.basePen import BasePen
class PolyPen(BasePen):
    def __init__(self,gs):
        super().__init__(gs); self.polys=[]; self.cur=[]
    def _moveTo(self,p): self.cur=[p]
    def _lineTo(self,p): self.cur.append(p)
    def _qCurveToOne(self,p1,p2):
        p0=self.cur[-1]
        for i in range(1,9):
            t=i/8; self.cur.append(((1-t)**2*p0[0]+2*(1-t)*t*p1[0]+t*t*p2[0],(1-t)**2*p0[1]+2*(1-t)*t*p1[1]+t*t*p2[1]))
    def _curveToOne(self,p1,p2,p3):
        p0=self.cur[-1]
        for i in range(1,9):
            t=i/8; a=(1-t)**3; b=3*(1-t)**2*t; c=3*(1-t)*t*t; d=t**3
            self.cur.append((a*p0[0]+b*p1[0]+c*p2[0]+d*p3[0],a*p0[1]+b*p1[1]+c*p2[1]+d*p3[1]))
    def _closePath(self):
        if len(self.cur)>2: self.polys.append(self.cur)
        self.cur=[]
    _endPath=_closePath
def extents(polys,y):
    xs=[]
    for poly in polys:
        n=len(poly)
        for i in range(n):
            (x1,y1),(x2,y2)=poly[i],poly[(i+1)%n]
            if (y1<=y<y2) or (y2<=y<y1):
                xs.append(x1+(y-y1)*(x2-x1)/(y2-y1))
    return (min(xs),max(xs)) if xs else None
def profile(polys,y0,y1,depth,step=5):
    """mean white depth on left and right, depth-limited, relative to glyph extreme in zone"""
    rows=[]; y=y0
    while y<=y1: rows.append(extents(polys,y)); y+=step
    have=[r for r in rows if r]
    if not have: return None
    L=min(r[0] for r in have); R=max(r[1] for r in have)
    dl=[min(r[0]-L,depth) if r else depth for r in rows]
    dr=[min(R-r[1],depth) if r else depth for r in rows]
    return L,R,sum(dl)/len(dl),sum(dr)/len(dr)
def category(ch):
    c=unicodedata.category(ch)
    if c=='Lu': return 'upper'
    if c in ('Ll','Lo','Lm'): return 'lower'
    if c in ('Nd','No'): return 'upper'
    return 'other'
def respace(f, ref_font, depth_ratio=0.15):
    """Optical spacing: equal white area per side, depth-limited (LetterSpacer method)."""
    gs=f.getGlyphSet(); cm=f.getBestCmap(); glyf=f['glyf']; hmtx=f['hmtx']
    xh=f['OS/2'].sxHeight; cap=f['OS/2'].sCapHeight; depth=depth_ratio*xh
    zones={'lower':(0,xh),'upper':(0,cap)}
    rgs=ref_font.getGlyphSet(); rcm=ref_font.getBestCmap()
    def polys(gset,name):
        p=PolyPen(gset); gset[name].draw(p); return p.polys
    # calibrate a target "mean white" per zone from the original font's reference letters
    target={}
    for zone,refs in (('lower','no'),('upper','HO')):
        y0,y1=zones[zone]; vals=[]
        for ch in refs:
            n=rcm[ord(ch)]; pr=profile(polys(rgs,n),y0-10,y1+10,depth)
            adv=ref_font['hmtx'][n][0]; L,R,ml,mr=pr
            vals+= [(L-0)+ml, (adv-R)+mr]   # sidebearing (from glyph extreme in zone) + mean depth
        target[zone]=sum(vals)/len(vals)
    shift={}; newadv={}
    names=set(cm.values())
    for code,name in cm.items():
        g=glyf[name]
        if g.isComposite() or g.numberOfContours<=0: continue
        ch=chr(code); cat=category(ch)
        P=polys(gs,name)
        if cat in zones: y0,y1=zones[cat]; t=target[cat]
        else:
            # punctuation/symbols: lowercase spacing, measured over the ink's own height inside the cap zone
            ys=[p[1] for poly in P for p in poly]; y0=max(min(ys),0); y1=min(max(ys),cap)
            if y1-y0<40: y0,y1=min(ys),max(ys)
            t=target['lower']
        pr=profile(P,y0-10,y1+10,depth)
        if not pr: continue
        L,R,ml,mr=pr
        lsb_zone=max(t-ml, 0.25*t)      # white from glyph extreme (in zone) to the edge
        rsb_zone=max(t-mr, 0.25*t)
        xmin=g.xMin; xmax=g.xMax
        # keep parts outside the zone (e.g. j hook, J hook, f top) from colliding badly: allow overhang but cap it
        newL=L-lsb_zone; newR=R+rsb_zone
        dx=-newL               # move outline so newL sits at x=0
        shift[name]=dx; newadv[name]=round(newR-newL)
    # apply simple glyph shifts
    from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
    for name,dx in shift.items():
        g=glyf[name]; c=g.coordinates; c.translate((round(dx),0)); g.recalcBounds(glyf)
        hmtx[name]=(newadv[name],g.xMin)
    # composites: follow their base (first) component, keep marks where they were relative to it
    for name in f.getGlyphOrder():
        g=glyf[name]
        if not g.isComposite(): continue
        base=g.components[0].glyphName
        if base not in shift: continue
        db=round(shift[base]); oldadv=hmtx[name][0]
        for comp in g.components:
            dc=round(shift.get(comp.glyphName,0))
            comp.x=comp.x-dc+db
        g.recalcBounds(glyf)
        hmtx[name]=(hmtx[base][0] + (oldadv - _oldadv.get(base,oldadv)), g.xMin)
    return target
_oldadv={}
def remember_adv(f):
    _oldadv.clear()
    for n in f.getGlyphOrder(): _oldadv[n]=f['hmtx'][n][0]
OPEN=set("AVWYTLPFKXZvwyktxrfz\"'.,-*/\\_‘’“”‚„:;")
def prune_kerning(f):
    """Keep kerning only where a diagonal/open shape is involved; spacing now handles the rest."""
    cm=f.getBestCmap(); openg={cm[ord(c)] for c in OPEN if ord(c) in cm}
    # add accented forms of open letters
    for code,n in cm.items():
        base=unicodedata.normalize('NFD',chr(code))[0]
        if base in OPEN: openg.add(n)
    gpos=f['GPOS'].table; zeroed=0
    for lk in gpos.LookupList.Lookup:
        if lk.LookupType!=2: continue
        for st in lk.SubTable:
            if st.Format==1:
                for i,a in enumerate(st.Coverage.glyphs):
                    for pv in st.PairSet[i].PairValueRecord:
                        if a not in openg and pv.SecondGlyph not in openg and pv.Value1 is not None and getattr(pv.Value1,'XAdvance',0):
                            pv.Value1.XAdvance=0; zeroed+=1
            elif st.Format==2:
                c1members={}; c2members={}
                for gname in st.Coverage.glyphs: c1members.setdefault(st.ClassDef1.classDefs.get(gname,0),set()).add(gname)
                for gname,c in st.ClassDef2.classDefs.items(): c2members.setdefault(c,set()).add(gname)
                for i,rec in enumerate(st.Class1Record):
                    o1=bool(c1members.get(i,set())&openg)
                    for j,r2 in enumerate(rec.Class2Record):
                        o2=bool(c2members.get(j,set())&openg) if j else False
                        if not o1 and not o2 and r2.Value1 is not None and getattr(r2.Value1,'XAdvance',0):
                            r2.Value1.XAdvance=0; zeroed+=1
    return zeroed

def caps_to_lowercase(f, depth_ratio=0.15, round_share=0.5):
    """Loosen capitals so their sides read like lowercase sides inside the x-height band.
    Every capital gets the same base amount (keeps capital-to-capital balance); round or
    tight-looking sides get part of what is still missing. Open shapes are left alone."""
    import statistics as stt
    gs=f.getGlyphSet(); cm=f.getBestCmap(); glyf=f['glyf']; hmtx=f['hmtx']
    xh=f['OS/2'].sxHeight; depth=depth_ratio*xh
    def side(name):
        p=PolyPen(gs); gs[name].draw(p); adv=hmtx[name][0]
        pr=profile(p.polys,-10,xh+10,depth)
        L,R,ml,mr=pr; return L+ml,(adv-R)+mr
    lc=[cm[ord(c)] for c in 'abcdefghijklmnopqrstuvwxyz']
    med=stt.median([v for n in lc for v in side(n)])
    base=med-stt.mean(side(cm[ord('H')]))           # uniform amount, from H
    changes={}
    for code,name in cm.items():
        if unicodedata.category(chr(code))!='Lu': continue
        g=glyf[name]
        if g.isComposite() or g.numberOfContours<=0: continue
        l,r=side(name)
        dl=base+round_share*max(0,med-(l+base)) if (l+base)<med else base
        dr=base+round_share*max(0,med-(r+base)) if (r+base)<med else base
        changes[name]=(dl,dr)
    remember_adv(f)
    for name,(dl,dr) in changes.items():
        g=glyf[name]; g.coordinates.translate((round(dl),0)); g.recalcBounds(glyf)
        hmtx[name]=(hmtx[name][0]+round(dl)+round(dr), g.xMin)
    for name in f.getGlyphOrder():
        g=glyf[name]
        if not g.isComposite(): continue
        b=g.components[0].glyphName
        if b not in changes: continue
        db=round(changes[b][0]); old=hmtx[name][0]
        for comp in g.components:
            dc=round(changes[comp.glyphName][0]) if comp.glyphName in changes else 0
            comp.x=comp.x-dc+db
        g.recalcBounds(glyf)
        hmtx[name]=(hmtx[b][0]+(old-_oldadv.get(b,old)), g.xMin)
    return round(base,1)

def tighten(f, share=0.20, depth_ratio=0.15):
    """Take the same amount off both sides of every character: share x the typical lowercase side white."""
    import statistics as stt
    gs=f.getGlyphSet(); cm=f.getBestCmap(); glyf=f['glyf']; hmtx=f['hmtx']
    xh=f['OS/2'].sxHeight; depth=depth_ratio*xh
    vals=[]
    for c in 'abcdefghijklmnopqrstuvwxyz':
        n=cm[ord(c)]; p=PolyPen(gs); gs[n].draw(p); adv=hmtx[n][0]
        L,R,ml,mr=profile(p.polys,-10,xh+10,depth); vals+=[L+ml,(adv-R)+mr]
    t=round(share*stt.median(vals))
    space=cm.get(32)
    for name in f.getGlyphOrder():
        adv,lsb=hmtx[name]
        if adv<=0 or name==space or name==cm.get(0xA0): continue
        g=glyf[name]
        if not g.isComposite() and g.numberOfContours>0:
            g.coordinates.translate((-t,0)); g.recalcBounds(glyf)
        hmtx[name]=(adv-2*t, g.xMin if g.numberOfContours else lsb)
    return t
