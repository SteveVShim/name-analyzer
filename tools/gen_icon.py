"""生成 192x192 圆形 RGBA 应用图标。

用法：
    python tools/gen_icon.py path/to/source_image.webp

源图需自备（本项目当前的图标来自一张笑哭 emoji 图片，其设计版权归原作者/
平台所有，因此源图不随仓库分发）。脚本会把源图等比放大到 200x200 后中心
裁切到 192x192，再用 4x 超采样圆形遮罩做抗锯齿，让圆脸铺满整个圆边，
四角完全透明。同时生成深色底上的预览图 icon_preview.png。

依赖：Pillow (pip install Pillow)
"""
import os
import sys
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'src', 'common', 'images', 'icon.png')
PREVIEW = os.path.join(HERE, '..', 'icon_preview.png')

S, K, Z = 192, 4, 200  # 目标边长 / 超采样倍数 / 放大后边长


def build(src):
    # 放大后中心裁，避免圆形边缘留白细边
    big = Image.open(src).convert('RGBA').resize((Z, Z), Image.LANCZOS)
    o = (Z - S) // 2
    im = big.crop((o, o, o + S, o + S))

    mb = Image.new('L', (S * K, S * K), 0)
    ImageDraw.Draw(mb).ellipse((0, 0, S * K - 1, S * K - 1), fill=255)
    im.putalpha(mb.resize((S, S), Image.LANCZOS))

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    im.save(OUT)
    print('icon:', os.path.normpath(OUT), im.size, im.mode,
          os.path.getsize(OUT), 'bytes')
    print('四角 alpha:', [im.getpixel(p)[3]
                         for p in [(0, 0), (191, 0), (0, 191), (191, 191)]])

    bg = Image.new('RGBA', (240, 240), (16, 16, 20, 255))
    bg.alpha_composite(im, (24, 24))
    bg.convert('RGB').save(PREVIEW)
    print('preview:', os.path.normpath(PREVIEW))


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit('用法: python tools/gen_icon.py <源图路径>')
    build(sys.argv[1])
