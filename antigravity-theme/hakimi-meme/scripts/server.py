import base64
import json
import sys
from library import (
    BUILTIN, ROOT, MAX_IMAGE, MAX_PACK,
    connect, rows, lookup, search_compact, pick_best, save, thumb,
    export_pack, import_pack, read_limited,
)

URI = "ui://hakimi-meme/library.html"
MIME = "text/html;profile=mcp-app"


def tool(name, description, props=None, required=(), meta=None):
    schema = dict(type="object", properties=props or {}, required=list(required), additionalProperties=False)
    return dict(name=name, description=description, inputSchema=schema, **({"_meta": meta} if meta else {}))


ui_only = {"ui": {"visibility": ["app"]}}
S = {"type": "string"}
I = {"type": "integer"}

TOOLS = [
    tool(
        "library",
        "打开 🐱 专属表情图库（157 张哈基米 + 153 张小克）。",
        meta={"ui": {"resourceUri": URI}, "com.google.antigravity/ui": {"entrypoints": [{"type": "aux_pane", "title": "🐱 专属表情图库"}]}},
    ),
    tool(
        "pick_sticker",
        "【最省 Token 推荐】一步按情绪/关键词和角色人设(hakimi/xiaoke)挑出最贴合的表情，直接返回可输出的 reply Markdown（0 图片 Token）。",
        {"query": S, "persona": S},
    ),
    tool(
        "search",
        "按关键词、人设(hakimi/xiaoke/all)精简搜索候选表情暗号。",
        {"query": S, "persona": S, "limit": I},
    ),
    tool(
        "get_sticker",
        "按名称取得指定表情的暗号和可直接用于回复的 Markdown。",
        {"name": S},
        ["name"],
    ),
    tool(
        "collect",
        "应用户明确要求收藏指定本地图片。path 为本地绝对路径。",
        {"name": S, "path": S, "category": S, "keywords": S},
        ["name", "path"],
    ),
    tool("delete_sticker", "按完整名称删除个人收藏（内置表情受保护）。", {"name": S}, ["name"]),
    tool("export_pack", "把个人收藏导出为可分享 ZIP。"),
    tool("import_pack", "从本机 ZIP 导入 agy-meme 兼容图包。", {"path": S}, ["path"]),
    tool("list_ui", "选择器列表", meta=ui_only),
    tool("thumbnail", "获取预览缩略图", {"name": S}, ["name"], ui_only),
    tool("collect_upload", "上传收藏图片", {"name": S, "image": S, "preview": S, "category": S, "keywords": S}, ["name", "image"], ui_only),
    tool("import_upload", "上传导入图包", {"zip": S}, ["zip"], ui_only),
]


def decode(s, limit):
    if len(s) > 4 * ((limit + 2) // 3):
        raise ValueError("文件过大")
    return base64.b64decode(s, validate=True)


def invoke(name, a):
    db = connect()
    try:
        with db:
            if name == "library":
                return {"message": "已打开 🐱 专属表情图库。"}
            if name == "pick_sticker":
                return pick_best(db, a.get("query", ""), a.get("persona", "hakimi"))
            if name == "search":
                return search_compact(db, a.get("query", ""), a.get("persona", "hakimi"), int(a.get("limit", 10) or 10))
            if name == "list_ui":
                return {"stickers": rows(db, "all")}
            if name == "get_sticker":
                return lookup(db, a["name"])
            if name == "thumbnail":
                return {"url": thumb(db, a["name"])}
            if name == "delete_sticker":
                sticker = a["name"].strip()
                if sticker in BUILTIN:
                    raise ValueError("这张是内置表情，不能删除")
                if not sticker:
                    raise ValueError("请指定要删除的自定义表情全名")
                deleted = db.execute("DELETE FROM stickers WHERE name=?", (sticker,)).rowcount
                if not deleted:
                    raise ValueError("个人图库中没有这张表情")
                return {"deleted": True, "name": sticker}
            if name in ("collect", "collect_upload"):
                data = read_limited(a["path"], MAX_IMAGE) if name == "collect" else decode(a["image"], MAX_IMAGE)
                preview = decode(a["preview"], 256 * 1024) if a.get("preview") else None
                db.execute("BEGIN IMMEDIATE")
                added = save(db, a["name"], a.get("category", "自定义"), a.get("keywords", ""), data, preview)
                return {"added": added, "name": a["name"].strip()}
            if name == "export_pack":
                return export_pack(db)
            if name in ("import_pack", "import_upload"):
                data = read_limited(a["path"], MAX_PACK) if name == "import_pack" else decode(a["zip"], MAX_PACK)
                db.execute("BEGIN IMMEDIATE")
                return import_pack(db, data)
            raise ValueError("未知工具")
    finally:
        db.close()


def dispatch(req):
    method = req["method"]
    p = req.get("params", {})
    if method == "initialize":
        versions = ("2025-11-25", "2025-06-18", "2025-03-26", "2024-11-05")
        v = p.get("protocolVersion")
        return dict(
            protocolVersion=v if v in versions else versions[0],
            capabilities={"tools": {}, "resources": {}},
            serverInfo={"name": "hakimi-meme", "version": "1.0.0"},
        )
    if method == "ping":
        return {}
    if method == "tools/list":
        return {"tools": TOOLS}
    if method == "resources/list":
        return {"resources": [{"uri": URI, "name": "🐱 专属表情图库", "mimeType": MIME}]}
    if method == "resources/templates/list":
        return {"resourceTemplates": []}
    if method == "resources/read" and p["uri"] == URI:
        return {"contents": [{"uri": URI, "mimeType": MIME, "text": (ROOT / "scripts/panel.html").read_text("utf8")}]}
    if method == "tools/call":
        try:
            data = invoke(p["name"], p.get("arguments", {}))
            summary = data.get("message") or ("已加载预览" if "url" in data else json.dumps(data, ensure_ascii=False))
            return {"content": [{"type": "text", "text": summary}], "structuredContent": data}
        except Exception as e:
            return {"isError": True, "content": [{"type": "text", "text": str(e)}]}
    raise KeyError(method)


if __name__ == "__main__":
    for line in sys.stdin:
        req = {}
        try:
            req = json.loads(line)
            if "id" not in req:
                continue
            reply = {"result": dispatch(req)}
        except KeyError as e:
            reply = {"error": {"code": -32601, "message": str(e)}}
        except Exception as e:
            reply = {"error": {"code": -32603, "message": str(e)}}
        print(json.dumps({"jsonrpc": "2.0", "id": req.get("id"), **reply}, ensure_ascii=False), flush=True)
