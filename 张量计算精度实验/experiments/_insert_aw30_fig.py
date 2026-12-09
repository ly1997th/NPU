import re
from pathlib import Path

p = Path('report_stageB.md')
lines = p.read_text(encoding='utf-8').split('\n')

start = next(i for i, l in enumerate(lines) if l.startswith('# 10 块间累加方法'))
end = next(i for i, l in enumerate(lines) if l.startswith('# 11 输出量化'))

pat = re.compile(r'图 10-(\d+)')


def repl(m):
    n = int(m.group(1))
    return f'图 10-{n + 1}' if n >= 12 else m.group(0)


for i in range(start, end):
    lines[i] = pat.sub(repl, lines[i])

ins = next(i for i, l in enumerate(lines) if l.startswith('## 10.4 累加器位宽 AW'))

block = '''图 10-12 固定 `aw=30`，把 3.6/3.7（`fpacc`）与 3.8/3.9（`TCacc`）的 P99、ULP p99 对 `pw` 展开。两组都随 `pw` 增大而下降；同一块间方式内，RNE 在低 `pw` 明显低于截断，`pw≥26` 后收敛到同一水平。3.8/3.9 在 `aw=30` 下要求 `pw≤27`，因此曲线到 `pw=27` 截止；块间方式造成的组间差距仍大于块内舍入方式造成的组内差距。

![图 10-12](figures/fig9_pw_aw30_pair.png)

<p align="center"><em>图 10-12 AW=30 时块内舍入方式与 PW 的关系：左合成、右真实；3.6/3.7 为 fpacc，3.8/3.9 为 TCacc。RNE 在低 pw 低于截断，pw≥26 后两组分别收敛；3.8/3.9 受 aw≥pw+3 限制，曲线到 pw=27 截止。</em></p>

'''.split('\n')

lines[ins:ins] = block
p.write_text('\n'.join(lines), encoding='utf-8')
print('inserted at', ins)
