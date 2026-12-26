"""Convert installed Nordzy Hyprcursor 2.5.0 into Omarchy cursor templates."""
from pathlib import Path
import math
import re
import sys
import xml.etree.ElementTree as ET
from zipfile import ZipFile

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


def geometry(data):
    pen = RecordingPen()
    parse_path(data, pen)
    return ''.join(commands[op] + ' '.join(f'{round(v, 2):g}' for p in pts for v in p)
                   for op, pts in pen.value)


def paint(value):
    if value == 'none':
        return value
    role = 'edge' if value.startswith('url(') else colors[value]
    return '{{ ' + role + ' }}'


def path(svg, d, fill='none', stroke=None, width=1):
    attrs = {'d': d, 'fill': fill}
    if stroke:
        attrs.update({'stroke': stroke, 'stroke-width': str(width)})
    ET.SubElement(svg, 'path', attrs)


body, edge, accent = '{{ body }}', '{{ edge }}', '{{ accent }}'


def arrow(svg):
    # Keep one silhouette and tip across all pointer states.
    path(svg, 'M3 2V16L10 21L12.5 12.5Z', body, edge, 2)
    path(svg, 'M3 2V16L10 21L12.5 12.5Z', body)
    path(svg, 'M3 13.58L8.17 16.16L10.65 10.67L12.5 12.5L10 21L3 16Z', accent)


def arc(x, y, radius, start, sweep):
    """Cubic segments of at most a quarter turn, rounded for Omarchy."""
    count = math.ceil(sweep / (math.pi/2))
    step = sweep / count
    k = 4/3 * math.tan(step/4)

    def point(a, tangent=0):
        u = x + radius * (math.cos(a) - tangent*math.sin(a))
        v = y + radius * (math.sin(a) + tangent*math.cos(a))
        return f'{round(u,2):g} {round(v,2):g}'

    d = 'M' + point(start)
    for i in range(count):
        a = start + step*i
        d += f'C{point(a,k)} {point(a+step,-k)} {point(a+step)}'
    return d


def spinner(svg, small, angle):
    x, y, r, width = (18,17,3.5,2) if small else (11.5,11.5,7,3)
    ring = arc(x,y,r,0,math.tau) + 'Z'
    path(svg, ring, 'none', edge, width+2)
    path(svg, ring, 'none', body, width)
    # Round caps with a full pixel of separation even on monochrome palettes.
    segment = arc(x,y,r,angle,math.pi/2)
    path(svg, segment, 'none', edge, width+2)
    path(svg, segment, 'none', accent, width)


def badge(svg, name):
    if name == 'alias':
        chain = ('M17 18L17 17Q17 14 20 14Q22 14 22 16Q22 19 19 19'
                 'M19 18L19 19Q19 22 16 22Q14 22 14 20Q14 17 17 17'
                 'M16.5 19.5L19.5 16.5')
        path(svg, chain, 'none', edge, 3.5)
        path(svg, chain, 'none', accent, 1.5)
        return
    path(svg, arc(18.5,18.5,5.5,0,math.tau)+'Z', edge)
    path(svg, arc(18.5,18.5,4.5,0,math.tau)+'Z', accent)
    if name == 'copy':
        path(svg, 'M18 16H19V18H21V19H19V21H18V19H16V18H18Z', edge)
    elif name == 'help':
        path(svg, 'M17 16.8C17 14.9 20.2 14.9 20.2 16.8Q20.2 17.7 19.2 18.2Q18.5 18.6 18.5 19',
             'none', edge, 1.5)
        path(svg, 'M18 21H19V22H18Z', edge)
    else:
        path(svg, 'M16 16H21V17H16ZM16 18H21V19H16ZM16 20H21V21H16Z', edge)


def convert(raw, name, angle):
    svg = ET.Element('svg', xmlns='http://www.w3.org/2000/svg', viewBox='0 0 24 24')
    badges = {'copy','alias','context-menu','help'}
    if name in badges or name in ('default','progress'):
        arrow(svg)
        if name in badges:
            badge(svg, name)
        elif name == 'progress':
            spinner(svg, True, angle)
    elif name == 'wait':
        spinner(svg, False, angle)
    elif name in ('text','vertical-text','crosshair'):
        lines = {'text':'M9.5 5.5H13.5M11.5 5.5V17.5M9.5 17.5H13.5',
                 'vertical-text':'M5.5 9.5V13.5M5.5 11.5H17.5M17.5 9.5V13.5',
                 'crosshair':'M4.5 11.5H18.5M11.5 4.5V18.5'}[name]
        path(svg, lines, 'none', edge, 3)
        path(svg, lines, 'none', body, 1)
    else:
        original = ET.fromstring(raw)
        assert original.get('viewBox') == '0 0 24 24'
        for node in original.findall('path'):
            assert not node.get('transform')
            style = dict(pair.split(':',1) for pair in node.get('style').split(';') if pair)
            stroke = style.get('stroke','none')
            width = max(1,round(float(style.get('stroke-width','1').removesuffix('px'))*2)/2)
            path(svg, geometry(node.get('d')), paint(style['fill']),
                 paint(stroke) if stroke != 'none' else None, f'{width:g}')
    ET.indent(svg)
    return ET.tostring(svg) + b'\n'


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
            raw = convert(archive.read(filename), shape, math.tau*i/len(frames))
            (dest / f'{shape}{suffix}.svg.tpl').write_bytes(raw)
(dest / 'cursors.toml').write_text('\n'.join(metadata)+'\n')
render.sources(dest, render.palette(render.CURRENT/'theme'))
