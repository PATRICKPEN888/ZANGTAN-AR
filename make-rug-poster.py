# -*- coding: utf-8 -*-
"""
藏毯 Web AR 海报 · A4 竖版 300dpi
严格沿用 藏戏面具AR海报_V10_300dpi.png / 唐卡AR海报_A4_300dpi.png (V4)
的版面坐标 / 字体体系 / 色彩规范，替换为藏毯内容：
  · 第一层 视觉动态化 —— 真 A-Frame 3D：藏毯透明贴图 + 金色光晕 + 曼陀罗旋转 + 描金轮廓
  · 第二层 工艺拆解   —— 五步工序轮播字幕
  · 第三层 知识拓展   —— 四处金点，点开即见实拍特写 + 解说

V6 相对 V5 的改动（仅文案，版面坐标与节奏完全不动）：
  ① 二维码说明：把「再将镜头对准海报，底部徽章亮起即代表藏毯已锚定实物」
     改为「微信内亦可直接体验，若无响应请点右上角「⋯」在浏览器打开」
     —— 对应 AR 端 V6 的「先试后报」策略：不再预判微信不可用，
        而是先让用户试，确实不行再给引导。

V5 相对 V4 的改动（仅文案，版面坐标与节奏完全不动）：
  ① 二维码说明：补充「捏合缩放至六倍」「远距扫描自动放大适配」
  ② 第一层描述：把「金框转绿即锁定」改为「底部徽章亮起即代表已锚定」
     （V4 已删除四个绿角小框，改用底部锁定徽章，V4 文案此处已过时）
  ③ 第三层要点：说明远距自动放大
  ④ 页脚 V4 → V5
两处段落经 PIL 实测，行数与 V4 一致（均 2 行），整版不发生位移。
V7 相对 V6 的改动（仅文案，版面坐标与节奏完全不动）：
  ① 二维码说明：末句由「若无响应请点右上角「⋯」在浏览器打开」
     改为「若仍停留在旧页面请关闭后重新扫码」
     —— V7 的核心修复是 AR 端资源唯一化（narration-rug-*.mp3 /
     targets-rug.mind），彻底消除藏毯与面具的同名资源缓存串号；
     用户若手机里还存着旧版缓存，关闭页面重新扫码即可取到新版。
  ② 页脚 V6 → V7
  ③ 识别图裁切区、海报图形、.mind 内容均不变，AR 端改动不影响匹配。
两处段落经 PIL 实测，行数与 V6 一致（均 2 行），整版不发生位移。
输出: rug-poster-A4-V7.png  (2480 x 3508 px, 300dpi)
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 2480, 3508
M = 150                      # 页边距
CW = W - M * 2               # 内容宽 2180

INK      = (10, 10, 10)
INK_SOFT = (22, 22, 22)
PAPER    = (250, 248, 244)
DIM      = (150, 146, 138)
GOLD     = (196, 154, 74)
GOLD_HI  = (226, 190, 120)
GOLD_DIM = (128, 100, 48)
LINE     = (52, 46, 38)
STAGE    = (20, 17, 14)

HERE  = os.path.dirname(os.path.abspath(__file__))
ROOT  = os.path.dirname(HERE)
RUG_PNG = os.path.join(ROOT, "02_AR网页包", "rug-clean.png")
PART_DIR = os.path.join(ROOT, "02_AR网页包")
QR_REAL  = os.path.join(HERE, "assets", "qr-rug-ar.png")
QR_PLACE = os.path.join(HERE, "assets", "qr-rug-placeholder.png")

F_SERIF = "C:/Windows/Fonts/NotoSerifSC-VF.ttf"
F_SANS  = "C:/Windows/Fonts/NotoSansSC-VF.ttf"
F_KAI   = "C:/Windows/Fonts/STKAITI.TTF"
F_SONG  = "C:/Windows/Fonts/STSONG.TTF"

_fc = {}
def F(path, size, weight=None):
    key = (path, size, weight)
    if key not in _fc:
        f = ImageFont.truetype(path, size)
        if weight is not None:
            try:
                f.set_variation_by_axes([weight])
            except Exception:
                pass
        _fc[key] = f
    return _fc[key]

def serif(s, w=700): return F(F_SERIF, s, w)
def sans(s,  w=400): return F(F_SANS,  s, w)
def kai(s):          return F(F_KAI,   s)
def song(s):         return F(F_SONG,  s)

def tw(d, text, font, tracking=0):
    if not text: return 0
    if tracking == 0:
        return d.textlength(text, font=font)
    return sum(d.textlength(ch, font=font) for ch in text) + tracking * (len(text) - 1)

def draw_tr(d, xy, text, font, fill, tracking=0, anchor="la"):
    x, y = xy
    if tracking == 0:
        d.text((x, y), text, font=font, fill=fill, anchor=anchor); return
    total = tw(d, text, font, tracking)
    if anchor[0] == "m": x -= total / 2
    elif anchor[0] == "r": x -= total
    for ch in text:
        d.text((x, y), ch, font=font, fill=fill, anchor="l" + anchor[1])
        x += d.textlength(ch, font=font) + tracking

def wrap(d, text, font, maxw, tracking=0):
    lines, cur = [], ""
    for ch in text:
        if ch == "\n":
            lines.append(cur); cur = ""; continue
        if tw(d, cur + ch, font, tracking) > maxw and cur:
            lines.append(cur); cur = ch
        else:
            cur += ch
    if cur: lines.append(cur)
    return lines

def para(d, xy, text, font, fill, maxw, lh, tracking=0, align="l"):
    x, y = xy
    lines = wrap(d, text, font, maxw, tracking)
    last = len(lines) - 1
    for i, ln in enumerate(lines):
        if align == "l" or i == last:
            draw_tr(d, (x, y), ln, font, fill, tracking)
        elif align == "j":
            need = maxw - tw(d, ln, font, tracking)
            n = len(ln) - 1
            extra = need / n if n > 0 else 0
            cx = x
            for ch in ln:
                d.text((cx, y), ch, font=font, fill=fill)
                cx += d.textlength(ch, font=font) + tracking + extra
        y += lh
    return y

def rule(d, x1, y, x2, color=LINE, w=2):
    d.line([(x1, y), (x2, y)], fill=color, width=w)

# ---------------- 画布 ----------------
img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)

rule(d, M, 74, W - M, GOLD_DIM, 3)
rule(d, M, H - 74, W - M, GOLD_DIM, 3)

# ================= 1. 页眉 =================
y = 132
draw_tr(d, (M, y), "雪域织造", song(44), GOLD, tracking=14)
draw_tr(d, (W - M, y), "WEB AR · 沉浸式体验", sans(36, 500), DIM, tracking=6, anchor="ra")
y += 78
rule(d, M, y, W - M, LINE, 2)

# ================= 2. 主标题 =================
y += 84
t_main = "藏毯"
t_sub  = "可“活”起来的游牧方寸"
fs_main = serif(258, 800)
fs_sub = serif(88, 600)
draw_tr(d, (M, y), t_main, fs_main, INK, tracking=-4)
adv = tw(d, t_main, fs_main, -4)
sub_x = M + adv + 62
draw_tr(d, (sub_x, y + 118), t_sub, fs_sub, GOLD_DIM, tracking=8)
y += 353
draw_tr(d, (M, y), "手 纺 羊 毛 · 一 寸 一 纬 · 织 牧 人 的 天 地", kai(50), DIM, tracking=6)
y += 88
rule(d, M, y, W - M, LINE, 2)

# ================= 3. 主视觉：左栏文字 + 金框藏毯 + 右侧解说 =================
y += 32
LEFT_W = 900
GAP = 60
lx, ly = M, y
s = para(d, (lx, ly), "藏毯，是藏族牧民逐水草而居时织就的行囊与居所，以手纺羊毛为经线、彩线为纬，一寸一纬地打就一整片天地。",
         serif(44, 400), INK_SOFT, LEFT_W, 72, align="j")
ly = s + 46
rule(d, lx, ly, lx + 150, GOLD, 4)
ly += 40
draw_tr(d, (lx, ly), "宝 瓶 团 花 藏 毯", kai(52), INK, tracking=4)
ly += 72
draw_tr(d, (lx, ly), "TIBETAN CARPET · 宝瓶团花纹 · 手纺羊毛", sans(32, 400), DIM, tracking=2)
ly += 58
ly = para(d, (lx, ly),
          "毯首宝瓶镇宅纳福，中心团花喻示圆满，折枝绕角，经纬成边；朱红、石绿与藤黄皆为矿物染。扫描此幅藏毯，即可进入三层沉浸式 AR 体验。",
          sans(36, 400), DIM, LEFT_W, 58, align="j")

# --- 金框藏毯 ---
hx = M + LEFT_W + GAP
UNIT, hero_h = 510, 680
hx2, hy2 = hx + UNIT, y + hero_h
rug = Image.open(RUG_PNG).convert("RGBA").resize((UNIT, hero_h), Image.LANCZOS)
glow = Image.new("RGB", (W, H), (0, 0, 0))
gd = ImageDraw.Draw(glow)
gd.rectangle([hx - 16, y - 16, hx2 + 16, hy2 + 16], fill=(58, 44, 18))
glow = glow.filter(ImageFilter.GaussianBlur(26))
img.paste(Image.blend(img, glow, 0.55), (0, 0), glow.convert("L").point(lambda v: min(255, v * 2)))
d.rectangle([hx, y, hx2, hy2], fill=STAGE)
img.paste(rug, (hx, y), rug)
d.rectangle([hx - 8, y - 8, hx2 + 8, hy2 + 8], outline=GOLD, width=6)
d.rectangle([hx - 20, y - 20, hx2 + 20, hy2 + 20], outline=GOLD_DIM, width=2)

# --- 右侧「四处看点」解说栏 ---
RX0, RX1 = 1660, 2300
d.rectangle([RX0, 760, RX0 + 8, 804], fill=GOLD)
draw_tr(d, (RX0 + 28, 758), "四 处 看 点", serif(42, 700), INK, tracking=8)
rule(d, RX0, 830, RX1, LINE, 2)

RUG_W, RUG_H = 689, 900
# (编号, 中文名, 英文名, 解说词, 藏毯原图上的 x,y, 部位特写图)
HOTSPOTS = [
    ("01", "宝瓶纹",     "TREASURE VAS",    "毯首正中，一只木托宝瓶居于方座之上。宝瓶在藏传佛教中是甘露与智慧之器，置于此，是为镇宅纳福。", (344, 213), "part-rug-01.jpg"),
    ("02", "团花心",     "MEDALLION CORE",  "整幅藏毯的构图核心，橙金地上一朵团花层层绽放，红蓝绿三色小花缀于花心，四瓣如轮喻示圆满。",     (344, 432), "part-rug-02.jpg"),
    ("03", "折枝角饰",   "SCROLL CORNER",   "毯角折枝卷草，茎蔓回转、叶瓣翻转，红绿相间；破笔套色勾边，一刀见深浅，全凭织娘腕上功夫。",     (228, 178), "part-rug-03.jpg"),
    ("04", "经纬边饰",   "WEFT BORDER",     "外圈边带以连续菱格纹与十字结相间，格内填入石绿与墨黑，线线皆为手工打纬，故能厚实经年。",     (130, 450), "part-rug-04.jpg"),
]
CARD_TOP = [845, 995, 1145, 1295]
CARD_H = 150
PH = 118                                    # 部位照片边长
dots = []
for i, (no, nm, en, ds, (sx, sy), pf) in enumerate(HOTSPOTS):
    top = CARD_TOP[i]
    # ---------- 部位特写照片（贴在解说卡左侧） ----------
    pimg = Image.open(os.path.join(PART_DIR, pf)).convert("RGB").resize((PH, PH), Image.LANCZOS)
    img.paste(pimg, (RX0, top + 10))
    d.rectangle([RX0, top + 10, RX0 + PH, top + 10 + PH], outline=GOLD, width=3)
    # 照片上的编号角标
    d.ellipse([RX0 - 12, top - 2, RX0 + 34, top + 44], fill=GOLD)
    draw_tr(d, (RX0 + 11, top + 21), no, serif(22, 700), INK, anchor="mm")
    # ---------- 文字 ----------
    tx = RX0 + PH + 22
    draw_tr(d, (tx, top + 16), nm, serif(35, 700), INK, tracking=2, anchor="lm")
    draw_tr(d, (tx, top + 56), en, sans(19, 500), GOLD_DIM, tracking=2, anchor="lm")
    para(d, (tx, top + 82), ds, sans(22, 400), DIM, RX1 - tx - 4, 27)
    rule(d, RX0, top + CARD_H - 6, RX1, (188, 180, 168), 1)

    # ---------- 金色光点：落在藏毯真实的纹样位置 ----------
    sx_p = hx + sx * (UNIT / RUG_W)
    sy_p = y + sy * (hero_h / RUG_H)
    dots.append((int(round(sx_p)), int(round(sy_p)), no))

# 光点：外发光 + 金环 + 序号 + 连接线
ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
od = ImageDraw.Draw(ov)
for (dx, dy, no) in dots:
    od.ellipse([dx - 24, dy - 24, dx + 24, dy + 24], fill=(226, 190, 120, 95))
ov = ov.filter(ImageFilter.GaussianBlur(14))
img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
d = ImageDraw.Draw(img)
for i, (dx, dy, no) in enumerate(dots):
    ccy = CARD_TOP[i] + 62
    # 折线引导：金点 → 水平到藏毯右缘 → 竖向对齐解说卡 → 水平进入卡片
    edge_x = hx2 + 34
    d.line([(dx + 14, dy), (edge_x, dy)], fill=GOLD_DIM, width=2)
    d.line([(edge_x, dy), (edge_x, ccy)], fill=GOLD_DIM, width=2)
    d.line([(edge_x, ccy), (RX0 - 12, ccy)], fill=GOLD_DIM, width=2)
    d.ellipse([dx - 13, dy - 13, dx + 13, dy + 13], fill=GOLD)
    d.ellipse([dx - 8, dy - 8, dx + 8, dy + 8], outline=(255, 246, 224), width=2)
    d.text((dx, dy - 1), no, font=serif(16, 700), fill=INK, anchor="mm")
print("dots (poster px):", dots)

# 识别图裁切区（供 AR 端 MindAR 定位用）
CROP = (hx - 16, y - 16, hx2 + 16, hy2 + 16)
print("target crop:", CROP, "-> resized 1000x1314")

y = max(ly + 34, hy2 + 34) + 59   # 对齐唐卡 V4: 二维码条起点 1540

# ================= 4. AR 行动区（二维码） =================
AH = 322
d.rectangle([M, y, W - M, y + AH], fill=INK)
QR_S = 232
qx = M + 50
qy = y + (AH - QR_S) // 2
qr_src = QR_REAL if os.path.exists(QR_REAL) else QR_PLACE
qimg = Image.open(qr_src).convert("RGB")
if qimg.size != (QR_S, QR_S):
    qimg = qimg.resize((QR_S, QR_S), Image.NEAREST)   # 最近邻：保持模块边缘锐利，扫描更稳
img.paste(qimg, (qx, qy))
d.rectangle([qx - 10, qy - 10, qx + QR_S + 10, qy + QR_S + 10], outline=GOLD_HI, width=4)
tx = qx + QR_S + 58
ty = y + 44
draw_tr(d, (tx, ty), "扫一扫，藏毯就“活”起来", kai(70), PAPER, tracking=4)
ty += 102
draw_tr(d, (tx, ty), "SCAN  TO  REVIVE  THE  TIBETAN  CARPET", sans(30, 500), GOLD_HI, tracking=8)
ty += 66
ty = para(d, (tx, ty),
          "手机扫描左侧二维码：藏毯即刻浮现，可拖动 360° 旋转、双手捏合缩放至六倍，远距扫描会自动放大适配；点四处金点即弹出该纹样的实拍特写与解说；微信内亦可直接体验，若仍停留在旧页面请关闭后重新扫码。",
          sans(33, 400), (176, 170, 160), W - M - tx - 40, 52)
y += AH + 44

# ================= 5. 三层 AR 展示方案 =================
d.rectangle([M, y, M + 8, y + 44], fill=GOLD)
draw_tr(d, (M + 28, y), "AR 展 示 方 案", serif(52, 700), INK, tracking=6)
y += 74
rule(d, M, y, W - M, LINE, 2)
y += 36

LAYERS = [
    ("壹", "视觉动态化", "VISUAL DYNAMICS",
     "藏毯以真三维贴图浮现于海报之上，身后金色光晕随草原呼吸流转，曼陀罗金环缓缓旋转，描金轮廓在转动时被灯火点亮。横向拖动即可 360° 转动、双手捏合缩放，远距扫描自动放大适配，底部徽章亮起即代表已锚定。",
     ["藏毯以真三维立体形态浮现，不再是平面照片", "金色光晕随草原明暗流转，曼陀罗金环持续旋转", "远距扫描自动放大适配，捏合可拉至六倍"]),
    ("贰", "工艺拆解", "CRAFT BREAKDOWN",
     "以慢动画完整演示藏毯的织造流程，从选羊毛、纺线、染色到架经、打纬、剪绒，逐道还原一方藏毯的手上功夫。",
     ["选毛 → 纺线 → 染色 → 架经 → 打纬 → 剪绒", "演示藏毯特有的矿物染与破笔套色", "每一步骤配字幕讲解，节奏舒缓"]),
    ("叁", "知识拓展", "KNOWLEDGE EXPANSION",
     "轻点藏毯上的四处金点，弹出该纹样的实拍特写与解说，并同步播放中文旁白，把“看”变成“读懂”。",
     ["轻触金点即弹出该纹样实拍特写", "宝瓶 / 团花 / 折枝 / 边饰 四纹样条目", "锁定徽章亮起即已锚定，旁白互不重叠"]),
]
for no, title, en, desc, bullets in LAYERS:
    d.rectangle([M, y + 6, M + 74, y + 6 + 62], fill=GOLD)
    draw_tr(d, (M + 37, y + 6 + 31), no, serif(40, 700), INK, anchor="mm")
    draw_tr(d, (M + 104, y), title, serif(58, 700), INK, tracking=4)
    adv = tw(d, title, serif(58, 700), 4)
    draw_tr(d, (M + 104 + adv + 30, y + 20), en, sans(28, 500), GOLD_DIM, tracking=5)
    y += 76
    y = para(d, (M + 104, y), desc, sans(40, 400), INK_SOFT, CW - 104, 66, align="j")
    y += 26
    for b in bullets:
        d.ellipse([M + 118, y + 22, M + 130, y + 34], fill=GOLD)
        d.text((M + 152, y + 2), b, font=sans(38, 400), fill=DIM)
        y += 54
    y += 30
    rule(d, M, y, W - M, (188, 180, 168), 2)
    y += 30

# ================= 6. 音乐条 =================
MH = 118
d.rectangle([M, y, W - M, y + MH], outline=GOLD_DIM, width=3)
d.rectangle([M, y, M + 8, y + MH], fill=GOLD)
draw_tr(d, (M + 40, y + 22), "音乐", serif(44, 700), INK, tracking=4)
draw_tr(d, (M + 40, y + 74), "MUSIC", sans(24, 500), DIM, tracking=6)
draw_tr(d, (M + 230, y + 16), "如果不曾相见", kai(54), INK, tracking=2)
draw_tr(d, (M + 230, y + 78), "《如果不曾相见》原声循环播放 · 藏毯浮现即起唱，解说时自动轻音让位", sans(31, 400), DIM)
y += MH + 44

# ================= 7. 页脚 =================
rule(d, M, y, W - M, LINE, 2)
y += 32
draw_tr(d, (M, y), "沉浸式技术与文化旅游体验 · 藏毯 AR 实践", sans(34, 400), DIM, tracking=2)
draw_tr(d, (W - M, y), "WEB AR  ·  MINDAR  ·  A-FRAME", sans(32, 500), DIM, tracking=4, anchor="ra")
print("footer text bottom =", y + 40, " limit =", H - 90)

# OneDrive 目录偶发 Errno 22（同步进程锁文件）：先存本地临时目录，再复制回源目录
import tempfile, shutil
_tmp = os.path.join(tempfile.gettempdir(), "rug-poster-A4.png")
img.save(_tmp, "PNG", dpi=(300, 300))
_dst = os.path.join(os.path.dirname(HERE), "01_海报成品", "藏毯AR海报_300dpi_20261106.png")
for _i in range(4):
    try:
        shutil.copyfile(_tmp, _dst); break
    except Exception as e:
        print("copy retry", _i, e); import time; time.sleep(1.2)
print("saved rug-poster-A4.png", img.size)
