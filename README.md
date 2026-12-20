# 姓名分析器 · Name Analyzer

一个跑在 **REDMI Watch 5 eSIM（Vela 快应用）** 上的娱乐小工具：输入姓名，看一段 5 秒进度条，然后得到五个「指数」。

开发 / 测试：SteveVShim

![图标预览](icon_preview.png)

> ⚠️ **这是朋友间闹着玩的项目，不是姓名学、不是统计学、不是任何形式的测评。**
> 五个指数由确定性的散列/周期函数算出，只跟姓名的首字母缩写有关，不含任何真实数据、人格判断或科学依据。
> 界面含粗俗词标签与针对特定缩写的彩蛋，请勿当真、勿用于评价或调侃真人，也勿在正式场合展示。

---

## 功能

- 主页输入框 + 自绘横滑大按键键盘（中文拼音选字 / `EN` 直接打字母缩写）
- 拼音候选栏可**横向滑动**查看更多单字；词库覆盖 CJK 基本区 20886 个汉字（含「垚」等 GB2312 之外的字）
- 点「开始分析」后进度条用真实时间匀速跑满 **5.0 秒**（约 30ms 一帧）
- 展示五项指数，每项带彩色进度条和数值
- 右上角「菜单」→ 开发者信息页
- 结果页点输入框可直接换名字，无需退出重进
- 全离线：不需要网络权限，拼音词库随包内置

五项指数：`傻逼指数` / `糖分指数` / `乐子指数` / `扎啤指数` / `神人指数`

## 直接安装

`dist/com.nameanalyzer.watch.debug.1.1.0.rpk` 是已构建好的调试包（约 332 KB），通过 AstroBox 蓝牙推送到手表安装即可。这是 **debug 签名包**，仅供自用与调试；要正式发布需自行签名。历史版本见 [Releases](https://github.com/SteveVShim/name-analyzer/releases)。

适配：`designWidth 432` 的圆形表盘，`deviceTypeList: ["watch"]`，`minAPILevel: 1`。在其它 Vela 手表上可能需要调整布局尺寸。

## 从源码构建

```bash
npm install
npx aiot build --devtool=inline-source-map
```

产物在 `dist/`。`aiot-toolkit` 是构建期唯一依赖。若国内安装慢，`.npmrc` 里配了 npmmirror 镜像，删掉该行即回退官方源。

词库与首字母映射都是脚本生成的，改完需分别重跑（后者依赖前者）：

```bash
pip install pypinyin
python tools/extend_dictionary.py   # 补齐 CJK 基本区汉字（幂等）
python tools/gen_pyinitial.py       # 重新生成汉字→首字母映射
```

## 算法（明牌）

1. **姓名 → 首字母缩写**：英文字母直接取小写；汉字查首字母表取拼音首字母；空格标点忽略。纯英文带空格时按单词取首字母。
   - `你好` → `nh`，`吴建鑫` → `wjx`，`Wang Xiaoming` → `wx`
2. **缩写 → 数值**：`A=1, B=2, C=3 … Z=26`，得到数组 `v`、和 `S`、长度 `n`。
3. **五个互不相同的函数**（统一入参 `v, S, n`，结果 clamp 到 0~100）：

| 指数 | 形式 | 公式 |
|---|---|---|
| 傻逼指数 | 线性同余 | `(S*7 + 13) % 101` |
| 糖分指数 | 三角周期 | `50 + 49*sin(0.7*S + n)` |
| 乐子指数 | 乘积散列 | `p = ∏((v[i]+i+1)) mod 997`；`(p*31 + S) % 97 + 3` |
| 扎啤指数 | 指数饱和 | `100 * (1 - e^(-S/60))` |
| 神人指数 | 位异或混合 | `((S ^ (max*17)) * 13 + n*29) % 101` |

4. **彩蛋后门**：缩写为 `wjx` 或 `hyj` 时**完全跳过上述五个函数**，五项直接全部 `100`，并弹出提示「口区，唐死我了」。中文名与直接输入缩写均可触发（`吴建鑫`→`wjx`、`胡彦杰`→`hyj`）。

汉字首字母映射由 `tools/gen_pyinitial.py` 从拼音词库反推生成，覆盖 CJK 基本区 20886 汉字，另含 24 个常见多音姓氏读音修正（曾→z、查→z、单→s 等）。多音字存在多首字母歧义，取其在词库中出现的分组，属已知近似。

## 目录结构

```
src/
  manifest.json              应用配置（包名 / 权限 / designWidth / 路由）
  app.ux                     应用入口
  index/index.ux             主页：UI + 键盘 + 进度条状态机
  common/scripts/
    analyzer.js              缩写换算、五个函数、后门（纯 JS，可单测）
    pyinitial.js             汉字→首字母映射（脚本生成，勿手改）
  common/pinyin/             拼音引擎与词库（来自上游，见 NOTICE）
  common/images/icon.png     192×192 圆形 RGBA 图标
tools/
  extend_dictionary.py       用 pypinyin 补齐 CJK 基本区汉字
  gen_pyinitial.py           重新生成 pyinitial.js
  gen_icon.py                从源图生成圆形图标
dist/                        已构建 rpk
```

## 自测

```bash
node --experimental-default-type=module --input-type=module -e "
import { analyse } from './src/common/scripts/analyzer.js'
for (const n of ['你好','吴建鑫','hyj','Wang Xiaoming']) {
  const r = analyse(n)
  console.log(n, r.abbr, r.scores, r.backdoor ? r.message : '')
}
"
```

`analyzer.js` 不依赖 Vela 运行时，可直接用 Node 跑。

## 版本

| 版本 | 内容 |
|---|---|
| v1.0.0 | 首个开源版本 |
| v1.1.0 | 补齐 CJK 基本区汉字（20886 字）、候选上限 16→100 且可横滑；修复「怡」「垚」等字打不出来的问题 |

## 第三方资源与许可

| 内容 | 来源 | 许可 |
|---|---|---|
| `src/common/pinyin/dicUtil.js`、`dictionaryLoader.js` | [NEORUAA/Vela_input_method](https://github.com/NEORUAA/Vela_input_method) | MIT（Copyright © 2024 NEORUAA） |
| `src/common/pinyin/dictionary/*.txt`（29 个词库文件，其中 `cn.txt` 已扩充） | 同上 | MIT |
| `cn.txt` 扩充部分与 `src/common/scripts/pyinitial.js` | [pypinyin](https://github.com/mozillazg/python-pinyin) / [pinyin-data](https://github.com/mozillazg/pinyin-data) | MIT |

上游 MIT 声明与归属全文见 [NOTICE](NOTICE)。本项目其余原创代码采用 [MIT](LICENSE) 许可。

**图标说明**：`icon.png` 由一张笑哭 emoji 图片缩放、圆形遮罩裁切而来。该 emoji 的设计版权归其原作者/平台所有，本项目仅作个人设备上的应用图标使用；若你要二次分发或商用，建议替换为自有图标（用 `tools/gen_icon.py` 生成）。

## 免责

本项目与小米、REDMI、Xiaomi Vela、miHoYo 等无任何官方关联。仅供学习 Vela 快应用开发与自娱自乐，作者对刷机、安装第三方应用造成的任何设备问题不承担责任。

## License

[MIT](LICENSE) © 2026 SteveVShim
