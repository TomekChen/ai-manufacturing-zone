# -*- coding: utf-8 -*-
"""案例分类端点单测：公开读取 / 后台增删改 / 排序 / 删除不丢案例 / 项目卡挂分类落库。

分类是数据不是前端常量，所以这里验的是"改完立刻对外生效"这条能力本身。
运行：py tests/test_categories.py
"""
import os
import sys
import tempfile

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
os.chdir(_ROOT)

# 本机缺库兜底（faiss/bs4）
for mod in ("faiss", "bs4", "bs4.BeautifulSoup"):
    try:
        __import__(mod)
    except ImportError:
        sys.modules[mod] = type(sys)("fake_" + mod)
if "bs4" in sys.modules and not hasattr(sys.modules["bs4"], "BeautifulSoup"):
    sys.modules["bs4.BeautifulSoup"] = type(sys)("fake_bs")
    sys.modules["bs4"].BeautifulSoup = object

import app        # noqa: E402  装配后的 Flask 应用
import core       # noqa: E402  读写路径 patch 这一处即可（portal 不再持有文件名）
import portal     # noqa: E402

_TMP = tempfile.mkdtemp(prefix="categories_test_")
core.PROJECTS_FILE = os.path.join(_TMP, "projects.json")
core.CATEGORIES_FILE = os.path.join(_TMP, "categories.json")
# 保存项目会异步起心跳线程做真网络探测，测试里打桩掉，只验落库
portal.heartbeat_all = lambda: False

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


def cats():
    r = c.get("/api/categories")
    assert r.status_code == 200, r.status_code
    return r.get_json()["categories"]


def post_category(payload, headers=AUTH):
    return c.post("/api/admin/categories", json=payload, headers=headers)


def test_public_read():
    print("\n[categories 公开读取]")
    rows = cats()
    check("未登录也能读（对外分区要用）", len(rows) > 0)
    check("默认分类齐全", len(rows) == len(core.DEFAULT_CATEGORIES), str(len(rows)))
    orders = [r.get("order") for r in rows]
    check("按 order 升序返回", orders == sorted(orders), str(orders))
    check("每条带 count 字段", all("count" in r for r in rows))
    check("空库时计数为 0", all(r["count"] == 0 for r in rows))


def test_auth_and_validation():
    print("\n[categories 鉴权与校验]")
    r = post_category({"label": "越权分类"}, headers={})
    check("无 token 新增 401", r.status_code == 401, str(r.status_code))
    r = c.delete("/api/admin/categories/rd", headers={})
    check("无 token 删除 401", r.status_code == 401, str(r.status_code))
    r = post_category({"emoji": "🧪"})
    check("缺 label 400", r.status_code == 400, str(r.get_json()))
    r = post_category({"label": "排序坏值", "order": "abc"})
    check("order 非整数 400", r.status_code == 400, str(r.get_json()))
    check("校验失败不落盘", all(x["label"] != "排序坏值" for x in cats()))


def test_crud():
    print("\n[categories 增改删]")
    r = post_category({"label": "  仓储物流  ", "desc": " 仓内作业 ", "emoji": "🚚", "order": 55})
    body = r.get_json()
    check("新增 200", r.status_code == 200, str(body))
    new = [x for x in body["categories"] if x["label"] == "仓储物流"]
    check("落盘 1 条且字段清洗", len(new) == 1 and new[0]["desc"] == "仓内作业" and new[0]["id"], str(new))
    cid = new[0]["id"]
    rows = cats()
    check("对外立刻可见（无需重新发布）", any(x["id"] == cid for x in rows))
    idx = [x["id"] for x in rows].index(cid)
    check("按 order=55 插在供应与履约之后", rows[idx]["order"] == 55
          and rows[idx - 1]["order"] == 50, str([x["order"] for x in rows]))

    r = post_category({"id": cid, "label": "仓储与配送", "order": 55})
    row = [x for x in r.get_json()["categories"] if x["id"] == cid]
    check("同 id 是更新不是追加", len(row) == 1 and row[0]["label"] == "仓储与配送", str(row))
    check("改名后 id 不变（卡片挂的是 id）", row[0]["id"] == cid)

    r = c.delete("/api/admin/categories/" + cid, headers=AUTH)
    check("删除 200", r.status_code == 200, str(r.status_code))
    check("删除后不再出现", all(x["id"] != cid for x in cats()))
    check("删除返回解绑计数", r.get_json().get("detached") == 0, str(r.get_json()))
    r = c.delete("/api/admin/categories/不存在的id", headers=AUTH)
    check("删不存在的分类不报错且不改列表", r.status_code == 200
          and len(r.get_json()["categories"]) == len(core.DEFAULT_CATEGORIES), str(r.get_json()))


def test_projects_bind():
    print("\n[categories 案例卡绑定]")
    core.save_projects([
        {"id": "p1", "name": "工业视检", "url": "http://127.0.0.1:8090", "category": "qc"},
        {"id": "p2", "name": "老项目没打标", "url": "http://127.0.0.1:8810"},
    ])
    rows = {x["id"]: x for x in cats()}
    check("计数按卡片真实归组", rows["qc"]["count"] == 1 and rows["rd"]["count"] == 0,
          str({k: v["count"] for k, v in rows.items()}))
    untagged = [p for p in core.get_projects() if p.get("category") not in rows]
    check("没挂分类的卡归未分类（不丢卡）", len(untagged) == 1 and untagged[0]["id"] == "p2")

    r = c.post("/api/admin/projects", json={
        "id": "p1", "name": "工业视检", "role": "AI 缺陷检测", "desc": "产线视觉检测",
        "url": "http://47.115.223.159:8090", "category": "asset", "scene": "qa-visual",
    }, headers=AUTH)
    body = {p["id"]: p for p in r.get_json()}
    check("保存接口真正落 category（此前会被丢掉）",
          body["p1"]["category"] == "asset", str(body["p1"]))
    check("保存接口落 scene 交叉引用", body["p1"]["scene"] == "qa-visual", str(body["p1"]))
    check("编辑不丢未提交的旧字段", body["p2"]["name"] == "老项目没打标")

    r = c.post("/api/admin/projects", json={
        "name": "数联网关", "url": "http://47.115.223.159:8812",
        "category": "asset", "scene": "",
    }, headers=AUTH)
    added = [p for p in r.get_json() if p["name"] == "数联网关"]
    check("新增卡自动生成 id 并挂上分类", len(added) == 1 and added[0]["category"] == "asset")
    check("scene 留空存空串", added[0]["scene"] == "")

    r = c.post("/api/admin/projects", json={"name": "缺地址", "category": "asset"}, headers=AUTH)
    check("缺 url 仍 400", r.status_code == 400, str(r.status_code))


def test_reset_to_default():
    print("\n[categories 文件缺失回退]")
    if os.path.exists(core.CATEGORIES_FILE):
        os.remove(core.CATEGORIES_FILE)
    rows = cats()
    check("删掉文件即回退内置默认", len(rows) == len(core.DEFAULT_CATEGORIES), str(len(rows)))
    check("默认分类含研发设计/质量管理", any(r["label"] == "研发设计" for r in rows)
          and any(r["label"] == "质量管理" for r in rows))


if __name__ == "__main__":
    test_public_read()
    test_auth_and_validation()
    test_crud()
    test_projects_bind()
    test_reset_to_default()
    print("\ncategories: PASS=%d FAIL=%d" % (PASS, FAIL))
    sys.exit(1 if FAIL else 0)
