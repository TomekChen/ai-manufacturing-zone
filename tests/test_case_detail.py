# -*- coding: utf-8 -*-
"""案例详情域（A15）单测：种子回落 / 后台覆盖优先 / 详情索引 / 对外字段裁剪 / 入参校验。

验的是「客户点开设详情能看到什么」这条对外契约本身：
- 没后台记录时读得出出厂种子（换机器部署不空窗）；
- 后台改过即刻生效，改回与种子一致就不再占用运行时记录；
- source.* 这类内部溯源键不出网；
- 空壳记录不能让卡片亮起「查看详情」。

运行：py tests/test_case_detail.py
"""
import json
import os
import sys
import tempfile

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
os.chdir(_ROOT)

for mod in ("faiss", "bs4", "bs4.BeautifulSoup"):
    try:
        __import__(mod)
    except ImportError:
        sys.modules[mod] = type(sys)("fake_" + mod)
if "bs4" in sys.modules and not hasattr(sys.modules["bs4"], "BeautifulSoup"):
    sys.modules["bs4.BeautifulSoup"] = type(sys)("fake_bs")
    sys.modules["bs4"].BeautifulSoup = object

import app          # noqa: E402  装配后的 Flask 应用
import core  # noqa: E402
import case_detail as cd  # noqa: E402

_TMP = tempfile.mkdtemp(prefix="case_detail_test_")
cd._data_dir = _TMP

SEED = {
    "p-real": {
        "coverImage": "/uploads/case/demo/cover.png",
        "descriptionImages": ["/uploads/case/demo/a.png"],
        "coreFeatures": [{"title": "工单全生命周期", "description": "创建到结案线上化",
                          "highlights": ["扫码报工"], "image": "/uploads/case/demo/f1.png"}],
        "operationInstructions": "1. 打开系统\n2. 录入基础数据",
        "applicationScenarios": [{"title": "多品种小批量", "description": "排产频繁变更",
                                  "coreValue": "换型时间下降"}],
        "source": {"platform_agent": "580"},
    },
    "p-empty": {"coreFeatures": [], "applicationScenarios": [], "operationInstructions": "  "},
}
with open(os.path.join(_TMP, "case_details_seed.json"), "w", encoding="utf-8") as f:
    json.dump(SEED, f, ensure_ascii=False)

c = app.app.test_client()
PASS, FAIL = 0, 0


def check(name, cond, extra=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        print("  ok  -", name)
    else:
        FAIL += 1
        print("  FAIL-", name, extra)


TOKEN = core.hash_password(core.ADMIN_ACCOUNT + core.ADMIN_PASSWORD + core.SECRET_KEY)[:32]
AUTH = {"Authorization": "Bearer " + TOKEN}


def patched(detail):
    return c.post("/api/admin/case-details", json={"id": "p-real", "detail": detail}, headers=AUTH)


# ── 公开详情：种子回落 + 字段裁剪 ────────────────────────────────────────────
r = c.get("/api/cases/p-real/detail")
check("读得出出厂种子", r.status_code == 200, r.status_code)
body = r.get_json()
check("三块正文齐全", len(body["detail"]["coreFeatures"]) == 1
      and len(body["detail"]["applicationScenarios"]) == 1
      and body["detail"]["coreFeatures"][0]["highlights"] == ["扫码报工"]
      and body["detail"]["operationInstructions"].startswith("1. 打开系统"),
      json.dumps(body["detail"], ensure_ascii=False)[:160])
check("内部溯源键不出网", "source" not in body["detail"], body["detail"].keys())
check("图片是本地相对路径", str(body["detail"]["coverImage"]).startswith("/uploads/"),
      body["detail"]["coverImage"])

check("空壳记录视为无详情", c.get("/api/cases/p-empty/detail").status_code == 404)
check("没这份案例也是 404", c.get("/api/cases/nope/detail").status_code == 404)

# ── 详情索引：卡片据此决定亮不亮「查看详情」 ─────────────────────────────────
ids = c.get("/api/case-details").get_json()["ids"]
check("索引只列有内容的案例", ids == ["p-real"], ids)

# ── 后台覆盖优先，且改回种子即释放 ─────────────────────────────────────────
edited = json.loads(json.dumps(SEED["p-real"]))
edited["coreFeatures"][0]["description"] = "线上下方与报工"
check("后台保存成功", patched(edited).status_code == 200)
check("覆盖优先于种子", "线上下方与报工" in c.get("/api/cases/p-real/detail")
      .get_json()["detail"]["coreFeatures"][0]["description"])
check("运行时文件落在数据目录", os.path.exists(os.path.join(_TMP, "case_details.json")))
check("索引仍认这一条", c.get("/api/case-details").get_json()["ids"] == ["p-real"])
patched(SEED["p-real"])
check("改回种子后不再占用运行时记录",
      list(cd._book(cd._file())) == [], cd._book(cd._file()))
check("回落仍能读出详情", c.get("/api/cases/p-real/detail").status_code == 200)

# ── 入参校验 ────────────────────────────────────────────────────────────────
check("空详情拒收", patched({"coreFeatures": []}).status_code == 400)
check("缺 id 拒收", c.post("/api/admin/case-details", json={"detail": edited}, headers=AUTH).status_code == 400)
check("列表字段类型校验", patched({"coreFeatures": {"a": 1}}).status_code == 400)

# ── 鉴权 ────────────────────────────────────────────────────────────────────
check("后台列表要登录", c.get("/api/admin/case-details").status_code in (401, 403))
check("后台保存要登录", c.post("/api/admin/case-details", json={"id": "p-real", "detail": edited}).status_code in (401, 403))
admin = c.get("/api/admin/case-details", headers=AUTH)
check("后台列得出已改与种子", "details" in admin.get_json()
      and "seed_ids" in admin.get_json() and "p-real" in admin.get_json()["seed_ids"], admin.get_json())

print("\ncase_detail: %d passed, %d failed" % (PASS, FAIL))
sys.exit(1 if FAIL else 0)
