"""从 vela-im 的 cn.txt（拼音->汉字）反推「汉字 -> 拼音首字母」映射。

生成 src/common/scripts/pyinitial.js：
  GROUPS[i] = 所有首字母为 chr(97+i) 的汉字拼接成的字符串
覆盖 CJK 基本区全部汉字（由 cn.txt 决定，可由 extend_dictionary.py 扩充），零外部依赖。
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
CN = os.path.join(HERE, '..', 'src', 'common', 'pinyin', 'dictionary', 'cn.txt')
OUT = os.path.join(HERE, '..', 'src', 'common', 'scripts', 'pyinitial.js')

d = json.load(open(CN, encoding='utf-8'))
chars = d['chars']
groups = [set() for _ in range(26)]
for py, hz in chars.items():
    first = py[0]
    if 'a' <= first <= 'z':
        groups[ord(first) - 97].update(hz)

# 多音字按字母序取首字母会偏错，这里按常见姓氏读音修正（优先级高于 GROUPS）
SURNAME_FIX = {
    '曾': 'z', '单': 's', '查': 'z', '仇': 'q', '解': 'x', '翟': 'z',
    '尉': 'y', '乐': 'y', '过': 'g', '朴': 'p', '繁': 'p', '员': 'y',
    '冼': 'x', '佟': 't', '燕': 'y', '种': 'c', '缪': 'm', '覃': 'q',
    '郗': 'x', '芮': 'r', '乜': 'n', '阚': 'k', '訾': 'z', '逄': 'p',
}

lines = []
lines.append('// 由 tools/gen_pyinitial.py 从 cn.txt 生成，请勿手改')
lines.append('// 覆盖 CJK 基本区 %d 汉字；GROUPS[i] = 首字母 chr(97+i) 的汉字串' % sum(len(s) for s in groups))
lines.append('const FIXED = {')
lines.append('  ' + ', '.join("'%s':'%s'" % (k, v) for k, v in SURNAME_FIX.items()))
lines.append('}')
lines.append('')
lines.append('const GROUPS = [')
for i, s in enumerate(groups):
    text = ''.join(sorted(s))
    lines.append("  '%s',%s" % (text, '  // ' + chr(97 + i)))
lines.append(']')
lines.append('')
lines.append('export function initialOf(ch) {')
lines.append('  if (FIXED[ch]) return FIXED[ch]')
lines.append('  for (let i = 0; i < 26; i++) {')
lines.append('    if (GROUPS[i].indexOf(ch) !== -1) return String.fromCharCode(97 + i)')
lines.append('  }')
lines.append("  return ''")
lines.append('}')
lines.append('')
lines.append('export default { initialOf }')
lines.append('')

os.makedirs(os.path.dirname(OUT), exist_ok=True)
open(OUT, 'w', encoding='utf-8').write('\n'.join(lines))
print('汉字总数:', sum(len(s) for s in groups))
print('分组:', {chr(97+i): len(s) for i, s in enumerate(groups)})
print('写出:', OUT, os.path.getsize(OUT), 'bytes')
