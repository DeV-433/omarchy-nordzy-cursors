from pathlib import Path
import sys
import cairo
from PIL import Image
sys.path.insert(0, '/usr/share/omarchy/default/cursors')
import render

shapes = """default pointer grab grabbing text vertical-text crosshair cell move
all-scroll copy alias help context-menu no-drop not-allowed wait progress
zoom-in zoom-out ew-resize ns-resize nwse-resize nesw-resize col-resize row-resize
n-resize ne-resize e-resize se-resize s-resize sw-resize w-resize nw-resize""".splitlines()
tiles = []
for side, theme in enumerate(['nord', 'catppuccin-latte']):
    colors = render.palette(Path('/usr/share/omarchy/themes')/theme)
    frames, _ = render.sources(Path('nordzy'), colors)
    bg = tuple(bytes.fromhex(colors['edge'][1:]))
    for y,row in enumerate(shapes):
        names = row.split()
        for x,name in enumerate(names):
            images = []
            for raw in frames[name][3]:
                pixels = bytearray(render.raster(render.drawing(raw, colors), 56))
                surface = cairo.ImageSurface.create_for_data(pixels, cairo.FORMAT_ARGB32,56,56)
                tile = cairo.ImageSurface(cairo.FORMAT_RGB24,56,56)
                ctx = cairo.Context(tile)
                ctx.set_source_rgb(*(v/255 for v in bg))
                ctx.paint()
                ctx.set_source_surface(surface)
                ctx.paint()
                images.append(Image.frombytes('RGB',(56,56),bytes(tile.get_data()),'raw','BGRX'))
            tiles.append((side*656+20+(9-len(names))*35+x*70,24+y*76,images))
    if side == 0:
        base = Image.new('RGB',(1312,332),bg)
    else:
        base.paste(bg,(656,0,1312,332))
result = []
for frame in range(16):
    image = base.copy()
    for x,y,images in tiles:
        image.paste(images[frame%len(images)],(x,y))
    result.append(image)
result[0].save('preview.gif',save_all=True,append_images=result[1:],loop=0,duration=[60,60,70,60,60]*3+[60])
