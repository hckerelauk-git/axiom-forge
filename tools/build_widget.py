#!/usr/bin/env python3
"""Build the inline WorkBuddy gallery widget from cloud-produced Axiom artifacts."""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / 'results'


def local_url(p: pathlib.Path) -> str:
    return 'local-file://local/' + str(p).replace('\\', '/').replace(':', ':', 1)


def gh_url(name: str) -> str:
    return f'https://raw.githubusercontent.com/hckerelauk-git/axiom-forge/main/results/{name}'


def build():
    manifest = json.loads((OUT / 'manifest.json').read_text(encoding='utf-8'))
    tier = json.loads((OUT / 'tier_report.json').read_text(encoding='utf-8'))
    butterfly = {}
    for tag in ('butterfly_1e-4', 'butterfly_1e-5'):
        p = OUT / f'{tag}.json'
        if p.exists():
            butterfly[tag] = json.loads(p.read_text(encoding='utf-8'))

    galleries = {
        'box_0': ('黑曜黄金圣殿', 'Mandelbox 有符号距离场 · 软阴影 + 环境光遮蔽 + 菲涅尔金属反射', '1100×700'),
        'box_1': ('星云水晶神殿', '介质色散与折射路径追踪 · 多次反弹采样', '1100×700'),
        'box_2': ('无尽折叠回廊', '高迭代分形折叠 + 深景透视 · 8 倍空间重复', '1100×700'),
        'box_3': ('霜银大教堂', '低最小半径折叠 · 冰蓝虹彩高光', '1100×700'),
        'mandel_0': ('海马谷超深分形', 'Mandelbrot 平滑逃逸 + 轨道陷阱着色', '1100×700'),
        'mandel_1': ('十倍边缘微雕', '深度放大 166,667 倍 · 2,400 次逃逸迭代', '1100×700'),
        'mandel_2': ('象谷星云螺旋', '螺旋枝晶结构 · 距离场浮雕光影', '1100×700'),
        'mag_0': ('磁力摆混沌相图 · 相位 I', '三磁极牛顿盆地边界 · 微小初值差异决定命运', '900×560'),
        'mag_1': ('磁力摆混沌相图 · 相位 II', '旋转磁极后的分形吸引域重构', '900×560'),
        'mag_2': ('磁力摆混沌相图 · 相位 III', '高能量边界处的混沌丝状纠缠', '900×560'),
    }
    items = []
    for key, (title, desc, size) in galleries.items():
        if key not in manifest.get('images', {}):
            continue
        png_name = key + '.png'
        lp = OUT / png_name
        ms = manifest['images'][key].get('ms', None)
        items.append({
            'key': key, 'title': title, 'desc': desc, 'size': size,
            'src': local_url(lp), 'gh': gh_url(png_name), 'ms': ms
        })

    orbit = []
    for i in range(8):
        lp = OUT / f'orbit_{i}.png'
        if lp.exists():
            orbit.append({'src': local_url(lp), 'gh': gh_url(f'orbit_{i}.png')})

    payload = {
        'galleries': items,
        'orbit': orbit,
        'butterfly': butterfly,
        'tiers': tier,
    }
    data_json = json.dumps(payload, ensure_ascii=False, separators=(',', ':'))

    template = (ROOT / 'tools' / 'widget_template.html').read_text(encoding='utf-8')
    widget = template.replace('__DATA_JSON__', data_json)
    dest = ROOT / 'out' / 'widget.html'
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(widget, encoding='utf-8')
    print(f'Wrote {dest} ({len(widget)} bytes, {len(items)} stills, {len(orbit)} orbit frames)')


if __name__ == '__main__':
    build()
