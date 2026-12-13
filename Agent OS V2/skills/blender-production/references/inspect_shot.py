"""يقارن إطار SVG بالأصل في نهاية الحركة، دون تشغيل Blender."""
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / 'character-pipeline' / 'references'))
from hinge_asset import sample


def srgb(linear):
    encoded = 12.92 * linear if linear <= .0031308 else 1.055 * linear ** (1 / 2.4) - .055
    return round(255 * encoded)


if __name__ == '__main__':
    pose, indices, rgba = sample(1)
    image = ET.parse(HERE / 'bend-preview.svg').getroot()
    assert (image.get('width'), image.get('height'), image.get('viewBox')) == ('256', '256', '0 0 16 16')
    ns = {'svg': 'http://www.w3.org/2000/svg'}
    group = image.find('svg:g', ns)
    assert rgba[3] == 1 and group.get('fill') == '#' + ''.join(f'{srgb(c):02x}' for c in rgba[:3])
    triangles = group.findall('svg:polygon', ns)
    assert len(triangles) * 3 == len(indices)
    for i, triangle in enumerate(triangles):
        target = [tuple(map(float, p.split(','))) for p in triangle.get('points').split()]
        projected = [(round(8+4*pose[j][0], 5), round(12-4*pose[j][1], 5)) for j in indices[3*i:3*i+3]]
        assert projected == target
    print(f'256x256, 1:1, display sRGB {group.get("fill")}, 4 projected triangles at 1 s; Blender render unverified.')
