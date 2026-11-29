# -*- coding: utf-8 -*-
"""门户展示域（R5 自 app.py 拆出）：外观配置、项目卡 CRUD、案例分类 CRUD、探活心跳。

一个变更理由：首页对外呈现什么、怎么归组、活不活着。项目卡后台异步心跳、
保存后异步复测（不阻塞响应）的行为保持与拆分前一致。
分类是数据不是常量：卡片挂 category（分类 id），改名不迁移、删分类只解绑。
"""
import time
import secrets
import threading
from datetime import datetime
from urllib.parse import urlparse
import requests
from requests.packages.urllib3.exceptions import InsecureRequestWarning
requests.packages.urllib3.disable_warnings(InsecureRequestWarning)
from flask import Blueprint, request, jsonify

from core import (CONFIG_FILE, DEFAULT_CONFIG,
                  save_json, get_config, get_projects, save_projects,
                  get_categories, save_categories, upsert_by_id, remove_by_id, require_admin)

bp = Blueprint("portal", __name__)


def _request_probe(url, method, timeout=15):
    """发一次探测请求，返回 (ok, status, err)。

    ok=服务可用（非 5xx 响应，或 SSL 证书告警但可达）；
    status=HTTP 状态码（无响应时为 None）；err=失败/告警归类的短标记。
    调用方各自决定策略差异：check_alive 对 5xx 换方法重试，probe_url 立即返回。
    """
    try:
        r = requests.request(
            method, url,
            timeout=(5, timeout),  # (connect, read)
            headers={"User-Agent": "Heartbeat/1.0"},
            verify=False,
            allow_redirects=True,
        )
        return r.status_code < 500, r.status_code, None
    except requests.exceptions.SSLError:
        # SSL 证书问题但服务在运行
        return True, None, "ssl"
    except requests.exceptions.ConnectionError:
        return False, None, "conn"
    except requests.exceptions.Timeout:
        return False, None, "timeout"
    except Exception as e:
        return False, None, str(e)[:160]


def check_alive(url, timeout=15):
    """宽松心跳检测：服务只要能建立连接并返回非 5xx 状态即视为在线。"""
    if not url:
        return False
    # 先尝试 HEAD（轻量），失败再回退 GET
    for method in ("HEAD", "GET"):
        ok, _status, _err = _request_probe(url, method, timeout)
        if ok:
            return True
    return False


def heartbeat_all():
    projects = get_projects()
    changed = False
    for p in projects:
        was_alive = p.get("alive", False)
        # 优先使用独立的心跳检测地址，回退到访问地址
        check_url = p.get("heartbeatUrl") or p.get("url") or ""
        is_alive = check_alive(check_url)
        p["alive"] = is_alive
        p["last_check"] = datetime.now().isoformat()
        if was_alive != is_alive:
            changed = True
    save_projects(projects)
    return changed


def heartbeat_loop():
    while True:
        try:
            heartbeat_all()
        except Exception as e:
            print("heartbeat error:", e)
        time.sleep(60)


def start_heartbeat():
    """启动后台心跳线程（app.py 装配时调用一次）。"""
    threading.Thread(target=heartbeat_loop, daemon=True).start()


def probe_url(url, timeout=15):
    """详细探测：返回 {alive, status, error}，供后台"测试连接"按钮实时反馈。"""
    if not url:
        return {"alive": False, "status": None, "error": "地址为空"}
    last_err = None
    for method in ("HEAD", "GET"):
        ok, status, err = _request_probe(url, method, timeout)
        if ok:
            if err == "ssl":
                return {"alive": True, "status": None, "error": "SSL 证书告警，但服务可达"}
            return {"alive": True, "status": status, "error": None}
        if status is not None:
            # 拿到了响应但 5xx：服务在运行且异常，换方法也无意义，立即返回
            return {"alive": False, "status": status,
                    "error": "服务返回 %d（5xx 视为异常）" % status}
        if err == "conn":
            last_err = "无法建立连接（地址不可达 / 端口未监听 / 服务器无法回环访问本机公网地址）"
        elif err == "timeout":
            last_err = "连接超时（服务器在该地址上无响应）"
        else:
            last_err = err
    return {"alive": False, "status": None, "error": last_err or "未知错误"}


@bp.route("/api/config", methods=["GET"])
def api_config():
    return jsonify(get_config())


@bp.route("/api/admin/config", methods=["POST"])
@require_admin
def api_admin_config():
    payload = request.get_json(force=True) or {}
    cfg = get_config()
    cfg.update({k: v for k, v in payload.items() if k in ("title", "accent", "canvas")})
    save_json(CONFIG_FILE, cfg)
    return jsonify(cfg)


@bp.route("/api/admin/config/reset", methods=["POST"])
@require_admin
def api_admin_config_reset():
    """恢复默认外观配置（把标题/主色/背景重置回内置默认值），供管理员改坏外观时一键救急。"""
    cfg = dict(DEFAULT_CONFIG)
    save_json(CONFIG_FILE, cfg)
    return jsonify(cfg)


@bp.route("/api/projects", methods=["GET"])
def api_projects():
    return jsonify(get_projects())


def _category_counts():
    """各分类下的案例数（空串=未挂分类）。读一次项目表，公开端点与后台面板共用。"""
    counts = {}
    for p in get_projects():
        cid = p.get("category") or ""
        counts[cid] = counts.get(cid, 0) + 1
    return counts


@bp.route("/api/categories", methods=["GET"])
def api_categories():
    """案例分类：对外分区展示与后台维护面板读同一份数据，带每类案例数，前端不再自己数。"""
    counts = _category_counts()
    return jsonify({"categories": [dict(c, count=counts.get(c["id"], 0)) for c in get_categories()]})


@bp.route("/api/admin/projects", methods=["GET", "POST"])
@require_admin
def api_admin_projects():
    if request.method == "GET":
        return jsonify(get_projects())

    payload = request.get_json(force=True) or {}
    projects = get_projects()

    proj = {
        "id": payload.get("id") or secrets.token_hex(8),
        "name": (payload.get("name") or "").strip(),
        "role": (payload.get("role") or "").strip(),
        "desc": (payload.get("desc") or "").strip(),
        "url": (payload.get("url") or "").strip(),
        "heartbeatUrl": (payload.get("heartbeatUrl") or "").strip(),
        "image": (payload.get("image") or "").strip(),
        "caps": [c.strip() for c in payload.get("caps", []) if c.strip()],
        "color": (payload.get("color") or "blue").strip(),
        "emoji": (payload.get("emoji") or "").strip(),
        # 分类只挂 id（改名零迁移）；scene 关联企业架构图的场景 id，可留空
        "category": (payload.get("category") or "").strip(),
        "scene": (payload.get("scene") or "").strip(),
        "alive": False,
        "last_check": datetime.now().isoformat(),
    }
    if not proj["name"] or not proj["url"]:
        return jsonify({"error": "name and url are required"}), 400

    # 验证 URL 基本格式
    try:
        parsed = urlparse(proj["url"])
        if not parsed.scheme or not parsed.netloc:
            raise ValueError("invalid url")
    except Exception:
        return jsonify({"error": "invalid url"}), 400

    # 保存时不阻塞等待心跳，返回后由后台异步检测
    proj["alive"] = False

    save_projects(upsert_by_id(projects, proj))
    # 异步触发一次心跳检测，让前端尽快看到最新状态，但不阻塞保存响应
    threading.Thread(target=lambda: (time.sleep(1), heartbeat_all()), daemon=True).start()
    return jsonify(get_projects())


@bp.route("/api/admin/projects/<pid>", methods=["DELETE"])
@require_admin
def api_admin_delete_project(pid):
    projects = remove_by_id(get_projects(), pid)
    save_projects(projects)
    return jsonify(projects)


@bp.route("/api/admin/categories", methods=["POST"])
@require_admin
def api_admin_categories():
    """新增或修改分类（按 id upsert）。id 一经生成即固定：改名只动 label，卡片挂的是 id，无需迁移。"""
    payload = request.get_json(force=True) or {}
    label = (payload.get("label") or "").strip()
    if not label:
        return jsonify({"error": "label is required"}), 400
    try:
        order = int(payload.get("order") or 100)
    except (TypeError, ValueError):
        return jsonify({"error": "order must be an integer"}), 400
    cat = {
        "id": (payload.get("id") or "").strip() or secrets.token_hex(8),
        "label": label,
        "desc": (payload.get("desc") or "").strip(),
        "emoji": (payload.get("emoji") or "📁").strip(),
        "color": (payload.get("color") or "#3b82f6").strip(),
        "order": order,
    }
    rows = upsert_by_id(get_categories(), cat)
    save_categories(rows)
    return jsonify({"categories": rows})


@bp.route("/api/admin/categories/<cid>", methods=["DELETE"])
@require_admin
def api_admin_delete_category(cid):
    """删分类只解绑不删案例：卡片挂不上分类时前端归入「未分类」，永不因删分类丢内容。"""
    rows = remove_by_id(get_categories(), cid)
    save_categories(rows)
    detached = sum(1 for p in get_projects() if p.get("category") == cid)
    return jsonify({"categories": rows, "detached": detached})


@bp.route("/api/admin/heartbeat", methods=["POST"])
@require_admin
def api_admin_heartbeat():
    heartbeat_all()
    return jsonify(get_projects())


@bp.route("/api/admin/probe", methods=["POST"])
@require_admin
def api_admin_probe():
    payload = request.get_json(force=True) or {}
    url = (payload.get("url") or "").strip()
    return jsonify(probe_url(url))
