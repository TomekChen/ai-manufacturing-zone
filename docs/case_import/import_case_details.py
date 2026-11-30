# -*- coding: utf-8 -*-
"""案例详情导入（A15）：把速桥云智能体平台上已交付项目的详情页搬进专区。

为什么从平台搬：这些详情页（核心功能×4 / 操作说明 / 应用场景×4 / 封面与配图）是当初
逐项目截图、写文案、老板审过的成品，重新手写一遍既慢又容易和平台说法不一致，客户两边
一比就露馅。

三条硬规则（清洗表按此实现，脚本跑完会再扫一遍确认没有残留）：
1. 演示口令不外泄——正文里的 admin/密码 一律换成「口令见交付说明」，登录步骤保留；
2. 不暴露底层模型名——qwen / GPT / DeepSeek / 通义 / dashscope 等换成能力描述；
3. 不引用旧机器地址——180.127.11.169 一律替换成该案例卡自己的访问地址。

图片必须搬，不能热链：平台图 URL 不带登录态返回的是 129 字节的错误 JSON，客户打开就是
挂图。带票下载到 data/uploads/case/<slug>/，正文里改写成 /uploads/... 相对路径。
（uploads 不入 git，换机器部署后重跑本脚本即可，幂等。）

用法（票从环境变量读，绝不写进文件）：
    SQ_TICKET=<平台 ticket> python docs/case_import/import_case_details.py [--dry]
"""
import json
import os
import re
import sys
import urllib.request

BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DATA_DIR = os.path.join(BASE_DIR, "data")
UPLOAD_ROOT = os.path.join(DATA_DIR, "uploads", "case")
SEED_FILE = os.path.join(DATA_DIR, "case_details_seed.json")
API = "https://agents.suqiaoai.com"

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


def image_urls(raw):
    """平台图片地址 + 备用形态：同 id 在 store/ 与 files/ 两个前缀下都试一次。

    数据里存在 "api/file/store/store/<id>.png" 这种拼接畸形（详情页编辑器把相对路径又拼了
    一次前缀），单地址请求会拿到 129 字节的 JSON 错误体。
    """
    m = PLATFORM_IMG.match(raw)
    if not m:
        return []
    fname = os.path.basename(m.group(1).split("?")[0])
    base = "https://agents.suqiaoai.com/api/file/"
    return [raw, base + "store/" + fname, base + "files/" + fname,
            "https://suqiaoai.oss-cn-guangzhou.aliyuncs.com/" + m.group(1).split("?")[0]]


def clean_text(text, card_url, stats, overrides=()):
    if not isinstance(text, str) or not text:
        return text
    out = text
    for old, new in overrides:
        if old in out:
            out = out.replace(old, new)
            stats["整句改写"] = stats.get("整句改写", 0) + 1
    for label, rx, rep in CLEAN:
        out, n = rx.subn(rep.replace("{CARD_URL}", card_url), out)
        if n:
            stats[label] = stats.get(label, 0) + n
    for rx, rep in zip(TIDY, TIDY_REPL):
        out = rx.sub(rep, out)
    # 平台图片地址在 dry 阶段还没搬运，交给搬运步骤统计，不算文案残留
    scan = PLATFORM_IMG.sub("", out)
    for m in FORBID.finditer(scan):
        stats["残留"] = stats.get("残留", 0) + 1
        stats.setdefault("_left", set()).add(
            scan[max(0, m.start() - 28):m.end() + 16].replace("\n", "⏎"))
    return out


def walk_clean(node, card_url, stats, overrides=()):
    """递归清洗所有字符串叶子（键名不动，值里的文案才洗）。"""
    if isinstance(node, str):
        return clean_text(node, card_url, stats, overrides)
    if isinstance(node, list):
        return [walk_clean(v, card_url, stats, overrides) for v in node]
    if isinstance(node, dict):
        return {k: walk_clean(v, card_url, stats, overrides) for k, v in node.items()}
    return node


def walk_images(node, slug, ticket, stats):
    if isinstance(node, str):
        m = PLATFORM_IMG.match(node)
        if not m:
            if node.startswith("http") and "suqiaoai" in node:
                stats["未搬运图片"] = stats.get("未搬运图片", 0) + 1
            return node
        fname = os.path.basename(m.group(1).split("?")[0])
        dest = os.path.join(UPLOAD_ROOT, slug, fname)
        size, cached = download(image_urls(node), dest, ticket)
        stats["图片"] = stats.get("图片", 0) + (0 if cached else 1)
        stats["字节"] = stats.get("字节", 0) + size
        return "/uploads/case/%s/%s" % (slug, fname)
    if isinstance(node, list):
        return [walk_images(v, slug, ticket, stats) for v in node]
    if isinstance(node, dict):
        return {k: walk_images(v, slug, ticket, stats) for k, v in node.items()}
    return node


def main():
    ticket = os.environ.get("SQ_TICKET", "").strip()
    dry = "--dry" in sys.argv
    if not ticket:
        sys.exit("缺少环境变量 SQ_TICKET（平台登录票，只经环境变量传，不写文件）")
    with open(os.path.join(DATA_DIR, "projects.json"), encoding="utf-8") as f:
        by_name = {p["name"]: p for p in json.load(f)}

    seed = {}
    totals = {"图片": 0, "字节": 0, "残留": 0, "空详情": 0}
    for name, (aid, slug) in MAP.items():
        card = by_name.get(name)
        if not card:
            print("!! 案例卡不存在，跳过：%s" % name)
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
            totals["空详情"] += 1
            print("!! %-22s agent=%-4s 详情为空" % (name, aid))
            continue
        detail = walk_clean(detail, card.get("url") or "", stats,
                            [(o, r) for (oaid, o, r) in OVERRIDE if oaid == aid])
        if not dry:
            detail = walk_images(detail, slug, ticket, stats)
        seed[card["id"]] = detail
        for k in ("图片", "字节", "残留"):
            totals[k] += stats.get(k, 0)
        marks = " ".join("%s%d" % (k, v) for k, v in sorted(stats.items())
                         if k not in ("_left", "字节", "图片", "残留"))
        flag = ""
        for s in sorted(stats.get("_left", ()))[:3]:
            flag += "\n     ⚠残留 …%s…" % s
        print("%-22s agent=%-4s 核心%d 场景%d 图%d %s%s" % (
            name, aid, len(detail["coreFeatures"]), len(detail["applicationScenarios"]),
            stats.get("图片", 0), marks, flag))

    print("\n合计：%d 个案例详情｜搬运图片 %d 张 %.1f MB｜清洗残留 %d｜空详情 %d" % (
        len(seed), totals["图片"], totals["字节"] / 1048576.0,
        totals["残留"], totals["空详情"]))
    if totals["残留"]:
        print("!! 仍有残留，先补清洗表再落盘")
        return
    if dry:
        print("--dry：未写文件")
        return
    with open(SEED_FILE, "w", encoding="utf-8") as f:
        json.dump(seed, f, ensure_ascii=False, indent=1)
    print("已写入 %s（%d 键）" % (SEED_FILE, len(seed)))


if __name__ == "__main__":
    main()
