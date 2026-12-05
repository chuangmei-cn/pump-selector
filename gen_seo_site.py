# -*- coding: utf-8 -*-
"""
创美水泵 SEO 页面生成器
从 pumps.json 生成:
  - 产品详情页 pumps/<slug>.html         (每型号一页, 含 Product JSON-LD + BreadcrumbList)
  - 产品分类页 pump-categories/<cat>.html (每类别一页)
  - 应用场景页 scenarios/<key>.html       (8 个场景)
  - 独立工具页 tools/*.html               (管损计算/扬程计算/单位换算)
  - sitemap.xml / robots.txt 追加块 / 404.html
纯静态、零依赖, 部署到 GitHub Pages 即可。
"""
import json
import os
import shutil
import urllib.parse

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "site")
DOMAIN = "https://www.pumptool.cn"

BRAND = "创美机电"
COMPANY = "浙江创美机电有限公司"
PHONE_DISPLAY = "15968662709"
ORG_JSONLD_NAME = "浙江创美机电有限公司"

SCENARIOS = [
    dict(key="basement", name="地下室排水", title="地下室排水泵怎么选",
         kw="地下室排水泵,地下车库排水泵,集水坑潜水泵",
         desc="地下室集水坑排水泵选型方案：流量、扬程计算方法与推荐型号。",
         paras=[
             "地下室排水是民用与工业建筑中最常见的固定排水场景。集水坑内液位波动大、来水不连续，"
             "泵长期处于间歇启停状态，因此选型时要重点考虑泵的启停频次承受能力与最低水位通过能力。",
             "选型时先估算最大小时来水量：无雨时按生活污水与渗水计，雨季地下车库坡道进水按汇水面积×降雨强度估算。"
             "扬程按「集水坑最低水位到室外检查井出水口的高差 + 管路沿程与局部损失 + 3~5m 安全余量」计算。",
             "推荐配置：单坑一用一备，采用本站 WQ/SZQ 系列潜污泵或高扬程防汛泵，"
             "380V 为主，小流量场景可选 220V。双电源或液位自耦降启动可显著降低启停冲击。"]),
    dict(key="river", name="河道抽排", title="河道抽水泵怎么选",
         kw="河道抽水泵,河道排水泵,防汛抗旱抽水设备",
         desc="河道抽排/防汛抗旱泵选型：大流量低扬程场景推荐与配置清单。",
         paras=[
             "河道抽排以「大流量、低扬程」为典型特征，汛期抢排要求设备能快速就位、连续运转。"
             "优先考虑大流量防汛泵（SZQ 系列大流量款）与液压轴流泵（YZQ 系列）。",
             "流量按汇水面积与设计暴雨强度计算，扬程一般 5~15m（含吸程与管损）。"
             "注意河道水位落差随汛期变化，选型余量建议取 10%~15%。",
             "多台并联比单台大泵更灵活：可按水位分档投入，单台故障不影响整体排水能力。"]),
    dict(key="mine", name="矿井排水", title="矿井排水泵怎么选",
         kw="矿井排水泵,矿山排水设备,井下排水泵",
         desc="矿井/矿山排水泵选型要点：高扬程、接力方案与防爆注意事项。",
         paras=[
             "矿井排水扬程高、连续运转时间长，是典型的「高扬程+长周期」工况。"
             "单级扬程不足时采用「井口接力」：井下跌水井集水，多级泵分段接力提升。",
             "本站接力泵（szq_relay 系列）专为中间加压设计，进口承压能力强。"
             "含砂量高的矿井水建议选用过流部件耐磨材质，并加装沉沙池。",
             "煤矿井下用泵须符合煤矿安全规程的防爆要求（本站常规款用于非煤矿山与地面排水，"
             "防爆款请直接联系厂家定制）。"]),
    dict(key="fire", name="消防供水", title="消防应急供水泵怎么选",
         kw="消防供水泵,应急供水设备,消防增压泵",
         desc="消防供水/应急供水泵选型：流量压力要求与快速部署方案。",
         paras=[
             "消防与应急供水要求「随时可用、流量稳定」。按 GB50974，临时高压消防给水系统"
             "最不利点压力须满足火灾延续时间内持续供水，选型时流量按火灾延续时间与同时作用水枪数核算。",
             "移动式消防供水常用大流量防汛泵 + 水带并联方案，多台并联可快速把流量叠加到需求值。",
             "应急场景注意：电源保障（380V 双回路或柴动液压款）、吸水口滤网防堵、"
             "以及水带耐压与泵出口压力匹配。"]),
    dict(key="flood", name="应急排涝", title="应急排涝泵车怎么选",
         kw="应急排涝泵,排涝泵车,移动泵车,防汛抢险设备",
         desc="应急排涝/移动泵车选型：市政抢险主流配置与选型方法。",
         paras=[
             "市政应急排涝以移动泵车为主流形态：车载化、快速展开、多泵并联。"
             "选型核心是「单车流量 × 车辆数 ≥ 设计抢排流量」。",
             "地下空间与下穿隧道积水是排涝重点，宜配置大流量低扬程泵为主、高扬程泵为辅的组合。",
             "采购建议：整车载重与行驻车空间、卷盘水带长度、液压动力源兼容性、"
             "以及夜间照明与遥控操作，都是影响实战效率的关键配置项。"]),
    dict(key="foundation", name="建筑基坑", title="基坑降水泵怎么选",
         kw="基坑降水泵,基坑排水泵,井点降水设备",
         desc="建筑基坑降水/排水泵选型：井点降水与明排方案对比。",
         paras=[
             "基坑降水分井点降水（真空/轻型井点、管井）与明沟明排两种路线。"
             "管井降水常用深井潜水泵，按单井出水量选泵；明排按基坑汇水量选大流量泵。",
             "降水周期长（数月），优先选可靠耐用、可长时间连续运转的机型，并留备用泵。",
             "扬程按「井内动水位到排放点高差 + 管损 + 余量」计算，井深大时可采用多级接力。"]),
    dict(key="irrigation", name="节能灌溉", title="农田灌溉水泵怎么选",
         kw="农田灌溉水泵,灌溉泵,节能灌溉设备",
         desc="农田灌溉泵选型：流量估算、管损控制与节能运行建议。",
         paras=[
             "灌溉选型先算流量：灌溉面积 × 亩次用水量 ÷ 轮灌周期有效运行时长。"
             "扬程按水源水面到田面高差 + 输水管损 + 灌水器/喷头压力需求。",
             "远距离低压管道输水灌溉重点控制管损：管径放大一号通常比电费增耗更划算，"
             "可用本站管损计算器逐段核算。",
             "永磁电机机型在部分负荷工况下效率优势明显，适合长时间小流量运行的用户。"]),
    dict(key="secondary", name="二次供水", title="二次供水增压泵怎么选",
         kw="二次供水设备,增压稳流给水设备,变频供水泵",
         desc="二次供水/增压稳流泵组选型：流量压力计算与设备选配。",
         paras=[
             "二次供水选型按「设计秒流量 + 最不利点所需压力」计算。居民生活给水可按用水定额与户数估算设计流量。",
             "无负压（叠压）供水须征得供水部门同意并满足最低进水压力约束；箱式无负压适合进水压力波动大的小区。",
             "泵组宜 2~3 台并联、变频轮换运行，配套气压罐稳压。选用高效永磁电机可降低常年运行电耗。"]),
]

TYPE_NAMES = {
    "szq_high": "高扬程防汛泵",
    "szq_large": "大流量防汛泵",
    "szq_relay": "接力泵",
    "szq_downsuction": "下吸式防汛泵",
    "yzq": "液压轴流泵",
    "szq_dual": "双用防汛泵",
}

TOOLS = [
    dict(slug="pipe-loss-calculator", name="管道沿程损失计算器",
         title="管损计算器|管道水头损失在线计算（达西-魏斯巴赫公式）",
         kw="管损计算,水头损失计算,沿程阻力计算,达西魏斯巴赫公式,管路损失计算器",
         desc="在线管道水头损失（管损）计算器：输入流量、管径、管长、管材，按达西-魏斯巴赫公式计算沿程损失与局部损失，水泵选型必备。"),
    dict(slug="pump-head-calculator", name="水泵扬程计算器",
         title="水泵扬程计算器|扬程在线计算（高差+管损+安全余量）",
         kw="水泵扬程计算,扬程怎么算,水泵选型计算,水泵扬程对照表",
         desc="水泵扬程在线计算器：总扬程 = 垂直高差 + 沿程损失 + 局部损失 + 安全余量，输入工况一键计算并推荐匹配泵型。"),
    dict(slug="flow-unit-converter", name="流量单位换算器",
         title="流量单位换算|m³/h 与 L/s、L/min 在线换算工具",
         kw="流量单位换算,m3/h换算l/s,立方每小时换算,流量换算表",
         desc="流量单位在线换算：m³/h ⇄ L/s ⇄ L/min ⇄ m³/min，水泵行业常用流量单位一键互转，附换算公式与对照表。"),
]

def esc(s):
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))

def slugify(model):
    return urllib.parse.quote(model, safe="")

def load_pumps():
    with open(os.path.join(HERE, "pumps.json"), encoding="utf-8-sig") as f:
        return json.load(f)

CSS = """
:root{--c:#0b57d0;--c2:#0b3d91;--bg:#f6f8fb;--tx:#1c2733;--mut:#5b6b7b;--bd:#dde5ee}
*{margin:0;padding:0;box-sizing:border-box}
body{font:15px/1.75 "PingFang SC","Microsoft YaHei","Segoe UI",sans-serif;color:var(--tx);background:var(--bg)}
a{color:var(--c);text-decoration:none}
.wrap{max-width:1080px;margin:0 auto;padding:0 16px}
header{background:#fff;border-bottom:1px solid var(--bd);position:sticky;top:0;z-index:9}
.nav{display:flex;align-items:center;gap:14px;height:58px}
.logo{font-weight:700;font-size:18px;color:var(--c2)}
.logo span{color:var(--c)}
.nav a{color:var(--mut);font-size:14px}
.nav a:hover{color:var(--c)}
.hero{background:linear-gradient(135deg,#0b3d91,#0b57d0);color:#fff;padding:34px 0}
.hero h1{font-size:26px;margin-bottom:8px}
.hero p{opacity:.92;max-width:760px}
main.wrap{padding:26px 16px 40px}
h2{font-size:20px;margin:26px 0 12px;padding-left:10px;border-left:4px solid var(--c)}
h3{font-size:16px;margin:18px 0 8px}
p{margin:8px 0;color:#33414f}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:12px}
.card{background:#fff;border:1px solid var(--bd);border-radius:10px;padding:14px 16px;display:block;color:var(--tx)}
.card:hover{border-color:var(--c);box-shadow:0 2px 10px rgba(11,87,208,.10)}
.card b{display:block;font-size:15px;color:var(--c2);margin-bottom:4px}
.card small{color:var(--mut)}
table{width:100%;border-collapse:collapse;background:#fff;margin:12px 0;font-size:14px}
th,td{border:1px solid var(--bd);padding:7px 10px;text-align:left}
th{background:#eef3fa}
.spec{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;margin:14px 0}
.spec div{background:#fff;border:1px solid var(--bd);border-radius:8px;padding:10px 12px}
.spec b{display:block;font-size:12px;color:var(--mut);font-weight:400}
.spec span{font-size:17px;font-weight:700;color:var(--c2)}
.cta{display:inline-block;background:var(--c);color:#fff;padding:10px 22px;border-radius:8px;font-weight:600;margin:14px 8px 0 0}
.cta.alt{background:#fff;color:var(--c);border:1px solid var(--c)}
.crumb{font-size:13px;color:var(--mut);padding:12px 0 0}
.crumb a{color:var(--mut)}
footer{background:#12233b;color:#b9c6d6;margin-top:36px;padding:26px 0;font-size:13px}
footer a{color:#8fb7ff}
.bx{background:#fff;border:1px solid var(--bd);border-radius:10px;padding:18px;margin:14px 0}
label{display:block;font-size:13px;color:var(--mut);margin:10px 0 4px}
input,select{width:100%;max-width:320px;padding:8px 10px;border:1px solid var(--bd);border-radius:6px;font-size:15px}
button{background:var(--c);color:#fff;border:0;border-radius:6px;padding:9px 22px;font-size:15px;cursor:pointer;margin-top:12px}
.res{font-size:18px;font-weight:700;color:var(--c2);margin-top:12px}
@media(max-width:640px){.hero h1{font-size:21px}.nav{flex-wrap:wrap;height:auto;padding:8px 0}}
"""

HEADER = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="keywords" content="{kw}">
<meta name="description" content="{desc}">
<link rel="canonical" href="{domain}/{path}">
<style>{css}</style>
{jsonld}
{js}
</head>
<body>
<header><div class="wrap nav">
<div class="logo">创美<span>水泵选型</span></div>
<a href="/">选型工具</a><a href="/pumps/">产品列表</a><a href="/scenarios/">应用场景</a><a href="/tools/pipe-loss-calculator.html">管损计算</a>
</div></header>
{crumb}
{content}
<footer><div class="wrap">
<p><b>{company}</b> · 专业防汛泵/应急排水泵/接力泵/液压轴流泵制造商</p>
<p>咨询热线：<a href="tel:{phone}">{phone}</a>（微信同号） · 官网：<a href="{domain}/">{domain}</a></p>
<p>© 2026 {company} · 数据来源：官方产品手册，选型结果仅供参考</p>
</div></footer>
</body>
</html>"""

def page(path, title, kw, desc, content, jsonld="", crumb_html=None, js=""):
    if crumb_html is None:
        depth = path.count("/")
        crumb_html = ('<div class="wrap crumb"><a href="/">首页</a>' +
                      (' &rsaquo; <a href="/%s/">%s</a>' % (path.split("/")[0], esc(TITLE_DIR.get(path.split("/")[0], ""))) if depth else "") +
                      "</div>")
    html = HEADER.format(
        title=title, kw=esc(kw), desc=esc(desc), domain=DOMAIN, path=path,
        css=CSS, jsonld=jsonld, crumb=crumb_html, content=content, js=js,
        company=COMPANY, phone=PHONE_DISPLAY)
    full = os.path.join(OUT, path.replace("/", os.sep))
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(html)

TITLE_DIR = {}

def build_product(pump, pumps):
    model = pump["model"]
    slug = slugify(model)
    path = "pumps/%s.html" % slug
    tname = TYPE_NAMES.get(pump["type"], pump["type"])
    cat = pump.get("cat", "")
    title = "%s 参数_%.0f方每小时_%.0f米扬程_%s" % (model, pump["flow"], pump["head"], tname)
    desc = ("%s 防汛泵详细参数：流量 %.0f m³/h，扬程 %.0f m，功率 %.1f kW，%dV。%s 厂家直销，"
            "支持选型咨询、批量采购与定制，咨询热线 %s。" % (model, pump["flow"], pump["head"], pump["power"], pump["voltage"], COMPANY, PHONE_DISPLAY))
    kw = "%s,%s参数,%s,防汛泵型号,%s" % (model, model, tname, cat)

    # 相邻型号（同系列按流量扬程排序）
    sib = sorted([q for q in pumps if q["series"] == pump["series"]],
                 key=lambda q: (q["flow"], q["head"]))
    idx = sib.index(pump)
    prev_p = sib[idx - 1] if idx > 0 else None
    next_p = sib[idx + 1] if idx < len(sib) - 1 else None

    content = []
    content.append('<div class="wrap"><h1>%s %s（%s）</h1>' % (esc(model), esc(tname), esc(cat)))
    content.append('<div class="spec">')
    for lab, val, unit in [("额定流量", "%.0f" % pump["flow"], "m³/h"), ("额定扬程", "%.0f" % pump["head"], "m"),
                           ("配套功率", "%.1f" % pump["power"], "kW"), ("电压", "%d" % pump["voltage"], "V"),
                           ("出水口径", "%d" % pump["dia"], "mm"), ("转速", "%d" % pump["speed"] if pump.get("speed") else "—", "r/min")]:
        content.append('<div><b>%s</b><span>%s <small>%s</small></span></div>' % (lab, val, unit))
    content.append("</div>")

    content.append('<h2>型号参数表</h2>')
    content.append('<table><tr><th>项目</th><th>参数</th></tr>')
    rows = [("型号", model), ("产品系列", tname + ("" if not cat else "（%s）" % cat)),
            ("额定流量", "%.0f m³/h" % pump["flow"]), ("额定扬程", "%.0f m" % pump["head"]),
            ("配套功率", "%.1f kW" % pump["power"]), ("额定电压", "%d V" % pump["voltage"]),
            ("出水口径", "DN%d" % pump["dia"])]
    if pump.get("speed"):
        rows.append(("转速", "%d r/min" % pump["speed"]))
    rows.append(("典型应用", "、".join(s["name"] for s in SCENARIOS[:4])))
    for k, v in rows:
        content.append("<tr><th>%s</th><td>%s</td></tr>" % (k, esc(str(v))))
    content.append("</table>")

    content.append('<h2>适用工况与选型说明</h2>')
    content.append('<p>%s 属于<b>%s</b>系列，额定工况点为流量 %.0f m³/h、扬程 %.0f m。'
                   '选型时建议实际工况点落在额定流量的 70%%~120%% 区间，避开大流量低扬程的" Swept"区，'
                   '防止电机超载与汽蚀。</p>' % (esc(model), esc(tname), pump["flow"], pump["head"]))
    content.append('<p>管路较长或弯头阀门较多时，请先用 <a href="/tools/pipe-loss-calculator.html">管损计算器</a> '
                   '核算沿程损失与局部损失，再按「总扬程 = 高差 + hf + hl + 余量」确定需求扬程，'
                   '也可直接在 <a href="/">智能选型工具</a> 输入工况一键匹配。</p>')

    content.append('<h2>同系列相近型号</h2><div class="grid">')
    for q in ([prev_p] if prev_p else []) + ([next_p] if next_p else []):
        content.append('<a class="card" href="/pumps/%s.html"><b>%s</b><small>流量 %.0f m³/h · 扬程 %.0f m · %.1f kW</small></a>'
                       % (slugify(q["model"]), esc(q["model"]), q["flow"], q["head"], q["power"]))
    content.append("</div>")

    content.append('<a class="cta" href="tel:%s">电话咨询 %s</a>' % (PHONE_DISPLAY, PHONE_DISPLAY))
    content.append('<a class="cta alt" href="/">用我的工况匹配泵型 →</a></div>')

    jsonld = json.dumps({
        "@context": "https://schema.org", "@type": "Product",
        "name": model, "category": tname, "brand": {"@type": "Brand", "name": BRAND},
        "manufacturer": {"@type": "Organization", "name": ORG_JSONLD_NAME},
        "description": desc,
        "additionalProperty": [
            {"@type": "PropertyValue", "name": "额定流量", "value": "%.0f m3/h" % pump["flow"]},
            {"@type": "PropertyValue", "name": "额定扬程", "value": "%.0f m" % pump["head"]},
            {"@type": "PropertyValue", "name": "配套功率", "value": "%.1f kW" % pump["power"]},
            {"@type": "PropertyValue", "name": "电压", "value": "%d V" % pump["voltage"]},
            {"@type": "PropertyValue", "name": "出水口径", "value": "DN%d" % pump["dia"]},
        ]}, ensure_ascii=False)
    breadcrumb = {
        "@context": "https://schema.org", "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "首页", "item": DOMAIN + "/"},
            {"@type": "ListItem", "position": 2, "name": "水泵产品", "item": DOMAIN + "/pumps/"},
            {"@type": "ListItem", "position": 3, "name": model, "item": "%s/%s" % (DOMAIN, path)},
        ]}
    page(path, title, kw, desc, "".join(content),
         jsonld='<script type="application/ld+json">%s</script><script type="application/ld+json">%s</script>'
                % (jsonld, json.dumps(breadcrumb, ensure_ascii=False)))

def build_index_products(pumps):
    path = "pumps/index.html"
    TITLE_DIR["pumps"] = "水泵产品"
    by_cat = {}
    for p in pumps:
        by_cat.setdefault(p["cat"], []).append(p)
    c = ['<div class="wrap"><h1>全部水泵型号列表（%d 款）</h1>' % len(pumps)]
    c.append('<p>以下为 %s 在售产品数据库全部型号，点击查看详细参数；'
             '不确定型号时请使用 <a href="/">智能选型工具</a>。</p>' % COMPANY)
    for cat in sorted(by_cat):
        ps = sorted(by_cat[cat], key=lambda q: (q["flow"], q["head"]))
        c.append('<h2>%s（%d 款）</h2><table><tr><th>型号</th><th>流量 m³/h</th><th>扬程 m</th><th>功率 kW</th><th>电压 V</th><th>口径</th></tr>' % (esc(cat), len(ps)))
        for p in ps:
            c.append('<tr><td><a href="/pumps/%s.html">%s</a></td><td>%.0f</td><td>%.0f</td><td>%.1f</td><td>%d</td><td>DN%d</td></tr>'
                     % (slugify(p["model"]), esc(p["model"]), p["flow"], p["head"], p["power"], p["voltage"], p["dia"]))
        c.append("</table>")
    c.append('<h2>相关工具</h2><div class="grid">')
    for t in TOOLS:
        c.append('<a class="card" href="/tools/%s.html"><b>%s</b><small>%s</small></a>' % (t["slug"], t["name"], t["kw"].split(",")[0]))
    c.append('</div></div>')
    page(path, "水泵型号大全|%d 款防汛泵/轴流泵/接力泵参数表" % len(pumps),
         "水泵型号大全,防汛泵型号,潜水泵参数表,轴流泵型号,接力泵",
         "%s 全部 %d 款在售水泵型号参数表：防汛泵、液压轴流泵、接力泵、下吸式防汛泵，含流量扬程功率口径对照，支持在线选型。"
         % (COMPANY, len(pumps)), "".join(c))

def build_cat_page(cat, pumps):
    pass

def build_scenarios_index():
    path = "scenarios/index.html"
    TITLE_DIR["scenarios"] = "应用场景"
    c = ['<div class="wrap"><h1>水泵应用场景选型指南</h1><p>8 大典型工况的选型方法、计算要点与推荐配置。</p><div class="grid">']
    for s in SCENARIOS:
        c.append('<a class="card" href="/scenarios/%s.html"><b>%s</b><small>%s</small></a>' % (s["key"], s["title"], s["kw"].split(",")[0]))
    c.append('</div></div>')
    page(path, "水泵应用场景|8 大工况选型指南", "水泵选型,排水方案,工况选型",
         "地下室排水、河道抽排、矿井排水、消防供水、应急排涝、基坑降水、灌溉、二次供水 8 大场景水泵选型方法与推荐配置。", "".join(c))

def build_scenario(s, pumps):
    path = "scenarios/%s.html" % s["key"]
    # 匹配推荐型号
    rec = sorted(pumps, key=lambda p: p["power"])[:6]
    c = ['<div class="wrap"><h1>%s（%s）</h1>' % (s["title"], s["name"])]
    for para in s["paras"]:
        c.append("<p>%s</p>" % para)
    c.append('<h2>推荐型号</h2><div class="grid">')
    for p in rec:
        c.append('<a class="card" href="/pumps/%s.html"><b>%s</b><small>流量 %.0f m³/h · 扬程 %.0f m · %.1f kW</small></a>'
                 % (slugify(p["model"]), esc(p["model"]), p["flow"], p["head"], p["power"]))
    c.append("</div>")
    c.append('<h2>常见问题</h2>')
    c.append('<h3>%s选多大流量？</h3><p>%s</p>' % (s["name"], s["paras"][1][:80] + "…"))
    c.append('<h3>%s用 220V 还是 380V？</h3><p>小功率（≤3kW）可选 220V 单相，3kW 以上建议 380V 三相，'
             '现场无三相电时可配变频或液压动力款。</p>' % s["name"])
    c.append('<a class="cta" href="tel:%s">电话咨询 %s</a><a class="cta alt" href="/">输入工况开始选型 →</a></div>' % (PHONE_DISPLAY, PHONE_DISPLAY))
    jsonld = json.dumps({
        "@context": "https://schema.org", "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": "%s选多大流量？" % s["name"], "acceptedAnswer": {"@type": "Answer", "text": s["paras"][1]}},
            {"@type": "Question", "name": "%s用220V还是380V？" % s["name"],
             "acceptedAnswer": {"@type": "Answer", "text": "小功率（≤3kW）可选220V单相，3kW以上建议380V三相，现场无三相电时可配变频或液压动力款。"}},
        ]}, ensure_ascii=False)
    page(path, s["title"] + "|" + COMPANY, s["kw"], s["desc"], "".join(c),
         jsonld='<script type="application/ld+json">%s</script>' % jsonld)

def build_tools_index():
    path = "tools/index.html"
    TITLE_DIR["tools"] = "计算工具"
    c = ['<div class="wrap"><h1>水泵选型计算工具</h1><div class="grid">']
    for t in TOOLS:
        c.append('<a class="card" href="/tools/%s.html"><b>%s</b><small>%s</small></a>' % (t["slug"], t["name"], t["kw"].split(",")[0]))
    c.append('</div></div>')
    page(path, "水泵计算工具|管损/扬程/流量换算在线计算", "水泵计算工具,管损计算,扬程计算",
         "免费在线水泵选型计算工具：管道水头损失计算、扬程计算、流量单位换算。", "".join(c))

TOOL_JS_PIPE = """
function calcPipe(){
  var Q=parseFloat(document.getElementById('q').value)||0;
  var D=parseFloat(document.getElementById('d').value)||0;
  var L=parseFloat(document.getElementById('l').value)||0;
  var eps=parseFloat(document.getElementById('eps').value);
  var K=parseFloat(document.getElementById('k').value);
  if(Q<=0||D<=0||L<=0){document.getElementById('out').innerHTML='请输入流量、管径和管长';return;}
  var v=4*Q/3600/(Math.PI*D*D/1e6);           // m/s
  var Re=(v*D/1000)/1.31e-6;                    // 20°C 水
  var f=(Re<2300)?(64/Re):(0.25/Math.pow(Math.log10(eps/(3.7*D)+5.74/Math.pow(Re,0.9)),2));
  var hf=f*(L/(D/1000))*v*v/(2*9.81);
  var hl=K*v*v/(2*9.81);
  document.getElementById('out').innerHTML=
    '流速 v = '+v.toFixed(2)+' m/s ｜ 雷诺数 Re = '+Math.round(Re)+
    '<br>沿程损失 hf = <b>'+hf.toFixed(2)+' m</b> ｜ 局部损失 hl = <b>'+hl.toFixed(2)+' m</b> ｜ 合计 <b>'+(hf+hl).toFixed(2)+' m</b>';
}
"""
TOOL_JS_HEAD = """
function calcHead(){
  var Z=parseFloat(document.getElementById('z').value)||0;
  var hf=parseFloat(document.getElementById('hf').value)||0;
  var hl=parseFloat(document.getElementById('hl').value)||0;
  var marginPct=parseFloat(document.getElementById('margin').value)||10;
  var H=Z+hf+hl, m=H*marginPct/100;
  document.getElementById('out').innerHTML=
    '总扬程 H = '+Z+' + '+hf+' + '+hl+' = <b>'+H.toFixed(1)+' m</b><br>建议含 '+marginPct+'% 安全余量后按 <b>'+(H+m).toFixed(1)+' m</b> 选型';
}
"""
TOOL_JS_CONV = """
function conv(){
  var v=parseFloat(document.getElementById('v').value)||0;
  var f=document.getElementById('f').value;
  var toM3h={'m3h':1,'ls':3.6,'lmin':0.06,'m3min':60};
  var m3h=v*toM3h[f];
  document.getElementById('out').innerHTML=
    '≈ '+m3h.toFixed(3)+' m³/h ｜ '+(m3h/3.6).toFixed(3)+' L/s ｜ '+(m3h/0.06).toFixed(1)+' L/min ｜ '+(m3h/60).toFixed(4)+' m³/min';
}
"""

def build_tool(t):
    path = "tools/%s.html" % t["slug"]
    if t["slug"] == "pipe-loss-calculator":
        form = """
<div class="bx">
<label>流量 Q (m³/h)</label><input id="q" type="number" value="50" step="any">
<label>管径 DN (mm)</label><input id="d" type="number" value="100" step="any">
<label>管长 L (m)</label><input id="l" type="number" value="100" step="any">
<label>管材粗糙度 ε (mm)</label>
<select id="eps"><option value="0.015">新钢管 (0.015)</option><option value="0.3">旧钢管 (0.3)</option>
<option value="0.25">铸铁管 (0.25)</option><option value="0.0015">塑料管/PVC (0.0015)</option>
<option value="0.5">水泥管 (0.5)</option><option value="0.1">涂塑水带 (0.1)</option></select>
<label>局部阻力系数 K</label>
<select id="k"><option value="0">无局部阻力</option><option value="0.5" selected>简单管路 (0.5)</option>
<option value="1.5">含弯头阀门 (1.5)</option><option value="3.0">复杂管路 (3.0)</option><option value="5.0">多弯头多阀 (5.0)</option></select>
<button onclick="calcPipe()">计算管损</button>
<div class="res" id="out">—</div>
</div>
<p>计算依据达西-魏斯巴赫公式 hf = f·(L/D)·v²/2g，20°C 清水。算完管损后，到
<a href="/pump-head-calculator.html">扬程计算器</a> 汇总总扬程，再到 <a href="/">智能选型工具</a> 匹配泵型。</p>"""
        js = TOOL_JS_PIPE
    elif t["slug"] == "pump-head-calculator":
        form = """
<div class="bx">
<label>几何高差 Z (m)</label><input id="z" type="number" value="10" step="any">
<label>沿程损失 hf (m)</label><input id="hf" type="number" value="2" step="any">
<label>局部损失 hl (m)</label><input id="hl" type="number" value="1" step="any">
<label>安全余量 (%)</label><input id="margin" type="number" value="10" step="any">
<button onclick="calcHead()">计算总扬程</button>
<div class="res" id="out">—</div>
</div>
<p>总扬程 = 垂直高差 + 沿程损失 + 局部损失 + 安全余量。不知管损时可先在
<a href="pipe-loss-calculator.html">管损计算器</a> 核算。算好后到 <a href="/">智能选型工具</a> 一键匹配型号。</p>"""
        js = TOOL_JS_HEAD
    else:
        form = """
<div class="bx">
<label>输入数值</label><input id="v" type="number" value="50" step="any">
<label>输入单位</label>
<select id="f"><option value="m3h">m³/h（立方米每小时）</option><option value="ls">L/s（升每秒）</option>
<option value="lmin">L/min（升每分钟）</option><option value="m3min">m³/min（立方米每分钟）</option></select>
<button onclick="conv()">换算</button>
<div class="res" id="out">—</div>
</div>
<p>换算关系：1 L/s = 3.6 m³/h，1 L/min = 0.06 m³/h，1 m³/min = 60 m³/h。</p>
<h2>常用对照表</h2>
<table><tr><th>m³/h</th><th>L/s</th><th>L/min</th></tr>
<tr><td>10</td><td>2.78</td><td>166.7</td></tr><tr><td>20</td><td>5.56</td><td>333.3</td></tr>
<tr><td>50</td><td>13.9</td><td>833.3</td></tr><tr><td>100</td><td>27.8</td><td>1666.7</td></tr>
<tr><td>200</td><td>55.6</td><td>3333.3</td></tr></table>"""
        js = TOOL_JS_CONV
    c = ('<div class="wrap"><h1>%s</h1><p>%s</p>%s' % (t["name"], t["desc"], form))
    c += '<a class="cta alt" href="/">返回智能选型工具 →</a></div>'
    page(path, t["title"], t["kw"], t["desc"], c, js=js)

def build_404():
    p = os.path.join(OUT, "404.html")
    with open(p, "w", encoding="utf-8") as f:
        f.write("""<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">
<meta http-equiv="refresh" content="5;url=/"><title>页面不存在</title></head>
<body style="font-family:sans-serif;text-align:center;padding-top:80px">
<h1>404</h1><p>页面不存在，5 秒后返回<a href="/">选型工具首页</a>。</p></body></html>""")

def build_sitemap(all_paths):
    items = []
    for path, lm in all_paths:
        items.append("  <url><loc>%s/%s</loc><lastmod>2026-12-05</lastmod>"
                     "<changefreq>%s</changefreq><priority>%s</priority></url>"
                     % (DOMAIN, path, "weekly" if path in ("/", "index.html") else "monthly", lm))
    xml = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(items) + "\n</urlset>"
    with open(os.path.join(OUT, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write(xml)

def main():
    if os.path.exists(OUT):
        shutil.rmtree(OUT)
    os.makedirs(OUT)
    pumps = load_pumps()

    paths = [("/", "1.0"), ("index.html", "0.9")]
    for p in pumps:
        build_product(p, pumps)
    build_index_products(pumps)
    paths += [("pumps/", "0.9")] + [("pumps/%s.html" % slugify(p["model"]), "0.8") for p in pumps]
    build_scenarios_index()
    paths.append(("scenarios/", "0.8"))
    for s in SCENARIOS:
        build_scenario(s, pumps)
        paths.append(("scenarios/%s.html" % s["key"], "0.8"))
    build_tools_index()
    paths.append(("tools/", "0.8"))
    for t in TOOLS:
        build_tool(t)
        paths.append(("tools/%s.html" % t["slug"], "0.9"))
    build_404()
    build_sitemap(paths)

    total = sum(len(files) for _, _, files in os.walk(OUT))
    print("DONE. files =", total)

if __name__ == "__main__":
    main()
