# -*- coding: utf-8 -*-
"""案例详情导入脚本（A15/A16）离线单测：平台稿清洗 + 手写稿并入。

验的是「出厂种子里到底会留下什么」这条对外契约：
- 平台稿：口令、底层模型名、旧机器地址必须被洗掉，图片必须落成本地相对路径；
- 手写稿（docs/case_import/authored/）：按案例卡名称找到卡片 id 后并入，同键覆盖平台稿，
  未知字段丢弃，找不到卡片或清洗仍有残留都要计入失败，不产出种子；
- 仓库里真实的手写稿（深澜能源）必须能对上卡片、配图文件必须在磁盘上。

不发网络请求：fetch_detail / download 全部打桩。
运行：py tests/test_case_import.py
"""
import importlib.util
import json
import os
import re
import sys
import tempfile

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
os.chdir(_ROOT)

_SPEC = importlib.util.spec_from_file_location(
    "import_case_details",
    os.path.join(_ROOT, "docs", "case_import", "import_case_details.py"))
imp = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(imp)

PASS, FAIL = 0, 0

# 仓库真实的跳过名单要在打桩前抄一份（下面的用例会把 imp.SKIP 换成测试数据）
REPO_SKIP = dict(imp.SKIP)


def check(name, cond, extra=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        print("  ok  -", name)
    else:
        FAIL += 1
        print("  FAIL-", name, extra)


def new_totals():
    return {"图片": 0, "字节": 0, "残留": 0, "空详情": 0, "跳过": 0}


def img_refs(node, out):
    """收集详情里所有本地图片引用（含正文内联的 markdown 图）。"""
    if isinstance(node, str):
        out.update(re.findall(r"/uploads/[^\"'\s)<>]+", node))
    elif isinstance(node, list):
        for v in node:
            img_refs(v, out)
    elif isinstance(node, dict):
        for v in node.values():
            img_refs(v, out)
    return out


CARDS = {
    "甲项目": {"id": "a" * 16, "name": "甲项目", "url": "http://47.115.223.159:8801"},
    "乙项目": {"id": "b" * 16, "name": "乙项目", "url": ""},
    "丙项目": {"id": "c" * 16, "name": "丙项目", "url": "http://47.115.223.159:8803"},
    "丁项目": {"id": "d" * 16, "name": "丁项目", "url": "http://47.115.223.159:8804"},
}

# ── 平台稿：清洗 + 搬运 ─────────────────────────────────────────────────────
PLATFORM = {
    "555": {
        "coreFeatures": [{"title": "知识问答",
                          "description": "用 qwen-plus 回答，浏览器访问 http://180.127.11.169:8805 进入，"
                                         "账号 admin、初始密码 TestPass1 登录",
                          "highlights": ["引用可追溯"],
                          "image": "https://agents.suqiaoai.com/api/file/store/store/pic1.png"}],
        "operationInstructions": "1. 打开 http://180.127.11.169:8805\n2. admin / TestPass1 登录\n"
                                 "【界面预览】\n![](https://agents.suqiaoai.com/api/file/store/pic3.png)"
                                 "\n▲ 数据看板",
        "applicationScenarios": [{"title": "售前答疑", "description": "客户问题即时回答",
                                  "coreValue": "减少人工",
                                  "image": "https://suqiaoai.oss-cn-guangzhou.aliyuncs.com/files/pic2.png"}],
        "coverImage": "https://agents.suqiaoai.com/api/file/store/pic0.png",
        "descriptionImages": [],
    },
    "666": {"coreFeatures": [], "applicationScenarios": [], "operationInstructions": ""},
}

imp.MAP = {"甲项目": ("555", "jia"), "丙项目": ("666", "bing"),
           "丁项目": ("777", "ding"), "不存在的项目": ("999", "none")}
imp.SKIP = {"丁项目": "平台稿是模板批量生成的上游功能罗列"}
imp.fetch_detail = lambda aid, ticket: json.loads(json.dumps(PLATFORM[aid]))
imp.download = lambda urls, dest, ticket: (2048, False)

seed, totals = {}, new_totals()
merged = imp.import_platform(CARDS, seed, totals, "ticket", dry=False)

text = json.dumps(seed, ensure_ascii=False)
check("平台稿按卡片 id 落键", list(seed) == [CARDS["甲项目"]["id"]], list(seed))
check("平台稿并入条数不含空详情与跳过", merged == 1, merged)
check("SKIP 名单不入种子", CARDS["丁项目"]["id"] not in seed and totals["跳过"] == 1, totals)
check("模型名被洗成能力描述", "qwen" not in text and "大模型" in text)
check("旧机器地址换成卡片地址", "180.127.11.169" not in text
      and text.count(CARDS["甲项目"]["url"]) >= 2, text[:200])
check("演示口令不外泄", "TestPass1" not in text and "口令见交付说明" in text)
check("平台图片改成本地相对路径",
      seed[CARDS["甲项目"]["id"]]["coverImage"] == "/uploads/case/jia/pic0.png",
      seed[CARDS["甲项目"]["id"]]["coverImage"])
check("OSS 直读域也搬运",
      seed[CARDS["甲项目"]["id"]]["applicationScenarios"][0]["image"] == "/uploads/case/jia/pic2.png")
check("溯源记下平台 agent", seed[CARDS["甲项目"]["id"]]["source"] == {"platform_agent": "555"})
check("空详情只计数不入种子", totals["空详情"] == 1 and CARDS["丙项目"]["id"] not in seed)
check("卡片缺失不炸只跳过", "不存在的项目" not in text)
check("清洗后残留归零", totals["残留"] == 0, totals)
check("正文内联的平台图也搬成本地路径",
      "/uploads/case/jia/pic3.png" in seed[CARDS["甲项目"]["id"]]["operationInstructions"]
      and "suqiaoai" not in json.dumps(seed, ensure_ascii=False),
      seed[CARDS["甲项目"]["id"]]["operationInstructions"][-80:])
check("搬运张数按引用统计", totals["图片"] == 4, totals["图片"])

# ── 手写稿：并入、覆盖、校验 ───────────────────────────────────────────────
_TMP = tempfile.mkdtemp(prefix="case_import_authored_")
AUTH = os.path.join(_TMP, "authored")
os.makedirs(AUTH)
imp.AUTHORED_DIR = AUTH


def authored(fname, doc):
    with open(os.path.join(AUTH, fname), "w", encoding="utf-8") as f:
        json.dump(doc, f, ensure_ascii=False)


authored("ok.json", {"case": "乙项目", "detail": {
    "coreFeatures": [{"title": "越限报警", "description": "访问 {CARD_URL} 查看实时报警台账",
                      "highlights": ["阈值"], "image": "/uploads/case/ems/alarm.png"}],
    "applicationScenarios": [{"title": "分级考核", "description": "下钻到回路", "coreValue": "考核有据"}],
    "operationInstructions": "1. 用演示账号登录（口令见交付说明）\n2. 打开数据看板",
    "coverImage": "/uploads/case/ems/board.png",
    "descriptionImages": ["/uploads/case/ems/alarm.png"],
    "bogusField": {"x": 1}}})
authored("override.json", {"case": "甲项目", "detail": {
    "coreFeatures": [{"title": "手写覆盖稿", "description": "以实测界面为准"}]}})
authored("leak.json", {"case": "丙项目", "detail": {
    "coreFeatures": [{"title": "缺陷检测", "description": "登录 admin / TestPass2 后查看"}]}})
authored("ghost.json", {"case": "查无此卡", "detail": {"coreFeatures": [{"title": "x"}]}})
authored("hotlink.json", {"case": "丁项目", "detail": {
    "coreFeatures": [{"title": "配图", "description": "界面如图",
                      "image": "https://agents.suqiaoai.com/api/file/store/pic9.png"}]}})

seed2, totals2 = {CARDS["甲项目"]["id"]: {"coreFeatures": [{"title": "平台稿"}]}}, new_totals()
merged = imp.import_authored(CARDS, seed2, totals2)

jia, yi, bing = (seed2[CARDS[k]["id"]] for k in ("甲项目", "乙项目", "丙项目"))
check("手写稿按卡片名找到 id", CARDS["乙项目"]["id"] in seed2)
check("并入条数不含找不到卡片的那份", merged == 4, merged)
check("手写稿覆盖同键平台稿", jia["coreFeatures"][0]["title"] == "手写覆盖稿")
check("覆盖后记下手写来源", jia["source"] == {"authored": "override.json"})
check("未知字段丢弃", "bogusField" not in yi)
check("手写稿也过清洗表（口令与粘来的图片直链各计一处）", totals2["残留"] == 2, totals2)
check("泄漏口令的那条被拦下", "TestPass2" not in json.dumps(bing, ensure_ascii=False))
check("找不到卡片计入失败", "查无此卡" not in json.dumps(seed2, ensure_ascii=False))
check("无地址卡片的 {CARD_URL} 换成兜底话术",
      "演示地址（现场提供）" in yi["coreFeatures"][0]["description"],
      yi["coreFeatures"][0]["description"])
check("本地相对路径配图原样保留", yi["coverImage"] == "/uploads/case/ems/board.png")
check("手写稿不触发下载", totals2["图片"] == 0)

# ── 离线修复：种子里的直链搬运 + 编码文件名换回真名 ────────────────────────
imp.UPLOAD_ROOT = os.path.join(_TMP, "uploads", "case")
_JIA = os.path.join(imp.UPLOAD_ROOT, "jia")
os.makedirs(_JIA)
ENC = "1119-%E9%A6%96%E9%A1%B5.png"
with open(os.path.join(_JIA, ENC), "w", encoding="utf-8") as f:
    f.write("x")
seed4 = {CARDS["甲项目"]["id"]: {
    "coreFeatures": [{"title": "数据看板", "image": "/uploads/case/jia/" + ENC}],
    "operationInstructions": "打开首页\n"
                             "![首页](https://agents.suqiaoai.com/api/file/store/pic7.png)\n▲ 首页总览",
    "applicationScenarios": [], "coverImage": "store/d3ed4030.jpg", "descriptionImages": []}}
totals4 = new_totals()
imp.localize_seed(CARDS, seed4, totals4)
jia4 = seed4[CARDS["甲项目"]["id"]]
check("离线搬运正文内联直链",
      "/uploads/case/jia/pic7.png" in jia4["operationInstructions"]
      and "suqiaoai" not in json.dumps(jia4, ensure_ascii=False), jia4["operationInstructions"])
check("编辑器留下的裸文件键 store/x.jpg 也认",
      jia4["coverImage"] == "/uploads/case/jia/d3ed4030.jpg", jia4["coverImage"])
check("编码文件名换回真名",
      jia4["coreFeatures"][0]["image"] == "/uploads/case/jia/1119-首页.png",
      jia4["coreFeatures"][0]["image"])
check("磁盘上的旧编码名顺手改名",
      not os.path.exists(os.path.join(_JIA, ENC))
      and os.path.exists(os.path.join(_JIA, "1119-首页.png")))
check("离线修复同样归零残留", totals4["残留"] == 0, totals4)

# ── 仓库里真实的手写稿 ─────────────────────────────────────────────────────
imp.AUTHORED_DIR = os.path.join(_ROOT, "docs", "case_import", "authored")
with open(os.path.join(_ROOT, "data", "projects.json"), encoding="utf-8") as f:
    real_cards = {p["name"]: p for p in json.load(f)}
seed3, totals3 = {}, new_totals()
merged = imp.import_authored(real_cards, seed3, totals3)

check("仓库手写稿清洗无残留", totals3["残留"] == 0, totals3)
fanghe = real_cards.get("方盒沙箱 OpenSandbox")
check("方盒沙箱平台稿在跳过名单里", "方盒沙箱 OpenSandbox" in REPO_SKIP)
check("方盒沙箱卡片不给访问地址", fanghe is not None and not fanghe.get("url"),
      fanghe and fanghe.get("url"))
with open(os.path.join(_ROOT, "data", "case_details_seed.json"), encoding="utf-8") as f:
    shipped = json.load(f)
check("出厂种子里的方盒详情来自手写稿", fanghe is not None
      and shipped.get(fanghe["id"], {}).get("source") == {"authored": "fanghe.json"},
      fanghe and shipped.get(fanghe["id"], {}).get("source"))
check("仓库手写稿并入条数", merged == len([f for f in os.listdir(imp.AUTHORED_DIR)
                                     if f.endswith(".json")]), merged)
for fname in sorted(os.listdir(imp.AUTHORED_DIR)):
    if not fname.endswith(".json"):
        continue
    with open(os.path.join(imp.AUTHORED_DIR, fname), encoding="utf-8") as f:
        doc = json.load(f)
    card = real_cards.get(doc["case"])
    check("%s 对得上案例卡" % fname, card is not None, doc["case"])
    if not card:
        continue
    check("%s 已写进入厂种子" % fname, card["id"] in shipped)
    detail = seed3[card["id"]]
    check("%s 核心功能与场景齐备" % fname,
          len(detail["coreFeatures"]) == 4 and len(detail["applicationScenarios"]) == 4,
          (len(detail["coreFeatures"]), len(detail["applicationScenarios"])))
    check("%s 操作说明成段" % fname, len(detail["operationInstructions"]) >= 200,
          len(detail["operationInstructions"]))
    refs = [i["image"] for i in detail["coreFeatures"] + detail["applicationScenarios"] if i.get("image")]
    refs += [detail.get("coverImage")] + (detail.get("descriptionImages") or [])
    missing = [r for r in refs if r and not os.path.exists(
        os.path.join(_ROOT, "data", *r.strip("/").split("/")))]
    check("%s 配图文件都在磁盘上" % fname, not missing, missing)
    body = json.dumps(detail, ensure_ascii=False)
    check("%s 正文无内部字样" % fname, not imp.FORBID.search(imp.PLATFORM_IMG.sub("", body)))

# ── 出厂种子的图片引用：必须全是本地路径且文件在磁盘上（挂图客户一眼就看出来）──
check("出厂种子的图片引用都已搬到本地",
      not any(imp.has_platform_ref(d) for d in shipped.values()))
refs = img_refs(shipped, set())
gone = [r for r in refs if not os.path.exists(os.path.join(_ROOT, "data", *r.strip("/").split("/")))]
check("出厂种子引用的图都在磁盘上（%d 张）" % len(refs), not gone, gone[:3])

print("\ncase_import: %d passed, %d failed" % (PASS, FAIL))
sys.exit(1 if FAIL else 0)
