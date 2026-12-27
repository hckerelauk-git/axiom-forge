#!/usr/bin/env python3
"""Build the inline WorkBuddy widget HTML from verified Axiom artifacts in public_results/."""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
PUB = ROOT / 'public_results'
OUT = ROOT / 'out'

LOCAL_DIR = 'D:/67/axiom-forge/public_results'
GH_BASE = 'https://raw.githubusercontent.com/hckerelauk-git/axiom-forge/main/public_results'


def make_item(key, title, desc, size):
    meta_file = PUB / f'{key}.json'
    ms = None
    if meta_file.exists():
        try:
            ms = json.loads(meta_file.read_text(encoding='utf-8')).get('ms')
        except Exception:
            pass
    return {
        'key': key, 'title': title, 'desc': desc, 'size': size,
        'src': f'local-file://local/{LOCAL_DIR}/{key}.png',
        'gh': f'{GH_BASE}/{key}.png', 'ms': ms
    }


def main():
    galleries = [
        make_item('box_0', '金铜色 Mandelbox 雕塑', 'Mandelbox 距离估计 · 金属反射、软阴影与光遮蔽', '1200×760'),
        make_item('box_1', '紫晶色 Mandelbox 雕塑', 'Mandelbox 距离估计 · 冷色调材质与多次反射', '1200×760'),
        make_item('box_2', '正面视角 Mandelbox', 'Mandelbox 距离估计 · 正面折叠嵌套结构', '1200×760'),
        make_item('box_3', '翡翠色 Mandelbox 雕塑', 'Mandelbox 距离估计 · 侧向视角与绿色材质', '1200×760'),
        make_item('mandel_0', '曼德博集合 · 海马谷附近', '平滑逃逸时间着色与轨道陷阱光晕', '1200×760'),
        make_item('mandel_1', '曼德博集合 · 深部边界放大', '深度放大 166,667 倍 · 2,400 次迭代上限', '1200×760'),
        make_item('mandel_2', '曼德博集合 · 象谷枝晶', '螺旋枝晶区域 · 平滑色带渲染', '1200×760'),
        make_item('mag_0', '磁力摆吸引域 · 角度 0.00', '三个磁极吸引下的摆运动归宿分布', '900×560'),
        make_item('mag_1', '磁力摆吸引域 · 角度 0.35', '磁极旋转后的吸引域分布', '900×560'),
        make_item('mag_2', '磁力摆吸引域 · 角度 0.70', '进一步旋转后的吸引域分布', '900×560'),
    ]
    # Only include images that exist on disk
    galleries = [g for g in galleries if (PUB / f"{g['key']}.png").exists()]

    orbit = []
    for i in range(8):
        p = PUB / f'orbit_{i}.png'
        if p.exists():
            item = make_item(f'orbit_{i}', f'圣殿 360° · 视角 {i+1}', '纯 Axiom 路径追踪旋转帧', '800×500')
            orbit.append(item)

    butterfly = {}
    for tag in ('butterfly_1e-4', 'butterfly_1e-5', 'butterfly_1e-6'):
        p = PUB / f'{tag}.json'
        if p.exists():
            butterfly[tag] = json.loads(p.read_text(encoding='utf-8'))

    tiers = {}
    tf = PUB / 'tier_report.json'
    if tf.exists():
        tiers = json.loads(tf.read_text(encoding='utf-8'))

    payload = {
        'galleries': galleries,
        'orbit': orbit,
        'butterfly': butterfly,
        'butterfly_poster': {
            'src': f'local-file://local/{LOCAL_DIR}/butterfly_poster_1e-4.png',
            'gh': f'{GH_BASE}/butterfly_poster_1e-4.png',
        },
        'tiers': tiers,
        'pr_url': 'https://github.com/terr1es/ACVM/pull/1',
    }
    data_json = json.dumps(payload, ensure_ascii=False, separators=(',', ':'))
    template = (ROOT / 'tools' / 'widget_template.html').read_text(encoding='utf-8')
    widget = template.replace('__DATA_JSON__', data_json)
    OUT.mkdir(exist_ok=True)
    dest = OUT / 'widget.html'
    dest.write_text(widget, encoding='utf-8')
    print(f'Wrote {dest}: {len(widget)} chars, {len(galleries)} stills, {len(orbit)} orbit frames, {len(butterfly)} butterfly datasets.')


if __name__ == '__main__':
    main()
