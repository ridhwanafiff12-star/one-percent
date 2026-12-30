"""3D letter outlines from Inter Black -> glyphs.json (three.js typeface format). python3 glyphs.py <inter-latin-900-normal.woff2>"""
import json,sys
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
f=TTFont(sys.argv[1]); gs=f.getGlyphSet(); cm=f.getBestCmap(); U=f['head'].unitsPerEm
class P(BasePen):
    def __init__(s): super().__init__(gs); s.o=[]
    def _moveTo(s,p): s.o+=['m',*map(round,p)]
    def _lineTo(s,p): s.o+=['l',*map(round,p)]
    def _curveToOne(s,a,b,c): s.o+=['b',*map(round,c),*map(round,a),*map(round,b)]
    def _qCurveToOne(s,a,b): s.o+=['q',*map(round,b),*map(round,a)]
G={}
for ch in 'TEHAISQ01':
    p=P(); g=gs[cm[ord(ch)]]; g.draw(p); G[ch]=dict(ha=round(g.width),o=' '.join(map(str,p.o)))
json.dump(dict(glyphs=G,familyName='Inter',ascender=f['hhea'].ascent,descender=f['hhea'].descent,underlinePosition=-100,underlineThickness=50,boundingBox=dict(yMin=-500,xMin=0,yMax=2000,xMax=2000),resolution=U*.72),open('glyphs.json','w'))
