"""Check the complete set with the installed Omarchy renderer."""
from pathlib import Path
import struct
import sys

sys.path.insert(0, '/usr/share/omarchy/default/cursors')
import render

folder = Path('nordzy')
themes = [render.CURRENT / 'theme', *sorted(Path('/usr/share/omarchy/themes').glob('*/'))]
for theme in themes:
    colors = render.palette(theme)
    frames, _ = render.sources(folder, colors)
    assert frames.keys() == render.ALIASES.keys()
    for name, (x, y, delay, images) in frames.items():
        count = 16 if name in ('wait', 'progress') else 1
        assert len(images) == count
        if count > 1:
            assert delay == 62
        data = render.encode(x, y, delay, images, colors)
        assert data[:4] == b'Xcur'
        assert struct.unpack_from('<I', data, 12)[0] == len(render.SIZES) * count
        for i, size in enumerate(render.SIZES):
            pixels = set()
            for j in range(count):
                offset = 16 + 12 * (i * count + j)
                kind, nominal, pos = struct.unpack_from('<3I', data, offset)
                assert nominal == size and kind == 0xfffd0002
                assert struct.unpack_from('<5I', data, pos+16) == (
                    size, size, round(x*size/24), round(y*size/24), delay)
                pixels.add(bytes(data[pos+36:pos+36+4*size*size]))
            assert len(pixels) == count, (theme, name, size)
print(f'Passed {len(themes)} palettes, {len(frames)} shapes, sizes {render.SIZES}')
