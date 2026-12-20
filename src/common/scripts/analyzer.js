import { initialOf } from './pyinitial.js'

// 五个指数的名称（顺序即显示顺序）
export const LABELS = ['傻逼指数', '糖分指数', '乐子指数', '扎啤指数', '神人指数']

// 后门：缩写命中时跳过计算，五项全部 100，并弹出这句话
export const BACKDOOR = ['wjx', 'hyj']
export const BACKDOOR_MSG = '口区，唐死我了'

/**
 * 姓名 -> 首字母缩写
 *  - 英文字母：直接取（统一小写）
 *  - 汉字：查 GB2312 首字母表取拼音首字母
 *  - 空格/标点/其它：忽略
 * 例：'你好' -> 'nh'，'吴建鑫' -> 'wjx'，'Wang Xiaoming' -> 'wx'
 */
export function initials(name) {
  const str = String(name || '')

  // 纯英文且带空格 => 按单词取首字母（'Wang Xiaoming' -> 'wx'）
  let hasSpace = str.indexOf(' ') !== -1
  let allLatin = true
  for (let k = 0; k < str.length; k++) {
    const code = str.charCodeAt(k)
    const isLetter = (code >= 65 && code <= 90) || (code >= 97 && code <= 122)
    if (!isLetter && code !== 32) { allLatin = false; break }
  }
  if (hasSpace && allLatin) {
    let ab = ''
    const parts = str.split(' ')
    for (let j = 0; j < parts.length; j++) {
      if (parts[j]) ab += parts[j].charAt(0).toLowerCase()
    }
    return ab
  }

  let out = ''
  for (let i = 0; i < str.length; i++) {
    const c = str.charAt(i)
    const lower = c.toLowerCase()
    if (lower >= 'a' && lower <= 'z') {
      out += lower
    } else {
      const py = initialOf(c)
      if (py) out += py
    }
  }
  return out
}

// A=1, B=2, C=3, D=4 ... Z=26
export function letterValues(abbr) {
  const v = []
  for (let i = 0; i < abbr.length; i++) v.push(abbr.charCodeAt(i) - 96)
  return v
}

function clamp100(x) {
  const n = Math.round(x)
  return n < 0 ? 0 : (n > 100 ? 100 : n)
}

// ---------- 五个互不相同的计算函数 ----------
// 入参统一为 (v, S, n)：v=字母值数组，S=值之和，n=字母个数

// 1) 傻逼指数：线性同余（质数模散列）
function fShabi(v, S, n) {
  return (S * 7 + 13) % 101
}

// 2) 糖分指数：三角周期函数（在 1~99 间平滑摆动）
function fTangfen(v, S, n) {
  return Math.round(50 + 49 * Math.sin(S * 0.7 + n))
}

// 3) 乐子指数：乘积散列（逐项取模防溢出）
function fLezi(v, S, n) {
  let p = 1
  for (let i = 0; i < n; i++) p = (p * (v[i] + i + 1)) % 997
  return ((p * 31 + S) % 97) + 3
}

// 4) 扎啤指数：指数饱和曲线（和越大越接近 100，永不超过）
function fZapi(v, S, n) {
  return Math.round(100 * (1 - Math.exp(-S / 60)))
}

// 5) 神人指数：位异或混合（最大值参与扰动）
function fShenren(v, S, n) {
  let m = 0
  for (let i = 0; i < n; i++) if (v[i] > m) m = v[i]
  const x = (S ^ (m * 17)) >>> 0
  return ((x * 13 + n * 29) % 101)
}

const FUNCS = [fShabi, fTangfen, fLezi, fZapi, fShenren]

/**
 * 主入口：返回 { abbr, values, sum, scores, backdoor, message }
 * backdoor=true 时 scores 直接全 100，不调用任何计算函数。
 */
export function analyse(name) {
  const abbr = initials(name)
  const v = letterValues(abbr)
  const n = v.length
  let S = 0
  for (let i = 0; i < n; i++) S += v[i]

  if (BACKDOOR.indexOf(abbr) !== -1) {
    return {
      abbr: abbr, values: v, sum: S,
      backdoor: true, message: BACKDOOR_MSG,
      scores: [100, 100, 100, 100, 100]
    }
  }

  if (n === 0) {
    return { abbr: abbr, values: v, sum: S, backdoor: false, message: '', scores: [0, 0, 0, 0, 0] }
  }

  const scores = []
  for (let i = 0; i < FUNCS.length; i++) scores.push(clamp100(FUNCS[i](v, S, n)))
  return { abbr: abbr, values: v, sum: S, backdoor: false, message: '', scores: scores }
}

export default { analyse, initials, letterValues, LABELS, BACKDOOR, BACKDOOR_MSG }
