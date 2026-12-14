import math
from fontTools.ttLib.tables._g_l_y_f import GlyphCoordinates
def area(pts):
    return sum(pts[i][0]*pts[(i+1)%len(pts)][1]-pts[(i+1)%len(pts)][0]*pts[i][1] for i in range(len(pts)))/2
def embolden_x(glyf, name, hmtx, strength, stem=None):
    g=glyf[name]
    if g.isComposite() or g.numberOfContours<=0: return
    coords=list(g.coordinates); xmin0,xmax0=g.xMin,g.xMax
    if xmax0-xmin0<=0: return
    ends=g.endPtsOfContours; start=0; new=list(coords)
    # global orientation: outer contours clockwise in TrueType (negative area)
    for end in ends:
        pts=coords[start:end+1]; n=len(pts)
        if n<3: start=end+1; continue
        sign=1  # TrueType: filled area on the right of direction
        for i in range(n):
            # find distinct neighbours
            j=(i-1)%n
            while pts[j]==pts[i] and j!=i: j=(j-1)%n
            k=(i+1)%n
            while pts[k]==pts[i] and k!=i: k=(k+1)%n
            ix,iy=pts[i][0]-pts[j][0],pts[i][1]-pts[j][1]; ox,oy=pts[k][0]-pts[i][0],pts[k][1]-pts[i][1]
            li=math.hypot(ix,iy); lo=math.hypot(ox,oy)
            if li==0 or lo==0: continue
            ix/=li; iy/=li; ox/=lo; oy/=lo
            l=ix*ox+iy*oy+1
            if l<0.05: continue
            # outward normal for clockwise (TrueType) contours: rotate direction by +90deg -> (-dy, dx)
            sx=(-(iy+oy))/l*strength/2
            new[start+i]=(pts[i][0]+sx,pts[i][1])
        start=end+1
    # squeeze back to the original horizontal extent
    W=xmax0-xmin0; grow=0
    if stem:  # narrow glyphs (I, l, i, punctuation) keep more of the extra thickness
        grow=strength*max(0,min(1,(4*stem-W)/(2.5*stem)))
    xs=[p[0] for p in new]; a,b=min(xs),max(xs); sc=(W+grow)/(b-a)
    left=xmin0-grow/2
    new=[(left+(x-a)*sc,y) for x,y in new]
    g.coordinates=GlyphCoordinates(new); g.recalcBounds(glyf)
