"""Original, deterministic newspaper artwork. Build with Python 3 + Pillow."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
PAPER = '#f8f6ef'
INK = '#151a1c'
RED = '#a32c32'
COLORS = {'P':'#6d4475','E':'#8c611f','T':'#246778','O':'#336b48','S':'#25665d','B':'#845548','D':'#3e5770'}
FONT_DIR = Path('/usr/share/fonts/truetype/freefont')
def font(size, serif=False, bold=False):
    return ImageFont.truetype(str(FONT_DIR / ('Free' + ('Serif' if serif else 'Sans') + ('Bold' if bold else '') + '.ttf')), size)

im = Image.new('RGB', (1024,1024), PAPER)
d = ImageDraw.Draw(im)
TEXT_AUDIT = []
def text(s, box, size, serif=False, bold=False, fill=INK, leading=None):
    assert '…' not in s
    x,y,r,b = box
    f = font(size,serif,bold)
    lines=[]
    for paragraph in s.split('\n'):
        line=''
        for word in paragraph.split():
            trial=(line+' '+word).strip()
            if d.textlength(trial,font=f) > r-x and line:
                lines.append(line); line=word
            else: line=trial
        lines.append(line)
    step=leading or size
    bounds=[]
    for i,line in enumerate(lines):
        yy=y+i*step
        bb=d.textbbox((x,yy),line,font=f,anchor='lt')
        assert bb[0]>=x and bb[2]<=r and bb[3]<=b, (s,box,bb)
        d.text((x,yy),line,font=f,fill=fill,anchor='lt')
        bounds.append(bb)
    TEXT_AUDIT.append({'text':s,'box':box,'bounds':bounds,'font_px':size})

def rule(x,y,r,b=None): d.line((x,y,r,y if b is None else b),fill=INK,width=2)
def tag(n,cat,x,y):
    d.rectangle((x,y+2,x+4,y+12),fill=COLORS[cat])
    text(f'{n:02d} / {cat}',(x+10,y,x+90,y+18),14,bold=True,fill=COLORS[cat])

def icon(kind,x,y):
    if kind=='ship':
        d.line([(x,y+26),(x+50,y+26),(x+42,y+37),(x+8,y+37),(x,y+26)],fill=INK,width=3)
        d.rectangle((x+10,y+13,x+36,y+25),outline=INK,width=3)
        d.line((x+7,y+44,x+48,y+44),fill=INK,width=2)
        d.line([(x+42,y+18),(x+49,y+4),(x+56,y+20)],fill=RED,width=3)
    elif kind=='lock':
        d.arc((x+5,y,x+27,y+29),180,360,fill=INK,width=3)
        d.rectangle((x,y+14,x+32,y+38),outline=INK,width=3)
        d.ellipse((x+14,y+23,x+18,y+28),fill=INK)
    else:
        d.rounded_rectangle((x+10,y,x+22,y+32),radius=6,outline=INK,width=3)
        d.ellipse((x+5,y+24,x+27,y+46),fill=RED)
        d.line((x+16,y+11,x+16,y+34),fill=RED,width=4)

# Masthead: a deliberately quiet, print-like identity.
text('THE WORLD LEDGER',(24,15,1000,69),57,serif=True,bold=True)
rule(24,78,1000)
text('Thursday, 3 December 2026',(24,86,650,108),20,bold=True)
text('WORLD NEWS  /  WIB',(734,87,1000,108),18,bold=True)
rule(24,114,1000)

# Three editorial leads, one wide column and two stacked briefs.
tag(1,'D',24,126)
icon('ship',471,130)
text('IRGC claims\nanother tanker\nblast in Hormuz',(24,154,548,315),52,serif=True,bold=True,leading=51)
text('≥15 ships',(24,316,291,365),43,bold=True)
text('−65%',(334,316,548,365),48,bold=True,fill=RED)
text('JMIC: late-Nov attacks',(24,363,315,380),16)
text('UKMTO: traffic vs. prewar',(334,363,548,380),16)
text('No ship named; no independent confirmation.\nUS officials reject claims; CENTCOM says main lanes clear.',(24,385,548,423),17,leading=18)
rule(562,125,562,421)
tag(2,'T',580,126)
icon('lock',964,128)
text('Quantum alert',(580,146,954,192),44,serif=True,bold=True)
text('$50,800',(580,188,810,230),40,bold=True)
text('Bitcoin, separately',(818,199,1000,225),17,bold=True)
text('NSA, CISA, ONCD urge post-quantum migration.\nEight tech firms back shift; no widespread imminent threat.\nBitcoin hits its lowest since August 2024.',(580,234,1000,280),15,leading=15)
rule(580,283,1000)
tag(3,'S',580,292)
icon('thermometer',970,292)
text('First +2°C month',(580,310,970,355),44,serif=True,bold=True)
text('+2.05°C',(580,352,800,398),43,bold=True,fill=RED)
text('November 2026',(811,364,1000,390),18,bold=True)
text('Preliminary Copernicus ERA5 global anomaly.\nOne month, not the long-term Paris threshold.',(580,397,1000,428),15,leading=15)
rule(24,432,1000)

# Schematic equirectangular map. Original hand-drawn continent polygons.
MX,MY,MW,MH=24,442,440,220
# The band has no frame: pins and coastlines share the ivory paper.
def geo(lon,lat): return (MX+(lon+180)/360*MW, MY+(90-lat)/180*MH)
continents=[
[(-168,70),(-135,72),(-116,58),(-100,51),(-82,51),(-62,45),(-80,26),(-98,17),(-111,30),(-126,47),(-151,59)],
[(-81,12),(-63,10),(-46,-5),(-35,-12),(-49,-29),(-68,-55),(-77,-25)],
[(-52,82),(-22,76),(-42,59),(-60,64)],
[(-11,36),(5,57),(24,71),(60,72),(92,77),(137,67),(178,62),(146,43),(130,32),(118,18),(105,2),(79,8),(67,26),(44,12),(32,30),(10,36)],
[(-18,34),(11,36),(34,29),(51,11),(39,-13),(20,-35),(10,-29),(-2,3),(-16,14)],
[(112,-12),(137,-10),(154,-28),(139,-39),(115,-30)],
[(47,-13),(51,-17),(48,-26),(44,-21)],
[(131,33),(142,44),(145,38),(137,31)],
[(96,5),(106,-6),(120,-9),(132,-6),(124,1)],
]
for poly in continents: d.polygon([geo(*p) for p in poly],fill='#d6d9d5')
# Offset labels keep neighbouring pins readable; leaders end at real coordinates.
pins=[(1,56,26,10,7),(4,30.5,50.5,26,-32),(9,34.3,31.5,-21,5),(12,-72,18.5,-5,18),(15,46.7,24.7,-2,40),(27,106.8,-6.2,0,20),(11,116.4,39.9,3,-18),(33,-.1,51.5,-17,-25),(7,-77,38.9,-8,-14),(19,139.7,35.7,32,1)]
for n,lon,lat,dx,dy in pins:
    px,py=geo(lon,lat); cx,cy=px+dx,py+dy
    d.line((px,py,cx,cy),fill=INK,width=2)
    d.ellipse((px-3,py-3,px+3,py+3),fill=RED)
    d.rounded_rectangle((cx-17,cy-15,cx+17,cy+15),radius=5,fill=PAPER,outline=INK,width=2)
    f=font(25,bold=True); w=d.textlength(str(n),font=f)
    text(str(n),(cx-w/2,cy-11,cx+w/2+1,cy+15),25,bold=True)

text('THE DAY, LOCATED',(502,447,1000,468),18,bold=True)
text('Map numbers match the story numbers below.',(502,470,1000,489),16)
d.rectangle((502,495,1000,603),outline=RED,width=2)
text('DATE CHECK',(513,503,990,522),17,bold=True,fill=RED)
text('Every story here happened or was first reported 1–3 December 2026. US/UK sports dated by local time (Thursday night US = Friday morning WIB). Paper date: Thursday 3 December 2026 (WIB).',(513,527,988,598),16,leading=18)
text('P Politics   E Economy   T Technology   O Sport',(502,612,1000,630),16,bold=True)
text('S Science   B Culture   D World',(502,632,1000,650),16,bold=True)
rule(24,666,1000)

# Four-column, row-major Z reading order; all 35 editorial items appear once.
B=[
(4,'D','Kyiv mall hit','4 dead, 20 hospitalised; Reuters, 3 Dec AM.'),
(5,'E','Fed hike expected','Markets price +25bp, 8–9 Dec meeting.'),
(6,'P','Rubio warns NATO','War may widen; Germany rejects shootdowns.'),
(7,'P','AR-15 ban hearing','US Supreme Court ruling due ~June 2027.'),
(8,'T','Huang faces Senate','Nvidia chief admits chip-smuggling mistakes.'),
(9,'D','Gaza force readies','500 to Rafah within 60 days; no US troops.'),
(10,'P','UN vote: 151–8','End Israel’s “illegal presence”, UNGA urges.'),
]
C=[
(11,'D','Kim ends China visit without nuclear clarity'),
(12,'D','Haiti, Salvadoran forces retake base near capital'),
(13,'D','UN seeks $2.8bn for Horn famine relief'),
(14,'P','Democrats seek to block Saudi nuclear deal'),
(15,'D','Riyadh debris injures four; Syrian deaths disputed'),
(16,'P','Trump backs Syria aid; Ankara embassy reopens'),
(17,'P','Six lawmakers leave Bennett, approach Eisenkot instead'),
(18,'P','Hasina delays return until after December 16'),
(19,'D','Japan: Hokkaido hypersonics due on December 11'),
(20,'D','Sudan welcomes UAE exit from the Quartet'),
(21,'D','Cambodia seizes three North Korean cargo ships'),
(22,'D','Appeals court clears Nidal Hasan execution path'),
(23,'D','California floods and mudslides leave one missing'),
(24,'B','Nobel chair Frydnes denied a second term'),
(25,'E','Markets expect December ECB interest rate increase'),
(26,'E','Rupiah record low: BI midpoint Rp18,403/USD'),
(27,'P','MPR names VP candidates; plenary December 11'),
(28,'P','Former police chief Listyo named treason suspect'),
(29,'S','WMO: strongest El Niño extends into 2027'),
(30,'D','Russian attacks kill 14 in Kyiv, Kharkiv'),
(31,'O','Chiefs beat Rams 17–10, ending winning streak'),
(32,'O','Heat 125–121 Wizards; Cavaliers 116–104 Bulls'),
(33,'O','Tottenham 1–1 Fulham; Newcastle beat Man United'),
(34,'T','Canada AI hack steals 125,000 NEXCOL records'),
(35,'B','International Day of Persons with Disabilities observed'),
]
# Compact grid has an abbreviated category glyph, separate from the headline.
CW=248
for i,(n,cat,title,summary) in enumerate(B):
    row,col=divmod(i,4); x=24+col*CW; y=676+row*58
    text(f'{n:02d} {cat}',(x,y,x+43,y+18),15,bold=True,fill=COLORS[cat])
    text(title,(x+47,y,x+239,y+40),20,bold=True,leading=19)
    text(summary,(x,y+40,x+239,y+56),12)
# Eighth slot provides the conflicting Saudi accounts, attributed explicitly.
text('SAUDI: TWO ACCOUNTS',(768,734,1000,752),15,bold=True,fill=COLORS['D'])
text('Syrian officials: Houthi attack.\nMinistry: training accident.',(768,754,1000,789),14,leading=15)
rule(24,793,1000)
for i,(n,cat,title) in enumerate(C):
    row,col=divmod(i,4); x=24+col*CW; y=800+row*30
    text(f'{n:02d}',(x,y,x+22,y+18),15,bold=True)
    d.rectangle((x+25,y+3,x+28,y+12),fill=COLORS[cat])
    text(cat,(x+31,y,x+43,y+18),15,bold=True,fill=COLORS[cat])
    text(title,(x+47,y,x+239,y+29),15,leading=15)
for x in (267,515,763): rule(x,676,x,1007)
rule(24,1015,1000)

STORY_NUMBERS=[1,2,3]+[a[0] for a in B]+[a[0] for a in C]
assert STORY_NUMBERS==list(range(1,36))
assert im.mode=='RGB'
im.save(ROOT/'entry.png',format='PNG',optimize=True,compress_level=9)
for size in (300,256):
    im.resize((size,size),Image.Resampling.LANCZOS).save(ROOT/f'preview-{size}.png',optimize=True)
if __name__=='__main__': print(f'Built {ROOT / "entry.png"}; {len(TEXT_AUDIT)} checked text blocks')
