# 小豆风扩充表情：listening / thinking / speaking / connecting / cancel
# 底眼 = 原版竖条眼实测几何：22x50 胶囊，中心 (80,118) / (160,118)；墨色 (240,242,255)；黑底
# 4x 超采样 + LANCZOS 下采样，240x240，20 帧 x 100ms = 2.0s 循环
import math
from PIL import Image, ImageDraw, ImageFont, ImageChops

def _qfont():
    # DejaVu Sans Bold 34*S：渲染 ? 和 !（silly 的 ? 和 surprised v2 的 ! 共用）
    return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 34*S)

S = 4            # supersample
W = 240
INK = (240, 242, 255)
BG = (0, 0, 0)
N = 20           # frames
DUR = 100

def canvas():
    return Image.new('RGB', (W*S, W*S), BG), ImageDraw.Draw

def pill(d, cx, cy, w=22, h=50):
    # 胶囊（任意宽高都行）：PIL 的 rounded_rectangle 在高≈宽或高太小时会报错，改手画矩形+两端圆
    if h >= w:
        r = w/2
        d.rectangle([(cx-r)*S, (cy-h/2+r)*S, (cx+r)*S, (cy+h/2-r)*S], fill=INK)
        disc(d, cx, cy-h/2+r, r)
        disc(d, cx, cy+h/2-r, r)
    else:
        r = h/2
        d.rectangle([(cx-w/2+r)*S, (cy-r)*S, (cx+w/2-r)*S, (cy+r)*S], fill=INK)
        disc(d, cx-w/2+r, cy, r)
        disc(d, cx+w/2-r, cy, r)

def disc(d, cx, cy, r):
    d.ellipse([(cx-r)*S, (cy-r)*S, (cx+r)*S, (cy+r)*S], fill=INK)

def disc_bg(d, cx, cy, r):
    # 黑圆（在白眼珠上挖瞳孔/做环眼）
    d.ellipse([(cx-r)*S, (cy-r)*S, (cx+r)*S, (cy+r)*S], fill=BG)

def line_r(d, x0, y0, x1, y1, w):
    d.line([(x0*S, y0*S), (x1*S, y1*S)], fill=INK, width=int(w*S))
    disc(d, x0, y0, w/2); disc(d, x1, y1, w/2)

def vbar(d, x, cy, w, h):
    # 竖直胶囊（音量柱）：PIL 的 rounded_rectangle 在高≈宽时会报错，改手画矩形+两端圆
    r = w/2
    if h <= w:
        disc(d, x, cy, h/2)
    else:
        d.rectangle([(x-r)*S, (cy-h/2+r)*S, (x+r)*S, (cy+h/2-r)*S], fill=INK)
        disc(d, x, cy-h/2+r, r)
        disc(d, x, cy+h/2-r, r)

def arc_r(d, cx, cy, r, a0, a1, w, color=INK):
    d.arc([(cx-r)*S, (cy-r)*S, (cx+r)*S, (cy+r)*S], start=a0, end=a1, fill=color, width=int(w*S))

def finish(im):
    return im.resize((W, W), Image.LANCZOS)

def save_gif(frames, path):
    frames[0].save(path, save_all=True, append_images=frames[1:],
                   duration=DUR, loop=0, optimize=False)
    print('saved', path, len(frames), 'frames')

# ---------- listening: 竖条眼 + 右上三条弧（移到右上角，跟 thinking 三点同区；明暗呼吸） ----------
def listening():
    frames = []
    for f in range(N):
        im, D = canvas(); d = D(im)
        pill(d, 80, 118); pill(d, 160, 118)
        for i, r0 in enumerate((16, 28, 40)):
            # 明暗波由内向外：内弧先亮 -> 中弧 -> 外弧，参考 thinking 三点依次呼吸
            b = 70 + 170*(0.5 + 0.5*math.sin(2*math.pi*f/N - i*2*math.pi/3))
            g = int(b)
            arc_r(d, 178, 80, r0, 270, 360, 4, color=(g, g, g))
        frames.append(finish(im))
    return frames

# ---------- thinking: 眼睛上抬 + 右上三点依次呼吸（连续正弦，每帧都不同） ----------
def thinking():
    frames = []
    dots = [(180, 62, 4), (198, 50, 5.5), (216, 38, 7)]
    for f in range(N):
        im, D = canvas(); d = D(im)
        pill(d, 80, 110); pill(d, 160, 110)
        for i, (x, y, r) in enumerate(dots):
            rr = r + 1.5*math.sin(2*math.pi*f/N + i*2*math.pi/3)
            disc(d, x, y, rr)
        frames.append(finish(im))
    return frames

# ---------- speaking: 竖条眼 + 眼下音量柱（苹果波形，6 柱，高度实测比例，逐柱起伏） ----------
def speaking():
    frames = []
    # 苹果图实测：6 柱，归一化高度 [0.22, 0.61, 1.0, 0.49, 0.77, 0.31]，柱宽 6，间距 13，竖直居中
    base = [0.22, 0.61, 1.0, 0.49, 0.77, 0.31]
    max_h = 52
    xs = [88, 101, 114, 127, 140, 153]
    cy = 200
    bw = 6
    for f in range(N):
        im, D = canvas(); d = D(im)
        pill(d, 80, 118); pill(d, 160, 118)
        for i, (x, bn) in enumerate(zip(xs, base)):
            h = max(max_h * bn * (0.6 + 0.4*math.sin(2*math.pi*f/N + i*1.1)), 5)
            vbar(d, x, cy, bw, h)
        frames.append(finish(im))
    return frames

# ---------- connecting: 竖条眼 + 白圈转（300 度弧，缺口绕圈） ----------
def connecting():
    frames = []
    for f in range(N):
        im, D = canvas(); d = D(im)
        pill(d, 80, 118); pill(d, 160, 118)
        rot = (f*18) % 360
        a0 = (270 + rot) % 360
        a1 = (a0 + 300) % 360
        # PIL arc handles wrap only if start<end; split when it wraps
        if a0 < a1:
            arc_r(d, 120, 118, 80, a0, a1, 5)
        else:
            arc_r(d, 120, 118, 80, a0, 360, 5)
            arc_r(d, 120, 118, 80, 0, a1, 5)
        frames.append(finish(im))
    return frames

# ---------- cancel: 叉叉眼（画入 + 轻呼吸：两叉横向微移，保证每帧都不同） ----------
def cancel():
    frames = []
    for f in range(N):
        im, D = canvas(); d = D(im)
        # 前 4 帧由小放大画入，之后轻呼吸
        s = 0.8 + 0.2*min(f, 4)/4 if f < 5 else 1.0 + 0.05*math.sin(2*math.pi*(f-5)/15)
        half = 20*s
        w = 9*s
        drift = 1.0*math.sin(2*math.pi*f/N)
        for cx0 in (80, 160):
            cx = cx0 + (drift if cx0 == 80 else -drift)
            cy = 118
            line_r(d, cx-half, cy-half, cx+half, cy+half, w)
            line_r(d, cx-half, cy+half, cx+half, cy-half, w)
        frames.append(finish(im))
    return frames

# ---------- shocked v3：白色实心圆眼 + 上方 !!! + 右上汗滴 ----------
def shocked():
    frames = []
    for f in range(N):
        im, D = canvas(); d = D(im)
        # 白色实心圆眼，整体弹跳（眼睛瞪大）
        sc = 1.0 + 0.08*math.sin(2*math.pi*f/N)
        for cx in (80, 160):
            disc(d, cx, 118, 20*sc)
        # 上方 !!!：三条短竖线，轻跳
        bob = 2*math.sin(2*math.pi*f/N + 1.0)
        for bx in (100, 120, 140):
            line_r(d, bx, 36+bob, bx, 50+bob, 4)
        # 右上汗滴
        tear(d, 196, 68, 4)
        frames.append(finish(im))
    return frames

# ---------- embarrassed v2（汗珠已取消）：压扁眼轻眯 + 腮红轻动 ----------
def embarrassed():
    frames = []
    for f in range(N):
        im, D = canvas(); d = D(im)
        # 压扁眼：横胶囊，高度轻眯（12-16px）
        h = 14 + 2*math.sin(2*math.pi*f/N)
        pill(d, 80, 118, w=28, h=h)
        pill(d, 160, 118, w=28, h=h)
        # 腮红：每眼下三道斜线，轻浮动（相位错开，保证每帧都不同）
        bob = 1.5*math.cos(2*math.pi*f/N)
        for ex in (80, 160):
            for k in range(3):
                x0 = ex - 14 + k*9
                line_r(d, x0, 152+bob, x0+6, 160+bob, 3)
        frames.append(finish(im))
    return frames

# ---------- silly v6（用户 2026-12-03 定）：与 confused 对调 ----------
# 原 confused v2 的大小眼 + 斜嘴搬过来；唯一改动：小眼不再是正圆（r=9），改成眨眼风的横扁胶囊（18x9，宽>高）
# 与 confused 区分：confused 是左胶囊 + 右 < 眼 + ?；silly 是大小眼 + 斜嘴，无符号
def silly():
    frames = []
    for f in range(N):
        im, D = canvas(); d = D(im)
        # 大小眼反向轻浮动（相位错开，保证每帧都不同）
        bob = 1.5*math.sin(2*math.pi*f/N + 1.0)
        pill(d, 80, 118+bob, w=22, h=50)
        # 小眼：眨眼风眨动（与 winking 同节奏的三角波开合 f=0 全开 -> f=10 闭成细线 -> f=20 全开）
        # 但封顶小：h=4+14*op，最大 18 < 宽 22，任何帧都比高宽，不会读成竖的
        op = abs(f - 10)/10
        h = 4 + 14*op
        pill(d, 160, 118-bob, w=22, h=h)
        # 斜嘴：confused v1 原样保留
        wob = 1.5*math.sin(2*math.pi*f/N)
        line_r(d, 100, 188+wob, 140, 194-wob, 5)
        frames.append(finish(im))
    return frames

if __name__ == '__main__':
    import os
    out = '/home/hatch/workspace/xiaodou-emoji/expand'
    save_gif(listening(), f'{out}/xiaodou-listening.gif')
    save_gif(thinking(), f'{out}/xiaodou-thinking.gif')
    save_gif(speaking(), f'{out}/xiaodou-speaking.gif')
    save_gif(connecting(), f'{out}/xiaodou-connecting.gif')
    save_gif(cancel(), f'{out}/xiaodou-cancel.gif')

# ================= 第二批：6 张（sad / confused / laughing / loving / surprised / winking） =================

def heart(d, cx, cy, s):
    # 经典爱心：两瓣圆 + 下方尖角，瓣圆稍大、尖角更利
    r = 0.42*s
    disc(d, cx-0.4*s, cy-0.28*s, r)
    disc(d, cx+0.4*s, cy-0.28*s, r)
    pts = [(cx-0.8*s, cy-0.08*s), (cx+0.8*s, cy-0.08*s), (cx, cy+0.82*s)]
    d.polygon([(x*S, y*S) for x, y in pts], fill=INK)

def wavy_mouth(d, cx, cy, w=40, amp=3, lam=20, phase=0, lw=4):
    # 波浪嘴：正弦波折线（难过得嘴唇发抖）
    pts = []
    x = cx - w/2
    while x <= cx + w/2:
        y = cy + amp*math.sin(2*math.pi*(x-(cx-w/2))/lam + phase)
        pts.append((x*S, y*S))
        x += 2
    d.line(pts, fill=INK, width=int(lw*S), joint='curve')

def tear(d, cx, cy, r):
    disc(d, cx, cy, r)
    pts = [(cx-0.7*r, cy-0.3*r), (cx+0.7*r, cy-0.3*r), (cx, cy-1.9*r)]
    d.polygon([(x*S, y*S) for x, y in pts], fill=INK)

def shock_mark(d, cx, cy, ang_deg, length, w_out, w_in):
    # 锥形惊叹 mark：底窄顶宽，ang 为指向（y 向下，负角朝上）
    a = math.radians(ang_deg)
    dx, dy = math.cos(a), math.sin(a)
    px, py = -dy, dx
    tx, ty = cx + length*dx, cy + length*dy
    pts = [(cx+px*w_in/2, cy+py*w_in/2), (cx-px*w_in/2, cy-py*w_in/2),
           (tx-px*w_out/2, ty-py*w_out/2), (tx+px*w_out/2, ty+py*w_out/2)]
    d.polygon([(x*S, y*S) for x, y in pts], fill=INK)

# ---------- sad v3（用户 2026-12-03 定：试试小圆眼） ----------
# 小圆眼（实心圆 r=13，明显小于 shocked 的 r=20，也比胶囊眼 22x50 短得多）+ 原 sad 波浪嘴（几何逐字相同），无泪
# 与 neutral 区分：眼睛是小圆点不是竖条；与 crying 区分：crying 有 droop 眼 + 泪；sad 只有小圆眼 + 波浪嘴
def sad():
    frames = []
    for f in range(N):
        im, D = canvas(); d = D(im)
        # 小圆眼：实心圆 r=13，中心 (80,118)/(160,118)，1px 呼吸浮动
        bob = 1.0*math.sin(2*math.pi*f/N)
        disc(d, 80, 118+bob, 13)
        disc(d, 160, 118+bob, 13)
        # 原 sad 波浪嘴：正弦波，相位随帧移动（嘴唇发抖），几何与旧 sad 逐字相同
        wavy_mouth(d, 120, 188, w=40, amp=3, lam=20, phase=2*math.pi*f/N)
        frames.append(finish(im))
    return frames

# ---------- angry（新增，按 Otto）：斜顶半圆怒眼 + ∩ 嘴 + 右上怒火 mark ----------
def angry():
    frames = []
    for f in range(N):
        im, D = canvas(); d = D(im)
        # 怒眼：圆 + 黑色斜顶，斜率比难过更陡、切得更多（眼睛眯起来瞪人）
        disc(d, 80, 118, 18)
        d.polygon([(58*S, 90*S), (102*S, 90*S), (98*S, 126*S), (62*S, 104*S)], fill=BG)
        disc(d, 160, 118, 18)
        d.polygon([(138*S, 90*S), (182*S, 90*S), (178*S, 104*S), (142*S, 126*S)], fill=BG)
        # ∩ 嘴（难过让出来的那张）
        arc_r(d, 120, 186, 13, 180, 360, 4)
        # 右上怒火 mark：四角星，跳动 + 轻浮动（跳动与浮动相位错开，保证每帧都不同）
        sc = 1.0 + 0.12*math.sin(2*math.pi*f/N)
        bob = 4*math.cos(2*math.pi*f/N)
        cx, cy, s = 208, 48+bob, 11*sc
        pts = [(cx, cy-s), (cx+0.28*s, cy-0.28*s), (cx+s, cy), (cx+0.28*s, cy+0.28*s),
               (cx, cy+s), (cx-0.28*s, cy+0.28*s), (cx-s, cy), (cx-0.28*s, cy-0.28*s)]
        d.polygon([(x*S, y*S) for x, y in pts], fill=INK)
        frames.append(finish(im))
    return frames
# ---------- laughing: >< 眼 + 大张嘴（开合） ----------
def laughing():
    frames = []
    for f in range(N):
        im, D = canvas(); d = D(im)
        s = 15
        # 左 ">" 右 "<"，挤在一起笑
        line_r(d, 80-s, 118-s, 80+s, 118, 6); line_r(d, 80+s, 118, 80-s, 118+s, 6)
        line_r(d, 160+s, 118-s, 160-s, 118, 6); line_r(d, 160-s, 118, 160+s, 118+s, 6)
        # 大张嘴：下半椭圆，高 30->56 开合（用户：再张大一些）
        h = 30 + 26*(0.5 + 0.5*math.sin(2*math.pi*f/N))
        d.pieslice([(74)*S, (168)*S, (166)*S, (168+h)*S], start=0, end=180, fill=INK)
        frames.append(finish(im))
    return frames

# ---------- loving v2（按 Otto）：大爱心眼呼吸 + 轻浮动（呼吸与浮动相位错开，保证每帧都不同） ----------
def loving():
    frames = []
    for f in range(N):
        im, D = canvas(); d = D(im)
        pulse = 1.0 + 0.08*math.sin(2*math.pi*f/N)
        bob = 4*math.cos(2*math.pi*f/N)
        heart(d, 80, 118+bob, 20*pulse)
        heart(d, 160, 118+bob, 20*pulse)
        frames.append(finish(im))
    return frames

# ---------- winking: 左竖条眼 + 右眼平滑眨（三角波开合，全程是胶囊高度变化，无静止段） ----------
def winking():
    frames = []
    for f in range(N):
        im, D = canvas(); d = D(im)
        pill(d, 80, 118)
        # 右眼开合：f=0 全开 -> f=10 闭成细线 -> f=20 全开，三角波，每帧高变 4.6px
        op = abs(f - 10)/10
        h = 4 + 46*op
        pill(d, 160, 118, w=22, h=h)
        frames.append(finish(im))
    return frames


# ---------- delicious v1：眯眯眼（∩∩）+ 舌头伸出来左右摇 ----------# ---------- excited v1：星星眼 + 大张嘴 ----------
def excited():
    frames = []
    for f in range(N):
        im, D = canvas(); d = D(im)
        # 星星眼：两颗四角星，闪烁（缩放 + 轻浮动，相位错开）
        for cx0 in (80, 160):
            sc = 1.0 + 0.12*math.sin(2*math.pi*f/N + (0 if cx0==80 else 1.0))
            bob = 2*math.cos(2*math.pi*f/N + (0 if cx0==80 else 1.0))
            s = 20*sc
            cy0 = 118+bob
            pts = [(cx0, cy0-s), (cx0+0.28*s, cy0-0.28*s), (cx0+s, cy0), (cx0+0.28*s, cy0+0.28*s),
                   (cx0, cy0+s), (cx0-0.28*s, cy0+0.28*s), (cx0-s, cy0), (cx0-0.28*s, cy0-0.28*s)]
            d.polygon([(x*S, y*S) for x, y in pts], fill=INK)
        # 咧开大微笑：宽弧线微笑（与大笑的张大嘴区分开），轻开合
        w = 40 + 4*(0.5 + 0.5*math.sin(2*math.pi*f/N + 1.0))
        arc_r(d, 120, 158, w, 25, 155, 8)
        frames.append(finish(im))
    return frames

# ---------- bored v1：半闭眼 + 平嘴 ----------
def bored():
    frames = []
    for f in range(N):
        im, D = canvas(); d = D(im)
        # 半闭眼：下半圆盘（平顶），眼皮缓慢下沉又抬起
        droop = 3*math.sin(2*math.pi*f/N)
        for cx in (80, 160):
            d.pieslice([(cx-20)*S, (118-20+droop)*S, (cx+20)*S, (118+20+droop)*S], start=0, end=180, fill=INK)
        # 平嘴：一条横线，轻浮动（与眼皮相位错开，保证每帧都不同）
        mbob = 1.5*math.cos(2*math.pi*f/N)
        line_r(d, 98, 192+mbob, 142, 192+mbob, 5)
        frames.append(finish(im))
    return frames

# ---------- kissy v1：眯眯眼（∩∩）+ 嘟嘴 + 小爱心 ----------

# ================= 第三批：8 张（funny / crying / surprised / relaxed / confused / delicious / kissy / confident） =================
# 风格与前 20 张一致：240x240 黑底白墨、20 帧 x 100ms；每张与最像的旧脸有明确区分特征（任务简报）
# 注意：silly() 用的 _qfont() 在本文件里未定义，本批 8 张一律不用文字，避免引入它

def _tri(f, period=20):
    # 三角波 0..1..0，周期 period 帧：斜率恒定，峰值处也不塌帧
    p = (f % period) / period
    return 1.0 - abs(2*p - 1)

def drop_down(d, cx, cy, r):
    # 向下的水滴（尖朝下）：圆 + 下方尖角
    disc(d, cx, cy, r)
    pts = [(cx-0.7*r, cy+0.3*r), (cx+0.7*r, cy+0.3*r), (cx, cy+1.9*r)]
    d.polygon([(x*S, y*S) for x, y in pts], fill=INK)

def outline_ellipse(d, cx, cy, rx, ry, w):
    # 空心椭圆（只描边）：surprised 的高椭圆眼、o 嘴用
    d.ellipse([(cx-rx)*S, (cy-ry)*S, (cx+rx)*S, (cy+ry)*S], outline=INK, width=int(w*S))

# ---------- funny v6（用户 2026-12-03 定）：v5 的嘴看着不居中——不是动画，是眼睛不对称 ----------
# 开心原版眼睛中点约 136.5，v5 按实测 x=97/176 原样搬，眼睛整体比嘴（中点 120）偏右 16.5px。
# v6 保持开心的 ∩∩ 眼形状（r=20、线宽 8），圆心 x 移到标准眼位 80/160，中点 120 与嘴对齐；y 仍在眼线 118；嘴与 laughing 逐字相同，无泪
def funny():
    frames = []
    for f in range(N):
        im, D = canvas(); d = D(im)
        # 开心的眼睛：∩∩ 弧，r=20，线宽 8，圆心 (80,118)/(160,118)，中点 120；轻浮动 1.5px，相位与嘴错开 1.0
        bob = 1.5*math.sin(2*math.pi*f/N + 1.0)
        arc_r(d, 80, 118+bob, 20, 180, 360, 8)
        arc_r(d, 160, 118+bob, 20, 180, 360, 8)
        # 嘴：与 laughing() 逐字相同（下半椭圆 92 宽，高 30->56 开合）
        h = 30 + 26*(0.5 + 0.5*math.sin(2*math.pi*f/N))
        d.pieslice([(74)*S, (168)*S, (166)*S, (168+h)*S], start=0, end=180, fill=INK)
        frames.append(finish(im))
    return frames

# ---------- crying v2（用户 2026-12-03 定）：接过旧 sad 的整套设计 ----------
# 用户最不满意 crying v1，决定把旧 sad（斜顶半圆 droop 眼 + 波浪嘴 + 泪滴）整个给 crying，sad 另起
# 与新 sad 区分：crying 有 droop 眼 + 泪 + 波浪嘴；新 sad 只有胶囊眼 + 波浪嘴，无泪
def crying():
    frames = []
    for f in range(N):
        im, D = canvas(); d = D(im)
        # 左眼：大圆 + 黑色斜顶，内侧高、外侧低（与旧 sad 逐字相同）
        disc(d, 80, 120, 22)
        d.polygon([(56*S, 90*S), (104*S, 90*S), (102*S, 106*S), (58*S, 120*S)], fill=BG)
        # 右眼：镜像，内侧高、外侧低
        disc(d, 160, 120, 22)
        d.polygon([(136*S, 90*S), (184*S, 90*S), (182*S, 120*S), (138*S, 106*S)], fill=BG)
        # 波浪嘴：正弦波，相位随帧移动（嘴唇发抖）
        wavy_mouth(d, 120, 188, w=40, amp=3, lam=20, phase=2*math.pi*f/N)
        # 泪滴每只眼 2 滴，错开 5 帧，持续流淌：每滴 10 帧落 30px
        for ex in (56, 184):
            for k in (0, 1):
                t = (f + k*5) % 10
                y = 132 + 3.0*t
                tear(d, ex, y, 3.5)
        frames.append(finish(im))
    return frames

# ---------- surprised v2（用户 2026-12-03 定）：用傻来改，问号换成感叹号 ----------
# 结构与 silly() 逐字相同：左眼中性胶囊眼 + 右眼 < 形 + 右上字体符号绕圈浮动；唯一区别是符号 ? -> !
# v1 的空心高椭圆眼 + o 嘴 + 放射线已删。与 silly 的唯一区别就是 ! vs ?
def surprised():
    frames = []
    for f in range(N):
        im, D = canvas(); d = D(im)
        # 左眼：中性的左眼（胶囊 22x50，静态），与 silly 相同
        pill(d, 80, 118, w=22, h=50)
        # 右眼：< 形，轻开合（两臂张角变化），与 silly 相同
        op = 4*math.sin(2*math.pi*f/N)
        line_r(d, 174, 104+op, 146, 118, 6)
        line_r(d, 146, 118, 174, 132-op, 6)
        # 右上感叹号：字体画，绕小圈浮动（与 silly 的问号同款位置与动画）
        ox = 3.5*math.cos(2*math.pi*f/N)
        oy = 3.5*math.sin(2*math.pi*f/N)
        d.text(((212+ox)*S, (46+oy)*S), '!', font=_qfont(), fill=INK, anchor='mm')
        frames.append(finish(im))
    return frames

# ---------- relaxed：半阖眼（平顶眼皮线）+ 柔和上扬微笑 ----------
# 与 sleepy/bored 区分：sleepy 是 ∪∪ + T 嘴 + z；bored 是平顶半圆 + 平嘴；relaxed 是半阖胶囊 + 微笑
def relaxed():
    frames = []
    for f in range(N):
        im, D = canvas(); d = D(im)
        for cx, ph in ((80, 0), (160, 1.2)):
            lid = 112 + 2*math.sin(2*math.pi*f/N + ph)
            d.rectangle([(cx-11)*S, lid*S, (cx+11)*S, (118+25-11)*S], fill=INK)
            disc(d, cx, 118+25-11, 11)
        w = 16 + 2*math.sin(2*math.pi*f/N + 0.5)
        arc_r(d, 120, 180, w, 30, 150, 5)
        frames.append(finish(im))
    return frames

# ---------- confused v3（用户 2026-12-03 定）：与 silly 对调 ----------
# 原 silly 的整套设计搬过来：左眼中性胶囊眼 + 右眼 < 形 + 右上问号；与 surprised v2 的唯一区别是符号 ? vs !
# 大小眼设计改归 silly（那张读起来更傻）。v2 的大小眼 + 斜嘴已搬走
def confused():
    frames = []
    for f in range(N):
        im, D = canvas(); d = D(im)
        # 左眼：中性的左眼（胶囊 22x50，静态）
        pill(d, 80, 118, w=22, h=50)
        # 右眼：< 形，轻开合（两臂张角变化）
        op = 4*math.sin(2*math.pi*f/N)
        line_r(d, 174, 104+op, 146, 118, 6)
        line_r(d, 146, 118, 174, 132-op, 6)
        # 右上问号：字体画，绕小圈浮动
        ox = 3.5*math.cos(2*math.pi*f/N)
        oy = 3.5*math.sin(2*math.pi*f/N)
        d.text(((212+ox)*S, (46+oy)*S), '?', font=_qfont(), fill=INK, anchor='mm')
        frames.append(finish(im))
    return frames

# ---------- delicious v4（用户 2026-12-03 定）：舌头只留个舌尖 ----------
# v3 的舌头太大太吓人；思路不变（∩∩ 眼 + 弧线笑嘴 + 舌头斜着从右嘴角舔），只把舌头缩成小舌尖：
# 宽 20→12、长 24~32→13~16，约原来一半；中缝保留
# 与 happy/laughing 区分：happy 有摇沙锤、无舌头；laughing 是 >< 眼；delicious 是 ∩∩ 眼 + 舌尖
def delicious():
    # v5：😋 风——眯眯眼（∩∩）+ 一条弧线笑嘴（不是大张嘴）+ 小舌尖斜着从右嘴角伸出；
    # 舌尖收进动画：长度按三角波 1→0→1 伸缩（f=0 全伸出，f=10 完全收进嘴里消失，f=20 回到全伸出），
    # 角度仍 ±12° 轻摆（舔嘴角）；舌尖保持 v4 的小尺寸（宽 12，长最多 14）
    frames = []
    for f in range(N):
        im, D = canvas(); d = D(im)
        bob = 1.5*math.sin(2*math.pi*f/N)
        # 眯眯眼（∩∩）v1/v2 原样
        for cx in (80, 160):
            arc_r(d, cx, 118+bob, 16, 180, 360, 6)
        # 笑嘴：一条弧线（excited 的咧嘴弧参考），轻呼吸
        r = 38 + 2*math.sin(2*math.pi*f/N)
        arc_r(d, 120, 160, r, 25, 155, 8)
        # 小舌尖：从笑嘴右角斜向上伸出（约 45°）；收进/伸出按三角波伸缩，
        # ext=1 全伸出 → ext=0 完全收进（L<2 时不画舌头，舌尖彻底消失在嘴里）
        ext = 1 - _tri(f)
        L = 14 * ext
        if L >= 2:
            ang = math.radians(45 + 12*math.sin(2*math.pi*f/N))
            bx = 120 + r*math.cos(math.radians(25))
            by = 160 + r*math.sin(math.radians(25))
            tx, ty = bx + L*math.cos(ang), by - L*math.sin(ang)
            line_r(d, bx, by, tx, ty, 12)
            # 舌面中缝：沿舌头方向的黑线，从根部到舌尖前（舌头太短时不画）
            if L > 6:
                sx0, sy0 = bx + 3*math.cos(ang), by - 3*math.sin(ang)
                sx1, sy1 = bx + (L-3)*math.cos(ang), by - (L-3)*math.sin(ang)
                d.line([(sx0*S, sy0*S), (sx1*S, sy1*S)], fill=BG, width=int(2*S))
        frames.append(finish(im))
    return frames

# ---------- kissy v1 恢复（用户 2026-12-03 定）：v2 的两瓣唇、v3 的 3 形嘴都不要，换回 v1 ----------
# v1：左眼竖条 + 右眼闭成 ∩ + 实心圆点嘴 + 小爱心飞向右上（其余 v1/v2/v3 从未变过）
def kissy():
    frames = []
    for f in range(N):
        im, D = canvas(); d = D(im)
        bob = 1.5*math.sin(2*math.pi*f/N)
        pill(d, 80, 118+bob)
        arc_r(d, 160, 118+bob, 14, 180, 360, 6)
        # 嘟嘴：v1 的实心圆点
        disc(d, 120, 190, 8)
        t = f / N
        heart(d, 138 + 48*t, 172 - 52*t, 6 + 3*t)
        frames.append(finish(im))
    return frames

# ---------- confident v4（用户 2026-12-03 定）：墨镜跟 cool 一模一样 ----------
# v3 是实测重画的 29 点多边形，接近但不是同一副。v4 不再重画，直接从 cool 原版 GIF
# （~/workspace/xiaodou-emoji/xiaodou-2.gif，22 帧）里把墨镜像素抠出来原位贴上：
# cool 帧里 y<130 只有墨镜（吊坠+链子在 y130~180），所以直接复制整条 y<130 区域，
# 墨镜区像素与 cool 帧逐字节相同。坏笑（v1 原样，三角波防塌帧）单独在 4x 图层上画好
# 再下采样贴上（与墨镜区不重叠）。20 帧映射：sheet 第 i 帧取 cool 第 i*22//20 帧
# （跳过 cool 的 10、21 两帧）。不要吊坠——吊坠是 cool 的招牌。
# v6（用户 2026-12-03 定）：v5 只有墨镜太像“酷的简版”，加兴奋的咧嘴弧搭配看看——
# excited 的嘴逐字复制（同一中心/半径/角度/线宽/摆动），在 4x 图层画好下采样再贴合，
# 与墨镜区不重叠，墨镜像素仍与 cool 帧逐字节相同。无吊坠。
# v7（用户 2026-12-03 定）：v6 的兴奋咧嘴弧不好看，换成大笑的张口（laughing 的嘴逐字复制）。
# 换回 v4（用户 2026-12-03 定）：v6/v7 的嘴都不要了，恢复 v4 的不对称坏笑。
# 原 v4 坏笑代码已随 v6/v7 覆盖丢失（无 git/备份），按 confident-v4-compare-v1.png
# 实测重建：短斜线，左低右高，端点约 (100,194)-(143,182)，线宽 5，三角波轻浮动。
def confident():
    cool = Image.open('/home/hatch/workspace/xiaodou-emoji/xiaodou-2.gif')
    cool_frames = []
    for j in range(cool.n_frames):
        cool.seek(j)
        cool_frames.append(cool.convert('RGB'))
    frames = []
    for i in range(N):
        base = Image.new('RGB', (W, W), BG)
        base.paste(cool_frames[i * 22 // 20].crop((0, 0, W, 130)), (0, 0))
        # v4 坏笑（重建）：不对称短斜线，左低右高，三角波轻浮动
        im4, D4 = canvas(); d4 = D4(im4)
        wob = 2*_tri(i)
        line_r(d4, 100, 194-wob, 143, 182-wob, 5)
        base = ImageChops.lighter(base, finish(im4))
        frames.append(base)
    return frames