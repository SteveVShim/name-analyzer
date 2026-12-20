"""扩充拼音单字表，补齐 GB2312 之外的 CJK 基本区汉字。

背景：上游 vela-im 的 cn.txt 只收录 GB2312 的 6763 字，导致「垚」这类
GBK/CJK 基本区汉字打不出来。本脚本用 pypinyin 的拼音字典补齐，并且：

  * 保留原有字串顺序（上游按使用频率排过，常用字优先出现在候选栏）
  * 新字按 Unicode 码点顺序追加到对应音节末尾
  * 只往 **已有音节** 追加，不新增音节 -> syllableSet / 分词逻辑完全不变
  * 多音字会追加到它所有已知读音对应的音节（原本多音字也是多表并存）
  * 幂等：重复执行不会重复追加

依赖：pip install pypinyin
拼音数据来自 pypinyin / pinyin-data（MIT），见 NOTICE。

用法：python tools/extend_dictionary.py
"""
import json
import os

from pypinyin.constants import PINYIN_DICT
from pypinyin.contrib.tone_convert import to_normal

HERE = os.path.dirname(os.path.abspath(__file__))
CN = os.path.join(HERE, '..', 'src', 'common', 'pinyin', 'dictionary', 'cn.txt')

d = json.load(open(CN, encoding='utf-8'))
chars = d['chars']
syllables = set(d['syllables'])
before = {k: len(v) for k, v in chars.items()}
known = set(''.join(chars.values()))

added = 0
for cp in sorted(PINYIN_DICT):
    if not (0x4E00 <= cp <= 0x9FA5):   # 仅 CJK 基本区，排除扩展 B 区及符号
        continue
    ch = chr(cp)
    if ch in known:
        continue
    readings = PINYIN_DICT[cp].split(',')
    hit = False
    for raw in readings:
        syl = to_normal(raw)
        if syl in chars and ch not in chars[syl]:
            chars[syl] += ch
            hit = True
    if hit:
        known.add(ch)
        added += 1

json.dump(d, open(CN, 'w', encoding='utf-8'), ensure_ascii=False,
          separators=(',', ':'))
print('音节数:', len(chars), '(未新增)')
print('新增汉字:', added)
print('字表总条目:', sum(len(v) for v in chars.values()),
      '去重汉字:', len(set(''.join(chars.values()))))
print('cn.txt 大小:', os.path.getsize(CN), 'bytes')
for syl in ('yi', 'yao', 'lv'):
    v = chars.get(syl, '')
    print('  %-4s %d 字 (原 %d)' % (syl, len(v), before.get(syl, 0)),
          '怡@%s' % (v.find('怡') + 1 or '-') if '怡' in v else '',
          '垚@%s' % (v.find('垚') + 1 or '-') if '垚' in v else '')
