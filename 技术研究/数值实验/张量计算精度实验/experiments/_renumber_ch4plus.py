import re
from pathlib import Path

src = Path('report_stageA.md')
text = src.read_text(encoding='utf-8')
lines = text.split('\n')

i_tail = next(i for i, l in enumerate(lines) if l == '# 4 八方案 Python 参考实现')
prefix, tail = lines[:i_tail], lines[i_tail:]


def map_num(n):
    return n + 1 if 4 <= n <= 12 else n


# headings
for k, l in enumerate(tail):
    m = re.match(r'^(#{1,4})\s+(\d+)((?:\.\d+)*)(.*)$', l)
    if m:
        old = int(m.group(2))
        new = map_num(old)
        tail[k] = f"{m.group(1)} {new}{m.group(3)}{m.group(4)}"

# table / figure labels: 表 8-3 / 图 9-1
pat_tf = re.compile(r'([表图])(\s*)(\d+)-(\d+)')


def tf_repl(m):
    n = int(m.group(3))
    return f"{m.group(1)}{m.group(2)}{map_num(n)}-{m.group(4)}"


for k, l in enumerate(tail):
    tail[k] = pat_tf.sub(tf_repl, l)

# chapter references: 第 8、9 章 -> 第 9、10 章
pat_ch = re.compile(r'第(\s*)(\d+(?:\s*[、,，]\s*\d+)*)(\s*)章')


def ch_repl(m):
    nums = re.findall(r'\d+', m.group(2))
    newnums = [str(map_num(int(x))) for x in nums]
    sep = '、' if '、' in m.group(2) else ('，' if '，' in m.group(2) else (',' if ',' in m.group(2) else ' '))
    return '第' + m.group(1) + sep.join(newnums) + m.group(3) + '章'


for k, l in enumerate(tail):
    tail[k] = pat_ch.sub(ch_repl, l)

Path('report_stageB.md').write_text('\n'.join(prefix + tail), encoding='utf-8')
print('tail starts', i_tail, 'lines', len(prefix + tail))
