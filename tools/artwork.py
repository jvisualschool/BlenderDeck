"""Build the displayed artwork and matching touch rectangles for a 4x4 keypad."""
from itertools import groupby
from math import cos, sin, radians
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
FONT = "/System/Library/Fonts/AppleSDGothicNeo.ttc"
SCALE = 3
HEADER_OFFSET_X = 3
LAYOUT = [
    ("7", "Top", "axis"), ("8", "Orbit Up", "orbit"),
    ("SHADING", "Viewport", "axis"), ("PLAY", "Play Ani", "tool"),
    ("4", "Orbit Left", "orbit"), ("5", "Projection", "pivot"),
    ("6", "Orbit Right", "orbit"), ("SIDEBAR", "Side Bar", "tool"),
    ("1", "Front", "axis"), ("2", "Orbit Down", "orbit"),
    ("3", "Right", "axis"), ("HOME", "Frame All", "tool"),
    ("0", "Camera", "axis"), ("DIVIDE", "Local View", "tool"),
    ("DECIMAL", "Focus", "tool"), ("RENDER", "Render", "tool"),
]
TONES = {"axis": "#204269", "orbit": "#223347", "pivot": "#355887", "tool": "#25394e"}
INK = "#e7f3ff"
SKY = "#88c8ff"

def rect(i):
    return (8 + 117*(i%4), 49 + 106*(i//4), 113, 102)

def font(size, bold=False):
    return ImageFont.truetype(FONT, size * SCALE, index=6 if bold else 2)

def coords(values):
    return tuple(round(v*SCALE) for v in values)

class Icon:
    def __init__(self, draw, x, y):
        self.d, self.x, self.y = draw, x, y

    def point(self, p):
        return coords((self.x+p[0], self.y+p[1]))

    def stroke(self, points, color=INK, width=2.5):
        self.d.line([self.point(p) for p in points], fill=color, width=round(width*SCALE), joint="curve")

    def fill(self, points, color):
        self.d.polygon([self.point(p) for p in points], fill=color)

    def oval(self, bounds, color=INK, width=2.5, fill=None):
        p = self.point(bounds[:2]) + self.point(bounds[2:])
        self.d.ellipse(p, fill=fill, outline=color, width=round(width*SCALE))

    def cube(self, face=None, r=18):
        top = [(0,-r), (r,-r/2), (0,0), (-r,-r/2)]
        left = [(-r,-r/2), (0,0), (0,r), (-r,r/2)]
        right = [(0,0),(r,-r/2),(r,r/2),(0,r)]
        for name, points in (("top",top),("front",left),("right",right)):
            self.fill(points, "#80c4ff" if name==face else "#294864")
            self.stroke(points+[points[0]], INK, 1.7)

    def brackets(self):
        for sx in (-1,1):
            for sy in (-1,1):
                self.stroke([(sx*19,sy*8),(sx*19,sy*17),(sx*10,sy*17)], SKY, 2.4)

    def orbit(self, angle):
        a=radians(angle)
        def turn(points):
            return [(cos(a)*x-sin(a)*y,sin(a)*x+cos(a)*y) for x,y in points]
        px,py = turn([(0,7)])[0]
        self.oval((px-5,py-5,px+5,py+5),SKY,2)
        self.stroke(turn([(-18,4),(-17,0),(-13,-4),(-7,-7),(0,-8),(17,-8)]))
        self.stroke(turn([(10,-15),(17,-8),(10,-1)]))

    def draw(self, key):
        if key in {"7","1","3"}:
            self.cube({"7":"top","1":"front","3":"right"}[key])
        elif key in {"8","4","6","2"}:
            # Rotate the whole orbital symbol, including its pivot, around the same center.
            self.orbit({"8":-90,"4":180,"6":0,"2":90}[key])
        elif key=="SIDEBAR":
            self.stroke([(-19,-13),(19,-13),(19,13),(-19,13),(-19,-13)],width=2.5)
            self.stroke([(4,-12),(4,12)],SKY,2)
            for y in (-6,0,6):
                self.stroke([(8,y),(15,y)],SKY,1.6)
        elif key=="PLAY":
            self.fill([(-16,-13),(-16,13),(3,0)],SKY)
            self.stroke([(9,-12),(9,12)],width=3)
            self.stroke([(16,-12),(16,12)],width=3)
        elif key=="SHADING":
            # Four swatches in the order shown in Blender's viewport header.
            for cx in (-24, -8, 8, 24):
                self.oval((cx-7,-7,cx+7,7),INK,1.4,SKY if cx == -8 else None)
            self.oval((-27,-7,-21,7),INK,1)
            self.stroke([(-30,0),(-18,0)],width=1)
            self.fill([(8,-5),(8,0),(12,4),(13,1),(13,-2),(11,-4)], SKY)
            self.oval((20,-4,24,0),INK,1,INK)
            self.stroke([(24,4),(28,0)],SKY,1.3)
        elif key=="5":
            self.stroke([(-20,-10),(-3,-10),(-3,10),(-20,10),(-20,-10)])
            self.stroke([(2,-7),(20,-15),(20,15),(2,7),(2,-7)],SKY)
        elif key=="HOME":
            self.brackets()
            self.fill([(-11,-8),(-2,-8),(-2,2),(-11,2)],INK)
            self.fill([(2,0),(11,0),(11,9),(2,9)],INK)
        elif key=="0":
            self.stroke([(-19,-10),(-11,-10),(-8,-15),(5,-15),(8,-10),(18,-10),(18,13),(-19,13),(-19,-10)])
            self.oval((-8,-7,7,8),SKY)
        elif key=="DIVIDE":
            self.oval((-20,-19,20,20),SKY,1.8)
            self.cube(r=11)
        elif key=="DECIMAL":
            self.brackets()
            self.oval((-5,-5,5,5),INK,2.2,INK)
        elif key=="RENDER":
            self.brackets()
            self.oval((-11,-11,11,11),SKY,2.3)
            self.oval((-6,-6,6,6),INK,1.6)
            self.oval((-4,-5,-1,-2),INK,1,INK)

def make_artwork():
    image = Image.new("RGB", (480*SCALE,480*SCALE), "#101722")
    d = ImageDraw.Draw(image)
    logo = Image.open(ROOT/"tools"/"blender-symbol.png").convert("RGBA")
    logo.thumbnail(coords((32,28)), Image.Resampling.LANCZOS)
    image.paste(logo, (24*SCALE-logo.width//2, 23*SCALE-logo.height//2), logo)
    d.text(coords((43,23)),"Blender Deck",font=font(24,True),fill="#edf3fc",anchor="lm")
    d.text(coords((434,23)),"USB",font=font(15,True),fill="#b1c2d6",anchor="mm")
    d.ellipse(coords((456,19,464,27)),fill="#596577")
    header = image
    image = Image.new("RGB",header.size,"#101722")
    image.paste(header,(HEADER_OFFSET_X*SCALE,0))
    d = ImageDraw.Draw(image)
    for i,(key,label,tone) in enumerate(LAYOUT):
        x,y,w,h = rect(i)
        cx = x+w//2
        d.rounded_rectangle(coords((x,y,x+w-1,y+h-1)), radius=9*SCALE, fill=TONES[tone])
        Icon(d,cx,y+36).draw(key)
        d.text(coords((cx,y+77)),label,font=font(19,True),fill=INK,anchor="mm")
    return image.resize((480,480),Image.Resampling.LANCZOS)


def make_home():
    image=Image.new("RGB",(480*SCALE,480*SCALE),"#101722")
    logo=Image.open(ROOT/"tools"/"blender-symbol.png").convert("RGBA")
    logo=logo.crop(logo.getbbox())
    width=208*SCALE
    logo=logo.resize((width,round(width*logo.height/logo.width)),Image.Resampling.LANCZOS)
    image.paste(logo,(240*SCALE-logo.width//2,207*SCALE-logo.height//2),logo)
    ImageDraw.Draw(image).text(coords((240,326)),"Blender Deck ver1.0",font=font(31,True),
                               fill="#edf3fc",anchor="mm")
    return image.resize((480,480),Image.Resampling.LANCZOS)


def encoded_image(image):
    # Framebuffer memory is always in the native panel orientation.
    panel_image = image.transpose(Image.Transpose.ROTATE_270)
    pixels = panel_image.get_flattened_data() if hasattr(panel_image,"get_flattened_data") else panel_image.getdata()
    words = []
    for color,group in groupby((r>>3)<<11 | (g>>2)<<5 | (b>>3) for r,g,b in pixels):
        count = sum(1 for _ in group)
        while count:
            n = min(count,65535)
            words.append(f"{n},0x{color:04x}")
            count -= n
    return [",".join(words[i:i+10])+"," for i in range(0,len(words),10)]

def main():
    image = make_artwork()
    image.save(ROOT/"패드 배치.png")
    header = ["// Generated by tools/artwork.py", "#pragma once",
              f"static constexpr int headerOffsetX = {HEADER_OFFSET_X};",
              "static constexpr int usbDotX = 460 + headerOffsetX;",
              "struct Key { const char *name; int x, y, w, h; uint16_t fill; };", "static const Key keys[] = {"]
    for i,(key,_,tone) in enumerate(LAYOUT):
        x,y,w,h = rect(i)
        r,g,b = bytes.fromhex(TONES[tone][1:])
        fill = (r>>3)<<11 | (g>>2)<<5 | (b>>3)
        header.append(f'    {{"{key}", {x}, {y}, {w}, {h}, 0x{fill:04x}}},')
    header.extend(["};","static const uint16_t artwork[] = {"])
    header.extend(encoded_image(image))
    home=make_home()
    home.save(ROOT/"blender-home.png")
    header.extend(["};","static const uint16_t homeArtwork[] = {"])
    header.extend(encoded_image(home))
    (ROOT/"Viewpad"/"artwork.h").write_text("\n".join(header)+"\n};\n")

if __name__ == "__main__":
    main()
