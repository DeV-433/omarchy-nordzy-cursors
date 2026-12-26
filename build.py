"""Convert installed Nordzy Hyprcursor 2.5.0 into Omarchy cursor templates."""
from pathlib import Path
import math
import re
import sys
import xml.etree.ElementTree as ET
from zipfile import ZipFile

from fontTools.misc.transform import Transform
from fontTools.pens.transformPen import TransformPen
from fontTools.svgLib.path import parse_path
from fontTools.pens.recordingPen import RecordingPen

sys.path.insert(0, '/usr/share/omarchy/default/cursors')
import render

source = Path('/usr/share/icons/Nordzy-hyprcursors/hyprcursors')
dest = Path('nordzy')
names = {'default':'left_ptr', 'pointer':'pointing_hand', 'grab':'openhand',
         'grabbing':'closedhand', 'alias':'link', 'no-drop':'dnd-no-drop'}
commands = dict(moveTo='M', lineTo='L', curveTo='C', qCurveTo='Q', closePath='Z', endPath='')
colors = {'#2e3440':'body', '#d8dee9':'edge', '#eceff4':'edge', '#bf616a':'accent',
          '#8fbcbb':'accent', '#5e81ac':'accent', '#d08770':'accent', '#a3be8c':'accent'}


def geometry(data, transform):
    pen = RecordingPen()
    parse_path(data, TransformPen(pen, transform))
    return ''.join(commands[op] + ' '.join(f'{round(v, 2):g}' for p in pts for v in p)
                   for op, pts in pen.value)


def paint(value):
    if value == 'none':
        return value
    role = 'edge' if value.startswith('url(') else colors[value]
    return '{{ ' + role + ' }}'


def convert(raw, name, angle):
    svg = ET.fromstring(raw)
    assert svg.get('viewBox') == '0 0 24 24'
    out = ET.Element('svg', xmlns='http://www.w3.org/2000/svg', viewBox='0 0 24 24')
    for path in svg.findall('path'):
        # Animation exports contain copies of the spinner outside the viewport.
        if path.get('transform'):
            assert name in ('wait', 'progress') and path.get('d').startswith('M33.184 497.13')
            continue
        style = dict(pair.split(':', 1) for pair in path.get('style').split(';') if pair)
        transform = Transform()
        if style['fill'] == '#8fbcbb':
            x, y = (11.5, 11.5) if name == 'wait' else (18.206, 17.13)
            transform = transform.translate(x, y).rotate(angle).translate(-x, -y)
        attrs = dict(d=geometry(path.get('d'), transform), fill=paint(style['fill']))
        if style.get('stroke', 'none') != 'none':
            attrs['stroke'] = paint(style['stroke'])
            width = float(style.get('stroke-width', 1))
            attrs['stroke-width'] = f'{max(1,round(width*2)/2):g}'
        if style['fill'] == '#8fbcbb':
            # Separate the moving arc even when accent equals foreground.
            ET.SubElement(out, 'path', {**attrs, 'stroke':paint('#d8dee9'), 'stroke-width':'1'})
        ET.SubElement(out, 'path', attrs)
    ET.indent(out)
    return ET.tostring(out) + b'\n'


dest.mkdir(exist_ok=True)
metadata = []
for shape in render.ALIASES:
    with ZipFile(source / (names.get(shape, shape) + '.hlc')) as archive:
        meta = archive.read('meta.hl').decode()
        values = [round(24 * float(re.search(f'hotspot_{axis} = (.*)', meta)[1])) for axis in 'xy']
        frames = re.findall(r'define_size = 0, ([^,\n]+)(?:, (\d+))?', meta)
        if len(frames) > 1:
            values.extend([int(frames[0][1]),len(frames)])
        metadata.append(f'{shape} = {values}')
        for i,(filename,_) in enumerate(frames):
            suffix = f'-{i}' if len(frames)>1 else ''
            # Rotate frame zero's visible arc, keeping the pointer and ring stationary.
            raw = convert(archive.read(frames[0][0]), shape, math.tau*i/len(frames))
            (dest / f'{shape}{suffix}.svg.tpl').write_bytes(raw)
(dest / 'cursors.toml').write_text('\n'.join(metadata)+'\n')
render.sources(dest, render.palette(render.CURRENT/'theme'))
