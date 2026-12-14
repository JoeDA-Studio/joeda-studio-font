# Makes .otf (CFF outlines), .woff, .woff2 and .eot from the finished .ttf files
import os, subprocess, sys
from fontTools.ttLib import TTFont, newTable
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.fontBuilder import FontBuilder
OUT=sys.argv[1]
for fn in sorted(os.listdir(OUT)):
    if not fn.endswith('.ttf'): continue
    base=fn[:-4]; ttf=os.path.join(OUT,fn)
    # --- OTF ---
    f=TTFont(ttf); order=f.getGlyphOrder(); gs=f.getGlyphSet(); upm=f['head'].unitsPerEm
    cs={}
    for g in order:
        pen=T2CharStringPen(f['hmtx'][g][0],gs); gs[g].draw(pen); cs[g]=pen.getCharString()
    ps=f['name'].getDebugName(6); full=f['name'].getDebugName(4); fam=f['name'].getDebugName(16) or f['name'].getDebugName(1)
    fb=FontBuilder(upm,isTTF=False); fb.setupGlyphOrder(order)
    fb.setupCFF(ps,{'FullName':full,'FamilyName':fam,'Weight':f['name'].getDebugName(17) or 'Regular',
                    'Notice':'SIL Open Font License 1.1'},cs,{})
    cff=fb.font['CFF ']
    for t in ('glyf','loca','fpgm','prep','cvt ','gasp','hdmx','LTSH','VDMX'):
        if t in f: del f[t]
    f['CFF ']=cff; f.sfntVersion='OTTO'
    f['maxp'].tableVersion=0x00005000
    for a in ('maxPoints','maxContours','maxCompositePoints','maxCompositeContours','maxZones','maxTwilightPoints','maxStorage','maxFunctionDefs','maxInstructionDefs','maxStackElements','maxSizeOfInstructions','maxComponentElements','maxComponentDepth'):
        if hasattr(f['maxp'],a): delattr(f['maxp'],a)
    f['post'].formatType=3.0
    f['head'].indexToLocFormat=0
    import cffsubr; cffsubr.subroutinize(f)   # smaller CFF
    f.save(os.path.join(OUT,base+'.otf'))
    # --- WOFF / WOFF2 ---
    for flavor in ('woff','woff2'):
        w=TTFont(ttf); w.flavor=flavor; w.save(os.path.join(OUT,base+'.'+flavor))
    # --- EOT (for old Internet Explorer) ---
    with open(os.path.join(OUT,base+'.eot'),'wb') as eo:
        subprocess.run(['/tmp/eot/node_modules/.bin/ttf2eot',ttf],stdout=eo,check=True)
    sizes={e:os.path.getsize(os.path.join(OUT,base+'.'+e)) for e in ('otf','ttf','woff','woff2','eot')}
    print(base,sizes)
