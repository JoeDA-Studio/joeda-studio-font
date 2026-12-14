from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from fontTools import subset
from fontTools.ttLib.removeOverlaps import removeOverlaps
import sys; sys.path.insert(0,'/tmp/jfont')
from embolden import embolden_x
from spacing import respace, prune_kerning, remember_adv, caps_to_lowercase, tighten
# (source weight, style name, weight class, uprights for capitals/figures/symbols, uprights for lowercase)
import os
SRC='/tmp/jfont/source-font.ttf'   # the upstream OFL font (its copyright is in OFL.txt)
OUT='/tmp/jfont/out'
STYLES=[(300,'Light',300,0.35,0.25),(400,'Regular',400,0.35,0.25),(500,'Medium',500,0.35,0.25),
        (600,'SemiBold',600,0.35,0.25),(700,'Bold',700,0.35,0.25),(700,'ExtraBold',800,0.50,0.35)]
UNI=list(range(0x20,0x7F))+list(range(0xA0,0x100))+[0x131,0x152,0x153,0x2013,0x2014,0x2018,0x2019,0x201A,0x201C,0x201D,0x201E,0x2020,0x2021,0x2022,0x2026,0x2030,0x2039,0x203A,0x2044,0x20AC,0x2122,0x2190,0x2191,0x2192,0x2193,0x2212,0x2248,0x2260,0x2264,0x2265]
def fixJ(f):
    g=f['glyf']['J']; c=g.coordinates; cap=f['OS/2'].sCapHeight
    pts=[(round(x),round(y)) for x,y in c]
    top=[i for i,(x,y) in enumerate(pts) if y==cap]
    xr=max(pts[i][0] for i in top)                      # right end of the bar
    # stem right edge = the x of the long vertical going down to the hook
    barbot=min(y for x,y in pts if y>300 and y<cap)
    stemR=max(x for x,y in pts if y==barbot and x<xr)
    keep=[]
    for i,(x,y) in enumerate(pts):
        if x==xr and y==barbot: continue                # drop outer bottom-right of the bar
        if x==stemR and y==barbot: continue             # drop inner corner (now colinear)
        keep.append(i)
    from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
    newc=[]; newf=[]
    for i in keep:
        x,y=c[i]
        if round(x)==xr and round(y)==cap: x=stemR
        newc.append((x,y)); newf.append(g.flags[i])
    g.coordinates=GlyphCoordinates(newc); g.flags=bytearray(newf); g.endPtsOfContours=[len(newc)-1]
    g.recalcBounds(f['glyf'])
    adv,lsb=f['hmtx']['J']; f['hmtx']['J']=(adv-(xr-stemR),lsb)
    widenJ(f)
    return xr-stemR
def fixA(f):
    # closer to the logo's a: straight stem with a flat bottom (no foot), wider bowl and hood
    glyf=f['glyf']; g=glyf['a']; c=[tuple(p) for p in g.coordinates]; fl=list(g.flags)
    outer=c[24][0]; inner=c[33][0]; joiny=c[34][1]
    stroke=c[21][1]-c[13][1]                     # hood thickness
    tx=c[16][0]-0.3*stroke                       # flat, vertical cut at the hood's left end
    ytop=c[21][1]; x21=c[21][0]; yb=c[13][1]                     # hood as thick as the stroke, flat underside
    c[16]=(tx,yb); c[15]=(tx+0.5*(c[13][0]-tx),yb); c[14]=(c[13][0]-0.2*(c[13][0]-tx),yb)
    c[17]=(tx,yb+0.55*stroke)
    c[18]=(tx,ytop); c[19]=(tx+0.45*(x21-tx),ytop); c[20]=(x21-0.15*(x21-tx),ytop)   # flatter top
    newpts=c[:25]+[(outer,0),(inner,0),(inner,joiny)]+c[35:]
    newfl=fl[:25]+[1,1,1]+fl[35:]
    ends=[g.endPtsOfContours[0]-(35-25)+3, g.endPtsOfContours[1]-(35-25)+3]
    # widen to the left of the stem's inner edge, keeping stroke thickness
    stemIn=c[9][0]; leftStroke=max(c[16][0],c[47][0])
    d=0.13*f['hmtx']['a'][0]
    out=[]
    for x,y in newpts:
        if x<=leftStroke: x2=x-d
        elif x<stemIn: x2=x-d*(stemIn-x)/(stemIn-leftStroke)
        else: x2=x
        out.append((x2+d,y))
    from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
    g.coordinates=GlyphCoordinates(out); g.flags=bytearray(newfl); g.endPtsOfContours=ends
    g.recalcBounds(glyf); f['hmtx']['a']=(round(g.xMax+40),g.xMin)
def fixj(f):
    # longer hook on the lowercase j (dotless j is the base of j and its accented forms)
    glyf=f['glyf']; g=glyf['uni0237']; c=[tuple(p) for p in g.coordinates]
    up=[x for x,y in c if y>0]; stemL=min(up); stemR=max(up); stem=stemR-stemL
    xmin=min(x for x,y in c); d=0.8*stem
    c=[(x-d,y) if (y<0 and abs(x-xmin)<1) else (x,y) for x,y in c]
    from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
    g.coordinates=GlyphCoordinates(c); g.recalcBounds(glyf)
    f['hmtx']['uni0237']=(f['hmtx']['uni0237'][0], g.xMin)
def widenJ(f):
    # make J as wide as D: stretch only the part left of the stem (bar end and hook),
    # keep the stem and the hook's end stroke at their own thickness
    glyf=f['glyf']; g=glyf['J']; D=glyf['D']
    pts=list(g.coordinates); cap=f['OS/2'].sCapHeight
    lows=[(x,y) for x,y in pts if y<=0.43*cap]
    ytop=max(y for x,y in lows); tR=max(x for x,y in lows if y==ytop)
    stemL=min(x for x,y in pts if 0.28*cap<=y<=0.7*cap and x>tR)
    delta=(D.xMax-D.xMin)-(g.xMax-g.xMin)
    if delta<=0: return
    new=[]
    for x,y in pts:
        if x<=tR: x2=x-delta
        elif x<stemL: x2=x-delta*(stemL-x)/(stemL-tR)
        else: x2=x
        new.append((x2+delta,y))
    from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
    g.coordinates=GlyphCoordinates(new); g.recalcBounds(glyf)
    adv,lsb=f['hmtx']['J']; f['hmtx']['J']=(adv+round(delta),g.xMin)
for w,st,wclass,UPRIGHT,UPRIGHT_LC in STYLES:
    f=instancer.instantiateVariableFont(TTFont(SRC),{'wght':w},updateFontNames=False)
    ref=instancer.instantiateVariableFont(TTFont(SRC),{'wght':w},updateFontNames=False)
    cut=fixJ(f)
    fixA(f)
    fixj(f)
    stem=f['glyf']['l'].xMax-f['glyf']['l'].xMin
    import unicodedata
    rev={}
    for code,gname in f.getBestCmap().items(): rev.setdefault(gname,code)
    def is_lower(gn):
        if gn in rev: return unicodedata.category(chr(rev[gn])) in ('Ll',)
        base=gn.split('.')[0]
        if base in rev: return unicodedata.category(chr(rev[base])) in ('Ll',)
        parts=base.split('_')
        if all(len(p)==1 and p.islower() for p in parts): return True   # ligatures like f_f_i
        return base in ('fi','fl','ff','ffi','ffl','dotlessi','dotlessj','uni0237')
    for gn in f.getGlyphOrder():
        k=UPRIGHT_LC if is_lower(gn) else UPRIGHT
        embolden_x(f['glyf'],gn,f['hmtx'],k*stem,stem)
    for gn in f.getGlyphOrder():
        gg=f['glyf'][gn]
        if gg.numberOfContours: f['hmtx'][gn]=(f['hmtx'][gn][0], gg.xMin if hasattr(gg,'xMin') else 0)
    remember_adv(f)
    respace(f,ref)
    caps_to_lowercase(f)
    print(st,'tightened each side by',tighten(f))
    zeroed=prune_kerning(f)
    try: removeOverlaps(f)
    except Exception as e: print('overlap',e)
    n=f['name']
    fam='JoeDA Studio'; ps='JoeDAStudio-'+st
    legacy_fam=fam if st in ('Regular','Bold') else fam+' '+st
    legacy_sub=st if st in ('Regular','Bold') else 'Regular'
    for rec in list(n.names):
        if rec.nameID in (1,2,3,4,6,16,17,25,256,257,258,259,260,261,262,263,264,265,266,267,268,269,270): n.removeNames(nameID=rec.nameID)
    cr=n.getDebugName(0)
    n.setName(cr+' Modifications Copyright 2026 Joe D. Angsioco (JoeDA Studio).',0,3,1,0x409)
    n.setName(legacy_fam,1,3,1,0x409); n.setName(legacy_sub,2,3,1,0x409)
    n.setName('1.900;JoeDA Studio;'+ps,3,3,1,0x409); n.setName(fam+' '+st,4,3,1,0x409)
    n.setName('Version 1.900',5,3,1,0x409); n.setName(ps,6,3,1,0x409)
    n.setName(fam,16,3,1,0x409); n.setName(st,17,3,1,0x409)
    n.setName('This Font Software is licensed under the SIL Open Font License, Version 1.1. This license is available with a FAQ at: https://openfontlicense.org',13,3,1,0x409)
    n.setName('https://openfontlicense.org',14,3,1,0x409)
    if 'STAT' in f: del f['STAT']
    f['OS/2'].usWeightClass=wclass
    f['OS/2'].fsSelection = (f['OS/2'].fsSelection & ~0b1100001) | (0x20 if st=='Bold' else 0x40 if st=='Regular' else 0)
    f['head'].macStyle = 1 if st=='Bold' else 0
    tmp=f'{OUT}/_{ps}.ttf'; f.save(tmp)
    for flavor,ext in ((None,'ttf'),('woff2','woff2')):
        o=subset.Options(); o.flavor=flavor; o.layout_features=['*']; o.name_IDs=['*']; o.name_languages=['*']; o.notdef_outline=True; o.hinting=False; o.desubroutinize=True
        ft=TTFont(tmp); s=subset.Subsetter(o); s.populate(unicodes=UNI); s.subset(ft)
        path=f'{OUT}/{ps}.{ext}'; ft.flavor=flavor; ft.save(path)
    os.remove(tmp)
    print(st, 'cut',cut, {e:os.path.getsize(f'{OUT}/{ps}.{e}') for e in ('ttf','woff2')})
