#!/usr/bin/env python3
"""Zodiac pixel-art sprite archetypes + attack animation.
Step 1 of the WORST-VISUALIZATION challenge: one animal sprite per zodiac sign.
Hand-authored 16x16 grids. Renders an idle contact sheet (PNG) and a looping
attack GIF. Attack frames are derived (wind-up + lunge + strike burst)."""

from PIL import Image, ImageDraw, ImageFont

S = 16  # grid size

# ---- shared palette ---------------------------------------------------------
PAL = {
    '.': None,            # transparent
    'o': (32, 32, 42),    # outline
    'k': (20, 20, 24),    # eye / dark detail
    'W': (245, 245, 245), # white
    'R': (210, 50, 50),   # strike / mouth red
    'Y': (245, 210, 60),  # burst yellow
}
# per-sprite fills get added below via merge()

def merge(extra):
    p = dict(PAL); p.update(extra); return p

# ---- 16x16 grids ------------------------------------------------------------
# Each animal: (sign, animal, palette, grid, facing)
# facing: 'R' side-facing right (lunge right), 'F' front-facing (pounce up)

ARIES = ("Aries", "Ram", merge({'w':(236,227,207),'h':(160,125,59)}), [
 "................",
 "...ooo....ooo...",
 "..oh.ho..oh.ho..",
 "..oh.ho..oh.ho..",
 "..ohhho..ohhho..",
 "...ohhoooohho...",
 "....owwwwwwo....",
 "...owwwwwwwwo...",
 "...owkwwwwkwo...",
 "...owwwwwwwwo...",
 "...owwwRRwwwo...",
 "...oowwwwwwoo...",
 ".....oooooo.....",
 "......o..o......",
 "................",
 "................",
], 'F')

TAURUS = ("Taurus", "Bull", merge({'b':(90,70,60),'h':(225,225,225)}), [
 "................",
 ".o..........o...",
 "ohho......ohho..",
 ".ohho....ohho...",
 "..obbbbbbbbo....",
 ".obbbbbbbbbbo...",
 ".obbkbbbbkbbo...",
 ".obbbbbbbbbbo...",
 ".obbbbRRbbbbo...",
 "..obbbbbbbbo....",
 "...obbbbbbo.....",
 "..obbbbbbbbo....",
 "..ob.obbo.bo....",
 "..oo.ooooo.o....",
 "..o....o..o.....",
 "................",
], 'F')

GEMINI = ("Gemini", "Twins", merge({'s':(120,180,220),'f':(240,205,170)}), [
 "................",
 "...ooo..ooo.....",
 "..offo..offo....",
 "..ofko..ofko....",   # faces w/ eye
 "..offo..offo....",
 "...oo....oo.....",
 "..ossso.ossso...",
 ".osssso.osssso..",
 ".osssso.osssso..",
 ".ossssoxossso...",   # joined shoulders
 "..ossso.ossso...",
 "..osso..osso....",
 "..oso....oso....",
 "..oo......oo....",
 "................",
 "................",
], 'F')

CANCER = ("Cancer", "Crab", merge({'r':(220,90,70)}), [
 "................",
 "..o..........o..",
 ".oro........oro.",
 "oro.o......o.oro",
 ".oro.o....o.oro.",
 "...orrrrrrrro...",
 "..orrrrrrrrrro..",
 "..orkrrrrrrkro..",
 "..orrrrrrrrrro..",
 "..orrrrRRrrrro..",
 "...orrrrrrrro...",
 "..o.o.o..o.o.o..",
 ".o..o.o..o.o..o.",
 "o...o.o..o.o...o",
 "................",
 "................",
], 'F')

LEO = ("Leo", "Lion", merge({'m':(190,140,60),'f':(225,190,120)}), [
 "................",
 "....ommmmmo.....",
 "...ommmmmmmo....",
 "..ommffffmmmo...",
 "..omffffffmmo...",
 "..omfkffkffmo...",
 "..ommffffffmo...",
 "..ommffRRffmo...",
 "...ommffffmo....",
 "....ommmmmo.....",
 ".....offffo.....",
 "....offffffo....",
 "....of.of.of....",
 "....oo.oo.oo....",
 "................",
 "................",
], 'F')

VIRGO = ("Virgo", "Maiden", merge({'g':(200,170,210),'f':(240,205,170),'h':(120,90,60)}), [
 "................",
 ".....ohhho......",
 "....ohhhhho.....",
 "....offffo......",
 "....ofkfko......",
 "....offffo......",
 ".....offo.......",
 "..o..oggo..o....",   # arms out (wings)
 ".ogo.oggo.ogo...",
 ".oggoogggooggo..",
 "..oggggggggo....",
 "...oggggggo.....",
 "...oggggggo.....",
 "...ogo..ogo.....",
 "...oo....oo.....",
 "................",
], 'F')

LIBRA = ("Libra", "Scales", merge({'g':(210,180,80),'p':(150,150,160)}), [
 "................",
 ".......o........",
 ".......o........",
 "..ooooooooooo...",
 "..o.o.....o.o...",
 "..o.o.....o.o...",
 ".opppo...opppo..",
 ".op.po...op.po..",
 ".oppppo.oppppo..",
 ".op.po...op.po..",
 "..ooo.....ooo...",
 ".......o........",
 ".....ogggo......",
 "....oggggo......",
 "....ooooooo.....",
 "................",
], 'F')

SCORPIO = ("Scorpio", "Scorpion", merge({'s':(110,40,60),'c':(150,60,80)}), [
 "................",
 ".............oo.",
 "...........osso.",
 "..........osRo..",   # stinger
 ".........oso....",
 ".occ....osso....",   # claw + curling tail
 "occco..ossso....",
 ".occosssssso....",   # body
 "occosskssksso...",   # eyes
 ".occosssssso....",
 "occco..ossso....",
 ".o.o.o.o.o.o....",   # legs
 "..o.o.o.o.o.....",
 "................",
 "................",
 "................",
], 'R')

SAGITTARIUS = ("Sagittarius", "Centaur", merge({'b':(150,100,60),'f':(240,205,170),'a':(180,180,190)}), [
 "................",
 ".........aoo....",
 "........a.fo....",   # arrow + head
 ".......a.offo...",
 "......a..ofo....",
 ".aaaaa...ofo....",
 ".....o..ooboo...",   # bow + torso
 "....obbbbbbbo...",
 "...obbbbbbbbbo..",
 "...obbbbbbbbbo..",
 "...obbbbbbbbbo..",
 "...ob.obbo.bo...",
 "...oo.oooo.oo...",
 "...o..o..o..o...",
 "................",
 "................",
], 'R')

CAPRICORN = ("Capricorn", "Sea-goat", merge({'b':(170,160,150),'h':(225,225,225),'t':(70,150,170)}), [
 "................",
 "ohh.............",
 ".ohho...........",
 "..obbbbbo.......",
 ".obbbbbbbo......",
 ".obkbbbbbo......",
 ".obbbbRbbo..ottt",   # tail fin right
 "..obbbbbbottto..",
 "...obbbbbttto...",
 "...obbbbbottto..",
 "..obbbbbbo..ottt",
 "..ob.obbo.......",
 "..oo.oooo.......",
 "..o...o.........",
 "................",
 "................",
], 'R')

AQUARIUS = ("Aquarius", "Water-bearer", merge({'f':(240,205,170),'r':(120,90,60),'u':(90,160,210),'w':(110,180,230)}), [
 "................",
 ".....orro.......",
 "....offffo......",
 "....ofkfko......",
 "....offffo......",
 "...oouruuoo.....",   # body + jug u
 "..or.ouuuo......",
 "..or.ouuuo.w....",   # jug tipping water
 "..or.ouuuo.w....",
 ".....ouuuo.ww...",
 "....orrrro.w....",
 "....or..ro.ww...",
 "....or..ro..w...",
 "....oo..oo..ww..",
 "................",
 "................",
], 'F')

PISCES = ("Pisces", "Fish", merge({'f':(110,170,210),'g':(150,200,230)}), [
 "................",
 "...ooo..........",
 "..offfoo........",
 ".offfffffo...oo.",
 "offkffffffoofgo.",   # fish 1 right + tail
 "offfffffffffgfo.",
 ".offffffffffgo..",
 "..ofRffffffo....",
 "...ooofffffoo...",
 ".....offfffffo..",
 "....offfffffffo.",
 ".oo.offfffffkffo",   # fish 2 lower-left
 "ofgoofffffffffo.",
 ".ofgooofffffffo.",
 "...oo..ooofffo..",
 "..........ooo...",
], 'F')

SPRITES = [ARIES, TAURUS, GEMINI, CANCER, LEO, VIRGO,
           LIBRA, SCORPIO, SAGITTARIUS, CAPRICORN, AQUARIUS, PISCES]

# ---- validate ---------------------------------------------------------------
for sign, animal, pal, grid, face in SPRITES:
    assert len(grid) == S, f"{sign}: {len(grid)} rows"
    for i, row in enumerate(grid):
        assert len(row) == S, f"{sign} row {i}: len {len(row)} -> {row!r}"

# ---- rendering --------------------------------------------------------------
def draw_grid(draw, grid, pal, ox, oy, px, dx=0, dy=0):
    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            c = pal.get(ch)
            if c is None:
                continue
            X = ox + (x + dx) * px
            Y = oy + (y + dy) * px
            draw.rectangle([X, Y, X + px - 1, Y + py_(px)], fill=c)

def py_(px):
    return px - 1

def font(sz):
    for f in ("/System/Library/Fonts/Supplemental/Arial Bold.ttf",
              "/System/Library/Fonts/Helvetica.ttc"):
        try:
            return ImageFont.truetype(f, sz)
        except Exception:
            pass
    return ImageFont.load_default()

PX = 9                       # px per cell
CELL = S * PX                # sprite pixel size
PAD = 14
LABEL = 26
CW = CELL + PAD * 2          # cell width
CH = CELL + PAD + LABEL      # cell height
COLS, ROWS = 4, 3
BG = (26, 26, 38)
GRIDLINE = (44, 44, 60)
FT = font(13)
FT2 = font(10)

def cell_origin(idx):
    r, c = divmod(idx, COLS)
    return c * CW, r * CH

def render_idle():
    W, H = CW * COLS, CH * ROWS
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    for idx, (sign, animal, pal, grid, face) in enumerate(SPRITES):
        ox, oy = cell_origin(idx)
        d.rectangle([ox, oy, ox + CW - 1, oy + CH - 1], outline=GRIDLINE)
        draw_grid(d, grid, pal, ox + PAD, oy + PAD, PX)
        d.text((ox + PAD, oy + CELL + PAD - 2), sign, font=FT, fill=(235, 235, 245))
        tw = d.textlength(animal, font=FT2)
        d.text((ox + CW - PAD - tw, oy + CELL + PAD + 1), animal, font=FT2, fill=(150, 150, 170))
    img.save("zodiac_idle_sheet.png")
    print("wrote zodiac_idle_sheet.png", img.size)

# attack: 4-frame loop -> idle, wind-up(back 1), lunge(fwd 2)+burst, recover
def attack_offsets(face):
    if face == 'R':   # face right
        return [(0, 0, None), (-1, 0, None), (2, -1, 'fwd'), (1, 0, None)]
    else:             # front -> pounce up
        return [(0, 0, None), (1, 1, None), (0, -2, 'up'), (0, -1, None)]

def burst(d, ox, oy, grid, face, kind):
    # yellow/red strike mark near the action edge
    if face == 'R':
        bx = ox + (S - 1) * PX + 4
        by = oy + (S // 2) * PX
    else:
        bx = ox + (S // 2) * PX
        by = oy - 2
    for (dx, dy, c) in [(-3, -3, 'Y'), (3, -3, 'Y'), (-3, 3, 'Y'), (3, 3, 'Y'),
                        (0, -5, 'R'), (0, 5, 'R'), (-5, 0, 'R'), (5, 0, 'R')]:
        col = PAL[c]
        d.line([bx, by, bx + dx, by + dy], fill=col, width=2)

def render_attack_gif():
    W, H = CW * COLS, CH * ROWS
    frames = []
    for fi in range(4):
        img = Image.new("RGB", (W, H), BG)
        d = ImageDraw.Draw(img)
        for idx, (sign, animal, pal, grid, face) in enumerate(SPRITES):
            ox, oy = cell_origin(idx)
            d.rectangle([ox, oy, ox + CW - 1, oy + CH - 1], outline=GRIDLINE)
            dx, dy, kind = attack_offsets(face)[fi]
            draw_grid(d, grid, pal, ox + PAD, oy + PAD, PX, dx, dy)
            if kind:
                burst(d, ox + PAD, oy + PAD, grid, face, kind)
            d.text((ox + PAD, oy + CELL + PAD - 2), sign, font=FT, fill=(235, 235, 245))
        frames.append(img)
    frames[0].save("zodiac_attack.gif", save_all=True, append_images=frames[1:],
                   duration=[260, 110, 150, 160], loop=0, disposal=2)
    print("wrote zodiac_attack.gif", frames[0].size)

render_idle()
render_attack_gif()
