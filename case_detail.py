# -*- coding: utf-8 -*-
"""案例详情（A15）：客户点案例卡「查看详情」后看到的图文说明——即使服务已停也能看懂项目。

背景：案例卡只有一个链接和四行能力标签，服务停了的卡片点进去是白屏，客户只能理解为
「编的」。速桥云智能体平台上每个交付项目都有一份审过的详情页（核心功能/操作说明/应用场景），
本域把那批内容作为出厂种子引进来，前台用弹窗展示，卡片不再依赖服务是否在线。

数据来源单一：种子由 docs/case_import/import_case_details.py 从平台生成，入库前已把
演示口令、底层模型名、旧机器地址洗掉（脚本自带残留归零断言）。运行时的
data/case_details.json 只装后台改过的内容，用于线上一句话纠错，不必为改字重新部署。

存储：data/case_details.json —— {project_id: {coverImage, descriptionImages,
coreFeatures[], operationInstructions, applicationScenarios[]}}；没这份文件时回落到
data/case_details_seed.json（随部署包出厂的种子）。种子文件只读，永不写回。

图片走现成托管：/uploads/case/<slug>/xxx.png 由 webapp 的 /uploads/<path> 静态路由送出，
本模块不碰文件传输，只存相对路径。

Blueprint + 依赖注入（同 showcase/approval/listing 模式）：本模块不 import app，也不
import portal——卡片是否需要「查看详情」入口由本模块的公开索引接口自己回答，避免跨域互相引用。
app.py 装配时 init(data_dir, load_json, save_json, require_admin) 注入设施。
"""
import os

from flask import Blueprint, request, jsonify

bp = Blueprint("case_detail", __name__)

# 对外给的键（source.* 之类内部溯源键不出门）
PUBLIC_KEYS = ("coverImage", "descriptionImages", "coreFeatures",
               "operationInstructions", "applicationScenarios")

# 依赖注入槽（app.py 装配时填充）
_data_dir = None
_load_json = None
_save_json = None
_require_admin = None


def init(data_dir, load_json_fn, save_json_fn, require_admin_dec):
    global _data_dir, _load_json, _save_json, _require_admin
    _data_dir = data_dir
    _load_json = load_json_fn
    _save_json = save_json_fn
    _require_admin = require_admin_dec
    bp.add_url_rule("/api/cases/<pid>/detail", "api_case_detail",
                    view_func=_api_detail, methods=["GET"])
    bp.add_url_rule("/api/case-details", "api_case_detail_index",
                    view_func=_api_index, methods=["GET"])
    bp.add_url_rule("/api/admin/case-details", "api_admin_case_detail_list",
                    view_func=_require_admin(_api_admin_list), methods=["GET"])
    bp.add_url_rule("/api/admin/case-details", "api_admin_case_detail_set",
                    view_func=_require_admin(_api_admin_set), methods=["POST"])


def _file():
    return os.path.join(_data_dir, "case_details.json")


def _seed_file():
    """出厂种子（由导入脚本生成，随部署包放进 data/）：后台没改过时读它。"""
    return os.path.join(_data_dir, "case_details_seed.json")


def _book(path):
    book = _load_json(path, {}) or {}
    return book if isinstance(book, dict) else {}


def has_content(detail):
    """三块正文有一块非空才算有详情：空壳记录不该让卡片亮起「查看详情」。"""
    if not isinstance(detail, dict):
        return False
    return bool(detail.get("coreFeatures") or detail.get("applicationScenarios")
                or (detail.get("operationInstructions") or "").strip())


def read_detail(pid):
    """某案例的详情，后台改过的优先，否则用出厂种子；都没有返回 None。"""
    detail = _book(_file()).get(pid)
    if detail is None:
        detail = _book(_seed_file()).get(pid)
    return detail if has_content(detail) else None


def detail_index():
    """有详情的案例 id（前端据此决定卡片上亮不亮「查看详情」）。"""
    ids = set(k for k, v in _book(_file()).items() if has_content(v))
    ids |= set(k for k, v in _book(_seed_file()).items() if has_content(v))
    return sorted(ids)


def public_view(detail):
    return {k: detail.get(k) for k in PUBLIC_KEYS}


def set_detail(pid, detail):
    """后台保存某案例详情（整份覆盖）。返回校验后的详情，校验不过抛 ValueError。"""
    if not isinstance(detail, dict):
        raise ValueError("详情内容格式不正确")
    clean = {k: detail.get(k) for k in PUBLIC_KEYS}
    if not has_content(clean):
        raise ValueError("核心功能、操作说明、应用场景至少填一项")
    for key in ("coreFeatures", "applicationScenarios", "descriptionImages"):
        if not isinstance(clean.get(key) or [], list):
            raise ValueError("%s 必须是列表" % key)
    book = _book(_file())
    seed = _book(_seed_file()).get(pid)
    if seed is not None and clean == public_view(seed):
        book.pop(pid, None)  # 改回与种子一致就不再占用运行时记录
        _save_json(_file(), book)
        return clean
    book[pid] = clean
    _save_json(_file(), book)
    return clean


# ---------- 视图 ----------

def _api_detail(pid):
    detail = read_detail(pid)
    if detail is None:
        return jsonify({"error": "该案例暂无详情"}), 404
    return jsonify({"id": pid, "detail": public_view(detail)})


def _api_index():
    return jsonify({"ids": detail_index()})


def _api_admin_list():
    edited = {k: v for k, v in _book(_file()).items() if has_content(v)}
    seed = _book(_seed_file())
    return jsonify({"details": edited,
                    "seed_ids": sorted(k for k, v in seed.items() if has_content(v)),
                    "edited_ids": sorted(edited)})


def _api_admin_set():
    body = request.get_json(silent=True) or {}
    pid = (body.get("id") or "").strip()
    if not pid:
        return jsonify({"error": "缺少案例 id"}), 400
    try:
        detail = set_detail(pid, body.get("detail"))
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    return jsonify({"ok": True, "detail": detail})
