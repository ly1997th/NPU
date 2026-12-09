from pathlib import Path

p = Path('数值计算实验报告.md')
t = p.read_bytes().decode('utf-8').replace('\r\n', '\n')

# shift old Ch13 -> Ch14 first
t = t.replace('# 13 复现配置', '# 14 复现配置')
t = t.replace('## 13.', '## 14.')
t = t.replace('表 13-', '表 14-')
t = t.replace('第 13 章', '第 14 章')

# shift old Ch12 (conclusions) -> Ch13
t = t.replace('# 12 结论与建议', '# 13 结论与建议')
t = t.replace('## 12.', '## 13.')
t = t.replace('表 12-', '表 13-')
t = t.replace('第 12 章', '第 13 章')

# update 1.5 organization
old_org = ('第11章输出量化到 MX FP8 后的方案精度差距；'
           '第12章结论与建议；第13章给出复现配置')
new_org = ('第11章输出量化到 MX FP8 后的方案精度差距；'
           '第12章输出量化到 BF16 后的方案精度差距；'
           '第13章结论与建议；第14章给出复现配置')
assert old_org in t
t = t.replace(old_org, new_org)

# insert new chapter before conclusions
ch = Path('experiments/ch12_bf16_text.md').read_text(encoding='utf-8').strip() + '\n\n'
anchor = '# 13 结论与建议'
assert anchor in t
t = t.replace(anchor, ch + anchor, 1)

p.write_bytes(t.replace('\n', '\r\n').encode('utf-8'))
print('inserted; lines', t.count('\n') + 1)
