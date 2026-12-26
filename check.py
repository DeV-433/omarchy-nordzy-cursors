from pathlib import Path
import sys
import cairo
sys.path.insert(0, '/usr/share/omarchy/default/cursors')
import render

sheet = cairo.ImageSurface(cairo.FORMAT_ARGB32, 9*64, 8*64)
ctx = cairo.Context(sheet)
for row, theme in enumerate([render.CURRENT/'theme',Path('/usr/share/omarchy/themes/catppuccin-latte')]):
    colors = render.palette(theme)
    print(colors)
    frames, key = render.sources(Path('nordzy'), colors)
    assert frames.keys() == render.ALIASES.keys()
    for i,(name,(x,y,delay,images)) in enumerate(frames.items()):
        try:
            data = render.encode(x,y,delay,images,colors)
            assert len(set(render.raster(render.drawing(raw,colors),24) for raw in images)) == len(images)
        except Exception:
            print(name)
            raise
        px = bytearray(render.raster(render.drawing(images[0],colors),64))
        surface = cairo.ImageSurface.create_for_data(px,cairo.FORMAT_ARGB32,64,64)
        ctx.save()
        ctx.translate(i%9*64,(row*4+i//9)*64)
        ctx.set_source_rgb(*(v/255 for v in bytes.fromhex(colors['edge'][1:])))
        ctx.rectangle(0,0,64,64)
        ctx.fill()
        ctx.set_source_surface(surface)
        ctx.paint()
        ctx.restore()
sheet.write_to_png('check.png')
