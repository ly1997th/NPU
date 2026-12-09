import re
from pathlib import Path

S = {
    '3.2': '精确/定点', '3.3': 'RNE/定点', '3.4': '截断/定点',
    '3.5': '精确/浮点', '3.6': 'RNE/浮点', '3.7': '截断/浮点',
    '3.8': 'RNE/补码', '3.9': '截断/补码',
}
TOKEN = re.compile(r'(?<![\w.])3\.([2-9])(?![\d.eE%×倍.])')
CFG = re.compile(r'(?<![\w.])3\.([2-9])_pw(\d+)(?:_aw(\d+))?(?![\d.])')
CFG_AW = re.compile(r'(?<![\w.])3\.([2-9])_aw(\d+)(?![\d.])')

COMPOUND = [
    ('3.2/3.3/3.4/3.5', '精确/定点、RNE/定点、截断/定点、精确/浮点'),
    ('3.6/3.7/3.8/3.9', 'RNE/浮点、截断/浮点、RNE/补码、截断/补码'),
    ('3.2–3.7', '精确/定点–截断/浮点'),
    ('3.2–3.5', '精确/定点–精确/浮点'),
    ('3.2–3.4', '精确/定点–截断/定点'),
    ('3.6–3.9', 'RNE/浮点–截断/补码'),
    ('3.3/3.4', 'RNE/定点、截断/定点'),
    ('3.6/3.7', 'RNE/浮点、截断/浮点'),
    ('3.8/3.9', 'RNE/补码、截断/补码'),
    ('3.2/3.5', '精确/定点、精确/浮点'),
]


def token_shorten(text):
    return TOKEN.sub(lambda m: S['3.' + m.group(1)], text)


def list_shorten(text):
    text = text.replace('3.3（窗口 RNE）/ 3.4（截断）', 'RNE/定点 / 截断/定点')
    text = text.replace('3.6（RNE）/ 3.7（截断）', 'RNE/浮点 / 截断/浮点')
    text = text.replace('3.8（窗口 RNE + `TCacc`）/ 3.9', 'RNE/补码 / 截断/补码')
    text = text.replace('3.4 / 3.9（截断）', '截断/定点 / 截断/补码')
    return token_shorten(text)


def config_shorten(text):
    def f(m):
        args = []
        if m.group(2):
            args.append('pw' + m.group(2))
        if m.group(3):
            args.append('aw' + m.group(3))
        return S['3.' + m.group(1)] + ('(' + ','.join(args) + ')' if args else '')

    text = CFG.sub(f, text)
    text = CFG_AW.sub(lambda m: S['3.' + m.group(1)] + '(aw' + m.group(2) + ')', text)
    return token_shorten(text)


def header_shorten(text):
    text = text.replace('L2 3.8/3.2', 'L2 RNE/补码 ÷ 精确/定点')
    text = text.replace('3.3 / 3.2', 'RNE/定点 ÷ 精确/定点')
    text = text.replace('3.4 / 3.2', '截断/定点 ÷ 精确/定点')
    text = text.replace('3.8 / 3.6', 'RNE/补码 ÷ RNE/浮点')
    text = text.replace('3.9 / 3.7', '截断/补码 ÷ 截断/浮点')
    return token_shorten(text)


def caption_shorten(text):
    for a, b in COMPOUND:
        text = text.replace(a, b)
    return token_shorten(text)


def split_cells(line):
    parts = line.split('|')
    if parts and parts[0].strip() == '':
        parts = parts[1:]
    if parts and parts[-1].strip() == '':
        parts = parts[:-1]
    return parts


def join_cells(cells):
    return '| ' + ' | '.join(c.strip() for c in cells) + ' |'


p = Path('report_stageB.md')
lines = p.read_text(encoding='utf-8').split('\n')

# ---- tables ----
i = 0
while i < len(lines):
    if not lines[i].startswith('|'):
        i += 1
        continue
    j = i
    while j < len(lines) and lines[j].startswith('|'):
        j += 1
    block = lines[i:j]
    hdr = [c.strip() for c in split_cells(block[0])]
    data = [split_cells(l) for l in block[2:]]
    scheme_cols = [k for k, h in enumerate(hdr)
                   if h in ('方案', '编号', '配置', '比较', '适用方案', '推荐')]
    if '场景' in hdr and any(re.match(r'3\.[2-9]\b', c.strip()) for r in data for c in r[:1]):
        scheme_cols.append(hdr.index('场景'))
    if '测试' in hdr and any(re.match(r'3\.[2-9]\b', c.strip()) for r in data for c in r[:1]):
        scheme_cols.append(hdr.index('测试'))
    # table 5-9: keep the ID column but rename it
    id_col = None
    if '方案' in hdr and '第 3、4 章' in hdr:
        id_col = hdr.index('第 3、4 章')
        hdr[id_col] = '编号'
        block[0] = join_cells(hdr)
        scheme_cols = [k for k in scheme_cols if k != id_col]

    has_scheme = any(TOKEN.search(c) for c in hdr) or bool(scheme_cols)
    if not has_scheme:
        i = j
        continue

    # header row
    block[0] = join_cells([header_shorten(c) for c in hdr])

    # data rows
    for r in range(2, len(block)):
        cells = split_cells(block[r])
        for k in scheme_cols:
            if k >= len(cells):
                continue
            h = hdr[k]
            if h in ('配置', '比较'):
                cells[k] = config_shorten(cells[k])
            elif h in ('推荐', '适用方案'):
                cells[k] = list_shorten(cells[k])
            elif h in ('场景', '测试'):
                cells[k] = caption_shorten(cells[k])
            else:
                cells[k] = token_shorten(cells[k])
        if cells and re.fullmatch(r'3\.[2-9]', cells[0].strip()):
            cells[0] = token_shorten(cells[0])
        for k in range(len(cells)):
            if k not in scheme_cols and k != id_col and TOKEN.search(cells[k]):
                cells[k] = caption_shorten(cells[k])
        block[r] = join_cells(cells)

    lines[i:j] = block
    i = j

# ---- captions ----
for k, l in enumerate(lines):
    if l.startswith('**表') or l.startswith('<p align="center"><em>图'):
        lines[k] = caption_shorten(l)

p.write_text('\n'.join(lines), encoding='utf-8')
print('done')
