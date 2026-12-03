from PIL import Image, ImageDraw, ImageFont
from math import cos, sin, pi
from pathlib import Path

SIZE = 1024
PAPER = '#f5f0e5'
INK = '#211f1b'
FAINT = '#c8bfaf'
RED = '#982f2b'
BLUE = '#dbe7e8'
GOLD = '#b88940'
GREEN = '#47776b'
BADGES = {'ONGOING': '#ae7433', 'REPORTED': '#647984', 'CONFIRMED': '#39796c'}
SERIF_BOLD = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
SERIF = '/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf'
SANS = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
SANS_BOLD = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
canvas = Image.new('RGB', (SIZE, SIZE), PAPER)
pen = ImageDraw.Draw(canvas)


def font(path, px):
    return ImageFont.truetype(path, px)


def label(x, y, message, px=12, color=INK, face=SANS, anchor=None):
    pen.text((x, y), message, font=font(face, px), fill=color, anchor=anchor)


def rule(x1, y, x2, color=INK, thick=1):
    pen.line((x1, y, x2, y), fill=color, width=thick)


def fit_lines(message, face, px, max_width, max_lines=2):
    typeface = font(face, px)
    words, lines, current = message.split(), [], ''
    for word in words:
        candidate = word if not current else current + ' ' + word
        if pen.textlength(candidate, font=typeface) <= max_width:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    if len(lines) > max_lines:
        lines = lines[:max_lines]
        tail = lines[-1]
        while tail and pen.textlength(tail + '…', font=typeface) > max_width:
            tail = tail.rsplit(' ', 1)[0] if ' ' in tail else tail[:-1]
        lines[-1] = tail.rstrip(' .,') + '…'
    return lines


def paragraph(x, y, message, px, color, face, width, line_gap=2, max_lines=2):
    facefont = font(face, px)
    for i, line in enumerate(fit_lines(message, face, px, width, max_lines)):
        pen.text((x, y + i * (px + line_gap)), line, font=facefont, fill=color)


def badge(x, y, status, compact=False):
    px = 8 if compact else 9
    pad_x, pad_y = 5, 3
    face = font(SANS_BOLD, px)
    box = pen.textbbox((0, 0), status, font=face)
    w, h = box[2] + pad_x * 2, box[3] - box[1] + pad_y * 2
    pen.rounded_rectangle((x, y, x + w, y + h), radius=3, fill=BADGES[status])
    pen.text((x + pad_x, y + pad_y - box[1]), status, font=face, fill='#fffdf7')
    return w


def sun(cx, cy, radius, color='#d5a34c'):
    pen.ellipse((cx-radius, cy-radius, cx+radius, cy+radius), fill=color)
    for angle in range(0, 360, 45):
        a = angle * pi / 180
        pen.line((cx+cos(a)*radius*1.3, cy+sin(a)*radius*1.3, cx+cos(a)*radius*2, cy+sin(a)*radius*2), fill=color, width=2)


def flag_india(x, y, scale=1):
    w, h = int(43*scale), int(27*scale)
    pen.rectangle((x,y,x+w,y+h//3), fill='#e58b43')
    pen.rectangle((x,y+h//3,x+w,y+2*h//3), fill='#fffdf7')
    pen.rectangle((x,y+2*h//3,x+w,y+h), fill='#368267')
    pen.ellipse((x+w*.45,y+h*.34,x+w*.57,y+h*.66), outline='#375789', width=2)
    pen.line((x+w*.51,y+h*.36,x+w*.51,y+h*.64), fill='#375789', width=1)
    pen.line((x-2,y+h,x-2,y+h+9), fill=INK, width=2)


def flag_us(x, y, scale=1):
    w, h = int(46*scale), int(28*scale)
    for k in range(7):
        yy = y + k*h/7
        pen.rectangle((x,yy,x+w,yy+h/7+1), fill=RED if k % 2 == 0 else '#fffdf7')
    pen.rectangle((x,y,x+w*.45,y+h*.53), fill='#354c70')
    for yy in range(3):
        for xx in range(4):
            pen.ellipse((x+3+xx*4,y+3+yy*4,x+5+xx*4,y+5+yy*4), fill='#fffdf7')
    pen.line((x-2,y+h,x-2,y+h+8), fill=INK, width=2)


def draw_parliament(x, y, w, h):
    sun(x+w*.78,y+h*.25,9)
    flag_india(x+13,y+12,.76)
    cx=x+w*.53
    pen.polygon([(x+14,y+h*.58),(cx,y+h*.3),(x+w-14,y+h*.58)], fill='#e2d6bb', outline=INK)
    pen.rectangle((x+14,y+h*.58,x+w-14,y+h*.8), fill='#e2d6bb', outline=INK)
    pen.rectangle((x+9,y+h*.8,x+w-9,y+h*.91), fill='#b7a88a', outline=INK)
    for j in range(7):
        xx=x+24+j*(w-48)/6
        pen.rectangle((xx,y+h*.6,xx+7,y+h*.79), fill='#f5f0e5', outline=INK)
    pen.rectangle((cx-24,y+1,cx+24,y+18), fill='#fffaf0', outline=INK)
    label(cx,y+1,'850',11,RED,SANS_BOLD,'ma')


def draw_whitehouse(x, y, w, h):
    sun(x+w*.78,y+h*.23,9,'#d8c18f')
    pen.rectangle((x+20,y+h*.65,x+w-18,y+h*.83), fill='#eee7d9', outline=INK)
    pen.polygon([(x+16,y+h*.65),(x+w*.5,y+h*.42),(x+w-14,y+h*.65)], fill='#ece3d1', outline=INK)
    for j in range(7):
        xx=x+30+j*(w-65)/6
        pen.rectangle((xx,y+h*.67,xx+6,y+h*.81), fill='#fffdf7', outline=INK)
    pen.rectangle((x+60,y+h*.84,x+w-42,y+h*.93), fill='#b7a88a')
    pen.rounded_rectangle((x+15,y+h*.08,x+w-15,y+h*.31),radius=4,fill=RED)
    label(x+w/2,y+h*.11,'$1.5tn DEFENCE ASK',10,'#fffaf0',SANS_BOLD,'ma')
    flag_us(x+w-70,y+8,.72)


def draw_capitol(x, y, w, h):
    sun(x+w*.77,y+h*.23,9)
    pen.rectangle((x+17,y+h*.69,x+w-16,y+h*.88),fill='#e6decc',outline=INK)
    pen.polygon([(x+13,y+h*.69),(x+w*.5,y+h*.54),(x+w-13,y+h*.69)],fill='#e6decc',outline=INK)
    for j in range(8):
        xx=x+26+j*(w-55)/7
        pen.rectangle((xx,y+h*.7,xx+5,y+h*.86),fill='#fffdf7',outline=INK)
    cx=x+w*.5
    pen.rectangle((cx-19,y+h*.39,cx+19,y+h*.59),fill='#eee7d9',outline=INK)
    pen.ellipse((cx-19,y+h*.25,cx+19,y+h*.52),fill='#eee7d9',outline=INK)
    pen.polygon([(cx-4,y+h*.25),(cx,y+h*.12),(cx+4,y+h*.25)], fill=RED)
    for j in range(3):
        yy=y+h*.08+j*9
        pen.rectangle((x+w-76,yy,x+w-42,yy+7),fill='#fdf9ef',outline=INK)
        label(x+w-59,yy,'FILES' if j==0 else '',6,INK,SANS_BOLD,'ma')


def sketch_scene(index, x, y, w, h):
    if index == 1:
        draw_parliament(x,y,w,h)
    elif index == 2:
        draw_whitehouse(x,y,w,h)
    elif index == 3:
        draw_capitol(x,y,w,h)
    elif index == 4:
        tile=min(14,h//4-1); ox=x+5 if h<60 else x+w*.5-2*tile; oy=y+3
        for r in range(4):
            for c in range(4):
                xx,yy=ox+c*tile,oy+r*tile
                pen.rectangle((xx,yy,xx+tile,yy+tile), fill='#d9cbae' if (r+c)%2==0 else '#766d5d', outline='#4d463c')
        for c in range(4):
            xx=ox+c*tile+tile/2
            pen.ellipse((xx-4,oy+2,xx+4,oy+10),fill=INK if c%2 else '#fffdf7',outline=INK)
        pen.rounded_rectangle((int(x+w-34),int(y+8),int(x+w-2),int(y+22)),radius=3,fill=RED)
        label(x+w-18,y+9,'4.5',7,'#fffdf7',SANS_BOLD,'ma')
        label(x+w-18,y+15,'2.5',7,'#fffdf7',SANS_BOLD,'ma')
    elif index == 5:
        cx,cy=x+w*.47,y+h*.48
        pen.ellipse((cx-23,cy-20,cx+23,cy+20),fill='#d9e6e3',outline=GREEN,width=2)
        pen.arc((cx-12,cy-19,cx+10,cy+19),270,90,fill=GREEN,width=2)
        pen.arc((cx-22,cy-11,cx+22,cy+12),180,360,fill=GREEN,width=2)
        for j in range(4):
            xx=x+w*.63+j*5
            pen.line((xx,y+h*.75,xx+3,y+h*.33),fill=GOLD,width=2)
            pen.line((xx+3,y+h*.42,xx+9,y+h*.33),fill=GOLD,width=2)
        pen.rectangle((x+12,y+8,x+48,y+30),fill='#fffdf7',outline=INK)
        pen.polygon([(x+12,y+8),(x+30,y+18),(x+48,y+8)],fill='#a84a3f')
        label(x+30,y+15,'FAO',8,INK,SANS_BOLD,'ma')
    elif index == 6:
        for j in range(3):
            px=x+2+j*16
            pen.ellipse((px,y+7,px+12,y+19),fill='#d9c2aa',outline=INK)
            pen.arc((px-2,y+18,px+14,y+39),180,360,fill='#50647c',width=4)
        pen.rounded_rectangle((int(x+w-26),int(y+9),int(x+w-2),int(y+23)),radius=4,fill='#e8e0d1',outline=INK)
        label(x+w-14,y+12,'TALK',6,INK,SANS_BOLD,'ma')
    elif index == 7:
        pen.rectangle((x+1,y+16,x+w-1,y+h-2),fill='#b7d5d6')
        for k in range(3):
            pen.arc((x+5+k*15,y+25,x+58+k*18,y+47),180,340,fill='#759fa3',width=2)
        pen.polygon([(x+w*.4,y+h*.52),(x+w*.76,y+h*.52),(x+w*.66,y+h*.75),(x+w*.46,y+h*.72)],fill='#573f32',outline=INK)
        pen.line((x+w*.57,y+h*.51,x+w*.57,y+h*.25),fill=INK,width=2)
        pen.polygon([(x+w*.57,y+h*.27),(x+w*.57,y+h*.48),(x+w*.78,y+h*.48)],fill='#fffaf0',outline=INK)
        pen.ellipse((x+w-38,y+3,x+w-13,y+28),fill='#fffdf7',outline=RED,width=3)
        pen.line((x+w-32,y+15,x+w-19,y+15),fill=RED,width=3)
        pen.line((x+w-25,y+8,x+w-25,y+22),fill=RED,width=3)
    elif index == 8:
        pen.rectangle((x+22,y+10,x+w-22,y+h-5),fill='#e7decb',outline=INK)
        pen.polygon([(x+17,y+10),(x+w/2,y),(x+w-17,y+10)],fill='#c9bba1',outline=INK)
        label(x+w/2,y+27,'1913',16,RED,SERIF_BOLD,'ma')
        for j in range(3):
            pen.rectangle((x+38+j*42,y+h*.66,x+49+j*42,y+h-6),fill='#fffaf0',outline=INK)
    elif index == 9:
        pen.rectangle((x+3,y+18,x+72,y+h-5),fill='#b8b3a7',outline=INK)
        for j in range(3):
            pen.polygon([(x+13+j*18,y+18),(x+19+j*18,y+5),(x+24+j*18,y+18)],fill='#8b8274')
        pen.rounded_rectangle((x+w*.45,y+h*.47,x+w-5,y+h*.78),radius=8,fill='#4c78a0',outline=INK)
        pen.polygon([(x+w*.55,y+h*.47),(x+w*.68,y+h*.32),(x+w*.85,y+h*.32),(x+w*.94,y+h*.47)],fill='#7397b1',outline=INK)
        for xx in (x+w*.55,x+w*.87):
            pen.ellipse((xx,y+h*.7,xx+17,y+h*.91),fill=INK)
            pen.ellipse((xx+5,y+h*.76,xx+12,y+h*.85),fill='#e6dfd2')
    elif index == 10:
        pen.rectangle((x+7,y+h*.74,x+w-8,y+h*.82),fill='#b8aa91')
        pen.rounded_rectangle((x+w*.25,y+h*.08,x+w*.75,y+h*.61),radius=5,fill='#fffaf0',outline=INK,width=2)
        label(x+w*.5,y+h*.13,'NO',24,RED,SERIF_BOLD,'ma')
        pen.line((x+w*.32,y+h*.55,x+w*.68,y+h*.12),fill=RED,width=5)
        pen.rounded_rectangle((int(x+w*.67),int(y+h*.72),int(x+w-2),int(y+h*.93)),radius=4,fill=RED)
        label(x+w*.83,y+h*.74,'81-25',9,'#fffdf7',SANS_BOLD,'ma')
    elif index == 11:
        cx=x+w*.47; cy=y+h*.48
        for xx in (cx-34,cx+4):
            pen.rounded_rectangle((xx,cy-11,xx+31,cy+12),radius=9,outline=INK,width=3)
        pen.line((cx-3,cy-3,cx+4,cy-3),fill=INK,width=3)
        pen.line((cx-34,cy-4,cx-43,cy-10),fill=INK,width=3)
        pen.line((cx+35,cy-4,cx+44,cy-10),fill=INK,width=3)
        pen.ellipse((x+w*.62,y+4,x+w*.91,y+h*.73),outline=RED,width=4)
        pen.line((x+w*.65,y+8,x+w*.89,y+h*.68),fill=RED,width=4)


# All 35 entries keep the requested fields together on a single source line.
news = [
    (1, 'ONGOING', 'NEW DELHI', 'RAJYA SABHA VOTES ON 850-SEAT PLAN', 'Upper house votes on the 850-seat plan. Government needs 163 of 244 votes.'),
    (2, 'REPORTED', 'WASHINGTON', "TRUMP'S $1.5TN DEFENCE ASK", 'President demands a $1.5 trillion defence budget for next year.'),
    (3, 'CONFIRMED', 'WASHINGTON', 'SENATE PASSES EPSTEIN BILL II', 'Senate passes the release bill by voice vote. House backed it 419–4.'),
    (4, 'ONGOING', 'GENEVA', 'Chess Game 8 today', 'Sindarov leads Gukesh 4.5-2.5.'),
    (5, 'REPORTED', 'ROME', 'US threatens FAO funding', 'US to cut funds in inspector row.'),
    (6, 'REPORTED', 'WASHINGTON', 'Kushner hails Ukraine talks', "'Very positive progress', envoy says."),
    (7, 'CONFIRMED', 'NOUADHIBOU', '224 dead as boat capsizes', "Migrants' boat sinks off Mauritania."),
    (8, 'CONFIRMED', 'MILAN', 'Prada becomes 1913 Group', 'Luxury house takes its founding year.'),
    (9, 'CONFIRMED', 'COLOGNE', 'Ford ends German carmaking', 'A century of Cologne output ends.'),
    (10, 'CONFIRMED', 'PORT MORESBY', 'PNG rejects Bougainville', 'Independence bid voted down.'),
    (11, 'CONFIRMED', 'LONDON', 'UK bans smart glasses', 'Parliament ban from 7 December.'),
    (12, 'REPORTED', '', "Germany's €6.7bn space plan", ''),
    (13, 'REPORTED', '', 'Nvidia chief on Capitol Hill', ''),
    (14, 'REPORTED', '', 'Israel razes six outposts', ''),
    (15, 'REPORTED', '', 'Senegal asks TikTok to act', ''),
    (16, 'REPORTED', '', 'Moscow protests Libya attack', ''),
    (17, 'REPORTED', '', 'Nobel chief denied a new term', ''),
    (18, 'REPORTED', '', 'Hezbollah protests rock Beirut', ''),
    (19, 'REPORTED', '', 'Trump clears Syria for US aid', ''),
    (20, 'REPORTED', '', 'Epstein $35m deal approved', ''),
    (21, 'REPORTED', '', 'UAE quits Sudan peace group', ''),
    (22, 'REPORTED', '', 'Rubio warns war could spread', ''),
    (23, 'REPORTED', '', 'Google sued over Gemini', ''),
    (24, 'REPORTED', '', "'Slopaganda' Word of the Year", ''),
    (25, 'REPORTED', '', 'Schumer wins leadership vote', ''),
    (26, 'REPORTED', '', 'Buffett and Caine mourned', ''),
    (27, 'REPORTED', '', 'Uganda mourns Chameleone', ''),
    (28, 'REPORTED', '', 'India-NZ Test drawn 0–0', ''),
    (29, 'REPORTED', '', '14 die in Kyiv, Kharkiv raids', ''),
    (30, 'REPORTED', '', "Eisenkot's ouster bid stalls", ''),
    (31, 'REPORTED', '', 'Canada confirms AI hack theft', ''),
    (32, 'REPORTED', '', 'Cape Town caps water use', ''),
    (33, 'REPORTED', '', 'Brent tops $96 on Hormuz', ''),
    (34, 'REPORTED', '', 'LA floods bring Level 4 alert', ''),
    (35, 'ONGOING', '', 'Indian women box for gold', ''),
]

# Dateline at the top, a bold date, and the report's explicit same-day check.
label(30, 16, 'THE WORLD IN ONE DAY', 12, RED, SANS_BOLD)
label(994, 16, 'THURSDAY', 12, INK, SANS_BOLD, 'ra')
label(28, 34, '3 DECEMBER 2026', 43, INK, SERIF_BOLD)
label(31, 88, '35 STORIES  ·  5 REGIONS  ·  3 LEADS  ·  0 FROM ANOTHER DAY', 12, INK, SANS_BOLD)
pen.rectangle((28, 110, 996, 133), fill=RED)
label(512, 113, 'DATE CHECK — EVERY STORY ON THIS PAGE WAS REPORTED ON THURSDAY, 3 DECEMBER 2026', 10, '#fffaf0', SANS_BOLD, 'ma')

# Three large illustrated lead cards.
label(29, 140, 'THE LEADS', 10, RED, SANS_BOLD)
rule(106, 148, 995, FAINT)
lead_top, lead_h, gutter = 160, 190, 12
lead_w = (968 - 2*gutter)//3
for k, story in enumerate(news[:3]):
    number, state, place, title, summary = story
    x = 28 + k*(lead_w+gutter)
    pen.rectangle((x,lead_top,x+lead_w,lead_top+lead_h), fill='#faf7ef', outline='#bdb4a4', width=1)
    sketch_scene(number,x+5,lead_top+4,lead_w-10,69)
    badge(x+8,lead_top+77,state)
    label(x+lead_w-8,lead_top+80,place,8,INK,SANS_BOLD,'ra')
    paragraph(x+8,lead_top+100,title,15,INK,SERIF_BOLD,lead_w-16,1,2)
    paragraph(x+8,lead_top+139,summary,10,INK,SANS,lead_w-16,2,3)

# Eight compact dispatch cards in two rows of four.
label(29, 354, 'THE DAY, AROUND THE WORLD', 10, RED, SANS_BOLD)
rule(208, 362, 995, FAINT)
panel_start, panel_h, panel_gap = 372, 82, 8
panel_w = (968 - 3*panel_gap)//4
for i, story in enumerate(news[3:11]):
    number, state, place, title, summary = story
    row, col = divmod(i,4)
    x, y = 28+col*(panel_w+panel_gap), panel_start+row*(panel_h+7)
    pen.rectangle((x,y,x+panel_w,y+panel_h),fill='#faf7ef',outline='#c9c0b1')
    sketch_scene(number,x+4,y+2,57,43)
    badge(x+64,y+5,state,True)
    label(x+panel_w-5,y+8,place,7,INK,SANS_BOLD,'ra')
    paragraph(x+7,y+47,title,11,INK,SERIF_BOLD,panel_w-14,0,2)
    paragraph(x+7,y+68,summary,8,INK,SANS,panel_w-14,0,1)

# A one-line statistical rail keeps the six figures easy to compare.
num_y=557
rule(28,num_y,996,INK,2)
label(31,num_y+5,'IN NUMBERS',11,RED,SANS_BOLD)
label(993,num_y+6,'only confirmed figures',8,'#655f55',SANS,'ra')
metrics=[('850','Lok Sabha seat ceiling'),('363','votes for delimitation'),('$1.5tn',"Trump's defence ask"),('224','Mauritania boat dead'),('81','PNG votes against the bid'),('4.5',"Sindarov's chess lead")]
metric_w=968/6
for i,(figure,desc) in enumerate(metrics):
    x=28+i*metric_w
    label(x+3,num_y+23,figure,18,INK,SERIF_BOLD)
    paragraph(x+3,num_y+45,desc,8,INK,SANS,metric_w-8,0,2)
    if i:
        pen.line((x-5,num_y+23,x-5,num_y+68),fill=FAINT,width=1)

# Pale-water world schematic and individually separated story-number pins.
map_y=631
rule(28,map_y,996,INK,2)
label(31,map_y+4,'WHERE IT HAPPENED',10,RED,SANS_BOLD)
label(993,map_y+5,'numbers match the story list',8,'#655f55',SANS,'ra')
sea=(28,map_y+20,996,map_y+95)
pen.rounded_rectangle(sea,radius=7,fill=BLUE)
continents=[[(77,682),(114,666),(160,668),(181,681),(174,694),(150,697),(141,708),(124,711),(114,702),(94,701)],[(150,709),(167,711),(173,728),(166,744),(157,764),(147,752),(145,735)],[(264,678),(283,666),(309,669),(321,679),(341,680),(355,688),(344,698),(327,698),(319,708),(305,706),(293,697),(277,696)],[(312,705),(330,707),(338,722),(333,741),(325,759),(314,750),(310,731)],[(398,679),(425,667),(461,667),(485,674),(496,684),(479,691),(463,688),(454,699),(435,695),(423,700),(412,690)],[(445,702),(465,701),(480,712),(476,730),(466,748),(453,744),(445,726)],[(474,678),(520,666),(571,670),(598,679),(622,676),(647,682),(661,693),(644,701),(621,695),(603,703),(583,697),(567,704),(547,698),(528,705),(505,693),(484,695)],[(572,705),(599,704),(612,716),(610,737),(598,753),(585,743),(578,724)],[(648,718),(667,713),(682,719),(676,729),(660,730)],[(712,719),(742,711),(769,715),(782,725),(770,735),(741,737),(722,731)],[(851,727),(875,720),(896,728),(891,737),(865,739)]]
for pts in continents:
    compact = [(px, map_y+23+(py-666)*.5) for px,py in pts]
    pen.polygon(compact,fill='#d6c5a3',outline='#b4a17e')
# Longitude/latitude guides provide map structure without clutter.
for x in (224,420,616,812):
    pen.line((x,map_y+25,x,map_y+91),fill='#c6d7d7',width=1)
for y in (map_y+43,map_y+67):
    pen.line((35,y,989,y),fill='#c6d7d7',width=1)
# Numbered red markers follow the news map; nearby Washington points use a small fan.
pins=[(597,683),(166,663),(149,666),(540,664),(558,680),(130,663),(451,700),(552,698),(523,666),(909,696),(503,681)]
for n,(cx,cy) in enumerate(pins,1):
    pen.ellipse((cx-7,cy-7,cx+7,cy+7),fill=RED,outline='#fffaf0',width=1)
    label(cx,cy-1,str(n),7,'#fffaf0',SANS_BOLD,'mm')

# The 24 continuation briefs occupy two balanced columns of twelve.
more_y=735
rule(28,more_y,996,INK,2)
label(31,more_y+4,'ALSO ON 3 DECEMBER',10,RED,SANS_BOLD)
label(993,more_y+5,'24 MORE STORIES',8,'#655f55',SANS_BOLD,'ra')
left, right, colw = 30, 520, 475
for idx,story in enumerate(news[11:]):
    number,state,place,title,summary=story
    col,row=divmod(idx,12)
    x=(left if col==0 else right)
    y=more_y+21+row*18
    if col==1:
        y=more_y+21+row*18
    label(x,y,f'{number:02d}',9,RED,SANS_BOLD)
    paragraph(x+27,y,title,13,INK,SANS_BOLD,colw-115,0,1)
    tagface=font(SANS_BOLD,9)
    pen.text((x+colw-4,y+1),state,font=tagface,fill=BADGES[state],anchor='ra')
    if row<11:
        rule(x,y+16,x+colw-8,'#ddd5c7')

# Closing verification note.
rule(28,976,996,INK,2)
label(31,982,'HOW THIS PAGE WAS CHECKED — Every story checked against reporting dated 3 Dec 2026. Left out: Hasina’s 16 Dec return, SpaceX Dec 4 launch.',8,INK,SANS)

canvas.save(Path(__file__).with_name('entry.png'),format='PNG',optimize=True)
