# -*- coding: utf-8 -*-
"""案例详情导入（A15/A16）：把已交付项目的详情页搬进专区。

为什么从平台搬：这些详情页（核心功能×4 / 操作说明 / 应用场景×4 / 封面与配图）是当初
逐项目截图、写文案、老板审过的成品，重新手写一遍既慢又容易和平台说法不一致，客户两边
一比就露馅。

哪些不在平台上也有详情：本机自己部署的项目（如深澜能源）在平台没有记录，或平台记录是
模板批量生成的空壳。这类详情由人手写，放 docs/case_import/authored/<slug>.json，
跑完平台导入后自动并入（手写优先），重跑不丢——见 merge_authored()。

三条硬规则（清洗表按此实现，脚本跑完会再扫一遍确认没有残留，手写稿同样过这套清洗）：
1. 演示口令不外泄——正文里的 admin/密码 一律换成「口令见交付说明」，登录步骤保留；
2. 不暴露底层模型名——qwen / GPT / DeepSeek / 通义 / dashscope 等换成能力描述；
3. 不引用旧机器地址——180.127.11.169 一律替换成该案例卡自己的访问地址。

图片必须搬，不能热链：平台图 URL 不带登录态返回的是 129 字节的错误 JSON，客户打开就是
挂图。带票下载到 data/uploads/case/<slug>/，正文里改写成 /uploads/... 相对路径；落盘文件
用解码后的真名（编码名走 /uploads 静态路由会 404），正文中间内联的 markdown 图一样搬运。
正文中间内联的 markdown 图（操作说明里排过版的 ![](https://…)）也一样搬运，搬运不了的
算残留，不落盘。（平台票过期时，--authored-only 会顺带把种子里残留的直链离线换成本地路径。）
（uploads 不入 git，换机器部署后重跑本脚本即可，幂等。）手写稿的配图自己放进同一目录，
脚本只负责清洗文案，不会去下载本地相对路径。

用法（票从环境变量读，绝不写进文件）：
    SQ_TICKET=<平台 ticket> python docs/case_import/import_case_details.py [--dry]
只并入手写详情、不碰平台（离线、免票）：
    python docs/case_import/import_case_details.py --authored-only
"""
import json
import os
import re
import sys
import urllib.request
from urllib.parse import unquote

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA_DIR = os.path.join(BASE_DIR, "data")
UPLOAD_ROOT = os.path.join(DATA_DIR, "uploads", "case")
SEED_FILE = os.path.join(DATA_DIR, "case_details_seed.json")
AUTHORED_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "authored")
API = "https://agents.suqiaoai.com"
OSS = "https://suqiaoai.oss-cn-guangzhou.aliyuncs.com"

# 详情对外字段，与 case_detail.PUBLIC_KEYS 一致。此处不 import 业务模块——docs 脚本
# 不该因为一个元组去依赖 Flask。
DETAIL_KEYS = ("coverImage", "descriptionImages", "coreFeatures",
               "operationInstructions", "applicationScenarios")

# 案例卡名称 -> (平台 agentId, 图片目录 slug)
MAP = {
    "图阅 TuYue": ("631", "tuyue"),
    "图解工坊": ("619", "tujie"),
    "工业视检 · AI 缺陷检测": ("559", "mes-detect"),
    "智标工坊 MaskFlow": ("618", "maskflow"),
    "OmniSpace": ("620", "omnispace"),
    "营枢 YingShu": ("629", "yingshu"),
    "明途": ("621", "mentingo"),
    "智办云枢 ZenOffice": ("630", "zenoffice"),
    "高科 MES": ("580", "gaoke-mes"),
    "智屏 · 可视化大屏": ("576", "zhiscreen"),
    "智协仿真": ("606", "zhixie-sim"),
    "ZeroUI 工业 SCADA": ("609", "zeroui"),
    "智能观测平台": ("552", "apm"),
    "NexusHive": ("551", "nexushive"),
    "天巡 · 无人机巡检": ("572", "tianxun"),
    "天枢 Agent": ("624", "tianshu"),
    "办通AI BizDone": ("616", "bizdone"),
    "Snail AI": ("556", "snail-ai"),
    "智能客服管理系统": ("615", "zhikefu"),
    "卷王问卷": ("610", "surveyking"),
    "智学考试平台": ("601", "sg-exam"),
    "智眸 · 视觉训练平台": ("574", "zhimou"),
    "Pascal Editor": ("546", "pascal"),
    # A16：已交付但不在阿里云这台机器上跑着的项目——卡片只给「查看详情」，不给访问地址
    "方盒沙箱 OpenSandbox": ("373", "fanghe"),
    "万象智能体平台": ("579", "wanxiang"),
    "Rebucca 智能视频监控": ("573", "rebucca"),
    "智标 AI 智能标注平台": ("571", "zhibiao-ai"),
    "蜂鸟物联网平台": ("570", "hummingbird"),
    "云枢 · 工业网关系统": ("568", "yunshu-gateway"),
    "3D 机房可视化控制台": ("553", "idc-visual"),
    "TvT.js 三维可视化框架": ("569", "tvt-3d"),
    "SmartCall 智能呼叫中心": ("471", "smartcall"),
}

# 平台有记录、但不搬进种子的案例：详情是模板批量生成的上游功能罗列，客户点开只会觉得「编的」。
# 留着 MAP 里的条目（平台确实有这份稿），只是跳过，理由写在这儿，免得下次又顺手搬回来。
SKIP = {
    "方盒沙箱 OpenSandbox": "平台稿 7 处「帮助企业快速实现业务目标」句式、无配图、无操作说明，"
                            "且 3200 上跑的是静态控制台原型（页面自标「模拟开启」），按已交付口径重写再上",
}

# (清洗类别, 正则, 替换)——按顺序作用在每一段对外正文上
CLEAN = [
    ("模型名", re.compile(r"qwen3-rerank"), "重排模型"),
    ("模型名", re.compile(r"text-embedding-v\d+"), "向量模型"),
    ("模型名", re.compile(r"通义千问\s*qwen[-+]?\w*|通义千问|通义大模型"), "大模型"),
    ("模型名", re.compile(r"qwen[-+]?\w*"), "大模型"),
    ("模型名", re.compile(r"DeepSeek R1 Distill Qwen 1\.5B"), "轻量推理模型"),
    ("模型名", re.compile(r"GPT-4\.1"), "旗舰模型"),
    ("模型名", re.compile(r"GPT-3\.5 Turbo"), "轻量模型"),
    ("模型名", re.compile(r"GPT/DeepSeek 等模型"), "多家主流大模型"),
    ("模型名", re.compile(r"(?i)deepseek"), "多家大模型"),
    ("模型服务地址", re.compile(r"https://dashscope\.aliyuncs\.com[^\s，。；)）]*"), "大模型服务地址"),
    ("模型服务名", re.compile(r"(?i)\bdashscope\b"), "大模型服务"),
    ("网关凭据名", re.compile(r"GITCC_API_KEY"), "大模型网关 API KEY"),
    ("推理环节名", re.compile(r"\bRerank\b"), "重排"),
    ("模型名", re.compile(r"通义\s*(?=向量模型|重排模型|大模型|轻量)"), ""),
    ("演示口令", re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\s*[/／]\s*(?:密码\s*[:：]?\s*)?[A-Za-z0-9@#$%^&*._!-]{4,}"),
     "演示邮箱，口令见交付说明"),
    ("演示口令", re.compile(r"admin\s*[/／]\s*(?:密码\s*[:：]?\s*)?[A-Za-z0-9@#$%^&*._!-]{4,}"),
     "admin（口令见交付说明）"),
    ("演示口令", re.compile(r"(用户名|账号)\s*admin\s*[、，,]\s*(?:初始)?密码\s*[A-Za-z0-9@#$%^&*._!-]{4,}"),
     r"\1 admin（口令见交付说明）"),
    ("演示口令", re.compile(r"[（(]?密码\s*[:：]?\s*[A-Za-z0-9@#$%^&*._!-]{5,}[)）]?"),
     "（口令见交付说明）"),
    ("演示口令", re.compile(r"密码相同"), "口令见交付说明"),
    ("旧机器地址", re.compile(r"https?://180\.127\.11\.169(?::\d+)?[^\s，。；)）]*"), "{CARD_URL}"),
    ("地址归一", re.compile(r"https?://47\.115\.223\.159(?::\d+)?"), "{CARD_URL}"),
]

# 个别整句改写：机械替换会留下括号嵌套，直接按「清洗后的句子」整段换成人话（只此一处）
OVERRIDE = [
    ("616", "（账号 admin（口令见交付说明）已自动预填，直接点登录）",
     "（演示账号已预填，口令见交付说明，直接点登录）"),
]

# 上表替换后留下的排版毛边（括号嵌套、多余空格），只动空白与括号，不动语义
TIDY = [
    re.compile(r"\s+([，。；）、])"),
    re.compile(r"）\s+(?=[\u4e00-\u9fff])"),
    re.compile(r"（口令见交付说明）（"),
    re.compile(r"[（(]([^()（）]{0,14}?)admin（口令见交付说明）[)）]"),
]
TIDY_REPL = [r"\1", r"）", "（口令见交付说明，", r"（\1admin，口令见交付说明）"]

# 清洗后仍不许出现在对外正文里的片段（命中即视为残留，脚本末尾必须归零）。
# 口令类一律按「分隔符形态」匹配，不把真实口令字面量写进仓库：
#   ① admin / 口令 这种斜杠并列；② 冒号标签后的可见串；③ 邮箱后接斜杠（user@dom / pass）
FORBID = re.compile(r"(?i)qwen|deepseek|gpt-|通义|dashscope|GITCC|180\.127\.11\.169"
                    r"|suqiaoai|速桥"
                    r"|(?:admin|root|用户名|账号|密码|口令)\s*[:：/／]\s*[A-Za-z0-9@#$%^&*._!-]{4,}"
                    r"|[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\s*[/／]")

# 平台图片直链有两种形态：带票的 api/file 网关与 OSS 直读域，两者都要搬成我们自己的路径
PLATFORM_IMG = re.compile(
    r"https://(?:agents\.suqiaoai\.com/api/file|suqiaoai\.oss-cn-guangzhou\.aliyuncs\.com)"
    r"/([A-Za-z0-9._/\-%]+)")

# 第三种：详情页编辑器只存了相对文件键（"store/d3ed….jpg"），同样指向平台，取法见 image_urls
PLATFORM_KEY = re.compile(r"(?:store|files)/([A-Za-z0-9._/\-%]+\.(?:png|jpe?g|gif|webp|svg))", re.I)

# 早期搬运留下的 URL 编码本地路径（/uploads/case/x/1119-%E5%91%8A.png），要换回真文件名
ENCODED_LOCAL = re.compile(r"/uploads/case/([A-Za-z0-9._\-]+)/([^\s\"%]*(?:%[0-9A-Fa-f]{2})[^\s\"]*)")


def api_get(path, ticket):
    req = urllib.request.Request(API + path, headers={"Cookie": "ticket=" + ticket,
                                                      "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.loads(r.read().decode("utf-8"))


def fetch_detail(agent_id, ticket):
    data = api_get("/api/agent/%s" % agent_id, ticket).get("data") or {}
    dc = data.get("detailContent")
    if isinstance(dc, str):
        dc = json.loads(dc)
    return dc or {}


def download(urls, dest, ticket):
    """带票取图（按候选地址依次试），已下过且非空则跳过，重跑不重复下载。"""
    if os.path.exists(dest) and os.path.getsize(dest) > 0:
        return os.path.getsize(dest), True
    last = None
    for url in urls:
        try:
            req = urllib.request.Request(url, headers={"Cookie": "ticket=" + ticket,
                                                       "User-Agent": "case-import/1.0"})
            with urllib.request.urlopen(req, timeout=60) as r:
                body = r.read()
                ctype = r.headers.get("Content-Type", "")
            if body and not ctype.startswith("application/json"):
                os.makedirs(os.path.dirname(dest), exist_ok=True)
                with open(dest, "wb") as f:
                    f.write(body)
                return len(body), False
            last = "%s -> %s" % (url, ctype or "空响应")
        except Exception as e:
            last = "%s -> %s" % (url, str(e)[:120])
    raise RuntimeError("图片下载失败（票可能过期）：%s" % last)


def ref_path(text):
    """这个字符串引用的是平台图片吗？是就返回它的文件路径，否则返回 None。

    认识的形状有三种：网关地址、OSS 直读域，以及详情页编辑器只存的相对文件键 store/x.jpg。
    """
    if not isinstance(text, str):
        return None
    m = PLATFORM_IMG.match(text) or PLATFORM_KEY.match(text)
    return m.group(1).split("?")[0] if m else None


def image_urls(raw):
    """平台图片的候选地址：原样 + store/ 与 files/ 两个前缀 + OSS 直读域，各试一次。

    数据里存在 "api/file/store/store/<id>.png" 这种拼接畸形（详情页编辑器把相对路径又拼了
    一次前缀），单地址请求会拿到 129 字节的 JSON 错误体。
    """
    path = ref_path(raw)
    if not path:
        return []
    fname = os.path.basename(path)
    return [u for u in (raw, API + "/api/file/store/" + fname, API + "/api/file/files/" + fname,
                        OSS + "/" + path) if u.startswith("https://")]


def localize_url(url, slug, ticket, stats):
    """一个平台图片引用 → 本地相对路径，需要时带票下载（磁盘已有则不联网）。

    落盘用解码后的真文件名，理由见 walk_names。取不到（票过期、文件本身没了）就丢掉这个
    引用并计入「搬运失败」——宁可少一张配图，也不能给客户留一个打不开的图。
    """
    fname = unquote(os.path.basename(ref_path(url)))
    dest = os.path.join(UPLOAD_ROOT, slug, fname)
    try:
        size, cached = download(image_urls(url), dest, ticket)
    except RuntimeError as e:
        stats["搬运失败"] = stats.get("搬运失败", 0) + 1
        stats.setdefault("_dead", set()).add("%s/%s：%s" % (slug, fname, str(e)[-90:]))
        return None
    stats["图片"] = stats.get("图片", 0) + (0 if cached else 1)
    stats["字节"] = stats.get("字节", 0) + size
    return "/uploads/case/%s/%s" % (slug, fname)


def has_platform_ref(node):
    """这段详情里还有没搬完的平台图片引用吗（完整地址、正文内联、裸文件键都算）。"""
    if isinstance(node, str):
        return bool(ref_path(node)) or "suqiaoai" in node
    if isinstance(node, (list, tuple)):
        return any(has_platform_ref(v) for v in node)
    if isinstance(node, dict):
        return any(has_platform_ref(v) for v in node.values())
    return False


def clean_text(text, card_url, stats, overrides=()):
    if not isinstance(text, str) or not text:
        return text
    out = text
    # 卡片没有公网地址时（已交付但不在我们这台机器上跑），正文里的地址统一换成这句话，
    # 避免出现「浏览器访问  进入系统」这种地址被抹空的断句
    addr = card_url or "演示地址（现场提供）"
    for old, new in overrides:
        if old in out:
            out = out.replace(old, new)
            stats["整句改写"] = stats.get("整句改写", 0) + 1
    for label, rx, rep in CLEAN:
        out, n = rx.subn(rep.replace("{CARD_URL}", addr), out)
        if n:
            stats[label] = stats.get(label, 0) + n
    # 手写稿可以直接写 {CARD_URL} 占位（作者不知道也不该抄卡片地址），这里统一换成地址
    if "{CARD_URL}" in out:
        out = out.replace("{CARD_URL}", addr)
        stats["卡片地址"] = stats.get("卡片地址", 0) + 1
    for rx, rep in zip(TIDY, TIDY_REPL):
        out = rx.sub(rep, out)
    # 平台图片引用在 dry 阶段还没搬运，交给搬运步骤统计，不算文案残留（先剥完整地址再剥裸键，
    # 否则剥完地址剩下的 https://…/api/file/ 会被当成 suqiaoai 残留）
    scan = PLATFORM_KEY.sub("", PLATFORM_IMG.sub("", out))
    for m in FORBID.finditer(scan):
        stats["残留"] = stats.get("残留", 0) + 1
        stats.setdefault("_left", set()).add(
            scan[max(0, m.start() - 28):m.end() + 16].replace("\n", "⏎"))
    return out


def walk_node(node, fn):
    """把 fn 作用到每个字符串叶子（键名不动，只改值里的文案或图片路径）。"""
    if isinstance(node, str):
        return fn(node)
    if isinstance(node, list):
        return [walk_node(v, fn) for v in node]
    if isinstance(node, dict):
        return {k: walk_node(v, fn) for k, v in node.items()}
    return node


def walk_clean(node, card_url, stats, overrides=()):
    return walk_node(node, lambda text: clean_text(text, card_url, stats, overrides))


def walk_images(node, slug, ticket, stats):
    """平台图片引用 → /uploads/case/<slug>/...，整段引用、正文内联的图、裸文件键都搬。"""
    def one(text):
        if ref_path(text):
            return localize_url(text, slug, ticket, stats)
        if "suqiaoai" not in text:
            return text
        # 操作说明里用 markdown 排过版的内联图 ![](https://…)：整段不是一个链接，
        # 只搬「值就是一个 URL」的话这几张照样是挂图
        out = PLATFORM_IMG.sub(
            lambda m: localize_url(m.group(0), slug, ticket, stats) or "", text)
        if "suqiaoai" in out:
            # 连形状都不认识的平台链接，搬不了就等于对外残留
            stats["残留"] = stats.get("残留", 0) + 1
            stats.setdefault("_left", set()).add(out[:60].replace("\n", "⏎"))
        return out
    return walk_node(node, one)


def walk_names(node, stats):
    """把早期搬运留下的 URL 编码文件名换回真名，磁盘上的旧名顺手改名。

    /uploads 走 send_from_directory，请求路径先被解码再找文件，存成 %E5%91%8A 这种名字
    浏览器一发就是 404。
    """
    def rep(m):
        slug, encoded = m.group(1), m.group(2)
        real = unquote(encoded)
        old, new = os.path.join(UPLOAD_ROOT, slug, encoded), os.path.join(UPLOAD_ROOT, slug, real)
        if os.path.exists(old) and not os.path.exists(new):
            os.rename(old, new)
        stats["文件名解码"] = stats.get("文件名解码", 0) + 1
        return "/uploads/case/%s/%s" % (slug, real)
    return walk_node(node, lambda text: ENCODED_LOCAL.sub(rep, text))


def fold_stats(totals, stats):
    """把单案例的统计并进总量，并把残留上下文与搬运失败的图打出来（平台稿与手写稿同一套口径）。"""
    for k in ("图片", "字节", "残留", "空详情", "跳过", "搬运失败"):
        totals[k] = totals.get(k, 0) + stats.get(k, 0)
    for s in sorted(stats.get("_left", ()))[:3]:
        print("     ⚠残留 …%s…" % s)
    for s in sorted(stats.get("_dead", ()))[:3]:
        print("     ⚠搬运失败 %s" % s)


def import_platform(by_name, seed, totals, ticket, dry):
    """从速桥云逐项目取详情页，清洗后写入种子（键=案例卡 id）；返回并入条数。"""
    merged = 0
    for name, (aid, slug) in MAP.items():
        card = by_name.get(name)
        if not card:
            print("!! 案例卡不存在，跳过：%s" % name)
            continue
        if name in SKIP:
            stats = {"跳过": 1, "_left": set()}
            fold_stats(totals, stats)
            print("-- %-22s agent=%-4s 平台稿不入种子：%s" % (name, aid, SKIP[name]))
            continue
        stats = {"_left": set()}
        dc = fetch_detail(aid, ticket)
        detail = {
            "coreFeatures": dc.get("coreFeatures") or [],
            "operationInstructions": dc.get("operationInstructions") or "",
            "applicationScenarios": dc.get("applicationScenarios") or [],
            "coverImage": dc.get("coverImage"),
            "descriptionImages": dc.get("descriptionImages") or [],
            "source": {"platform_agent": aid},
        }
        if not detail["coreFeatures"] and not detail["applicationScenarios"]:
            stats["空详情"] = 1
            fold_stats(totals, stats)
            print("!! %-22s agent=%-4s 详情为空" % (name, aid))
            continue
        detail = walk_clean(detail, card.get("url") or "", stats,
                            [(o, r) for (oaid, o, r) in OVERRIDE if oaid == aid])
        if not dry:
            detail = walk_images(detail, slug, ticket, stats)
        seed[card["id"]] = detail
        merged += 1
        fold_stats(totals, stats)
        marks = " ".join("%s%d" % (k, v) for k, v in sorted(stats.items())
                         if k not in ("_left", "字节", "图片", "残留"))
        print("%-22s agent=%-4s 核心%d 场景%d 图%d %s" % (
            name, aid, len(detail["coreFeatures"]), len(detail["applicationScenarios"]),
            stats.get("图片", 0), marks))
    return merged


def import_authored(by_name, seed, totals):
    """并入手写详情（docs/case_import/authored/*.json），同键覆盖平台稿；返回并入条数。

    文件形状：{"case": "<案例卡名称>", "detail": {coverImage, descriptionImages,
    coreFeatures[], operationInstructions, applicationScenarios[]}}。配图用相对路径
    /uploads/case/<slug>/xxx.png，图片文件由作者自己放进 data/uploads/case/<slug>/。
    正文里的 {CARD_URL} 会换成该卡片的访问地址（卡片没地址则写「演示地址（现场提供）」），
    与平台稿走同一套清洗与残留断言，所以手写稿也不能出现口令、模型名、旧机器地址。
    """
    if not os.path.isdir(AUTHORED_DIR):
        return 0
    merged = 0
    for fname in sorted(os.listdir(AUTHORED_DIR)):
        if not fname.endswith(".json"):
            continue
        with open(os.path.join(AUTHORED_DIR, fname), encoding="utf-8") as f:
            doc = json.load(f)
        name = (doc.get("case") or "").strip()
        card = by_name.get(name)
        if not card:
            print("!! 手写详情找不到案例卡，跳过：%s（%s）" % (name or fname, fname))
            totals["残留"] += 1
            continue
        detail = doc.get("detail") or {}
        unknown = [k for k in detail if k not in DETAIL_KEYS]
        if unknown:
            print("!! %s 含未知字段，已忽略：%s" % (fname, " ".join(unknown)))
            detail = {k: v for k, v in detail.items() if k in DETAIL_KEYS}
        stats = {"_left": set()}
        detail = walk_clean(detail, card.get("url") or "", stats)
        if has_platform_ref(detail):
            print("!! %s 里粘了平台图片直链——手写稿配图请放 /uploads/case/<slug>/ 本地路径" % fname)
            stats["残留"] = stats.get("残留", 0) + 1
        seed[card["id"]] = dict(detail, source={"authored": fname})
        merged += 1
        fold_stats(totals, stats)
        print("%-22s 手写稿      核心%d 场景%d 图%d" % (
            name, len(detail.get("coreFeatures") or []),
            len(detail.get("applicationScenarios") or []),
            len(detail.get("descriptionImages") or [])))
    return merged


def localize_seed(by_name, seed, totals):
    """离线整理种子里的图片引用，让每条引用都能在部署机上真正打开。

    两件活：把还挂着平台图片引用的（完整地址、正文内联的 markdown 图、裸文件键）搬运成
    本地路径；把早期留下的 URL 编码文件名换回真名。配图已在磁盘上时不联网，平台票过期也能
    把对外数据修好；取不到的引用直接丢掉并计入搬运失败，绝不留挂图。
    """
    stats = {"_left": set()}
    hotlinks = 0
    for name, (aid, slug) in MAP.items():
        card = by_name.get(name)
        detail = seed.get(card["id"]) if card else None
        if not detail or not has_platform_ref(detail):
            continue
        seed[card["id"]] = walk_images(detail, slug, "", stats)
        hotlinks += 1
        print("-- %-22s 搬运没搬干净的平台图片引用" % name)
    for pid in seed:
        seed[pid] = walk_names(seed[pid], stats)
    if stats.get("文件名解码"):
        print("-- URL 编码文件名换回真名：%d 处" % stats["文件名解码"])
    fold_stats(totals, stats)
    return hotlinks


def _authored_ids(seed):
    """种子里来自手写稿的键（靠 source.authored 标记认），两种运行模式的统计口径都取它。"""
    return {k for k, v in seed.items() if (v.get("source") or {}).get("authored")}


def main():
    dry = "--dry" in sys.argv
    only_authored = "--authored-only" in sys.argv
    ticket = os.environ.get("SQ_TICKET", "").strip()
    if not ticket and not only_authored:
        sys.exit("缺少环境变量 SQ_TICKET（平台登录票，只经环境变量传，不写文件）")
    with open(os.path.join(DATA_DIR, "projects.json"), encoding="utf-8") as f:
        by_name = {p["name"]: p for p in json.load(f)}

    totals = {"图片": 0, "字节": 0, "残留": 0, "空详情": 0, "跳过": 0, "搬运失败": 0}
    seed = {}
    if only_authored:
        # 离线只并手写稿：平台票过期时补/改单个案例，不必重新拉全部平台详情
        with open(SEED_FILE, encoding="utf-8") as f:
            seed = json.load(f)
        print("--authored-only：以现有种子（%d 键）为底，只并入手写稿" % len(seed))
        localize_seed(by_name, seed, totals)
    else:
        import_platform(by_name, seed, totals, ticket, dry)
    import_authored(by_name, seed, totals)
    authored = len(_authored_ids(seed))

    print("\n合计：%d 个案例详情（平台 %d｜手写 %d）｜搬运图片 %d 张 %.1f MB"
          "｜清洗残留 %d｜空详情 %d｜跳过 %d｜取不到丢弃的配图 %d" % (
              len(seed), len(seed) - authored, authored,
              totals["图片"], totals["字节"] / 1048576.0,
              totals["残留"], totals["空详情"], totals["跳过"], totals["搬运失败"]))
    if totals["残留"]:
        print("!! 仍有残留，先补清洗表再落盘")
        return
    if totals["搬运失败"]:
        print("!! 有配图取不到（引用已丢弃，不会留挂图），下次带票重跑会自动补回")
    if dry:
        print("--dry：未写文件")
        return
    with open(SEED_FILE, "w", encoding="utf-8") as f:
        json.dump(seed, f, ensure_ascii=False, indent=1)
    print("已写入 %s（%d 键）" % (SEED_FILE, len(seed)))


if __name__ == "__main__":
    main()
