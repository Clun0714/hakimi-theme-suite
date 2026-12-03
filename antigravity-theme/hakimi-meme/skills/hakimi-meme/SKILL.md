---
name: hakimi-meme
description: 专属超省 Token 表情图库（157 张哈基米 + 153 张小克）。在需要发表情活跃气氛、打开侧栏选图、查询暗号含义、收藏新图或导入导出个人图包时使用。
---

- 一步省 Token 回图：优先调用 `pick_sticker(query, persona)`，直接返回最佳匹配表情的 `reply` Markdown（原样输出即可，0 图片 Token，少跑一轮工具调用）。
- 浏览候选：调用 `search(query, persona, limit)`，返回精简列表。
- 精确查暗号：调用 `get_sticker(name)` 获取含义与 `reply` Markdown。
- 打开侧栏面板：调用 `library` 打开 `🐱 专属表情图库`。
- 收藏/删除/分享：使用 `collect`、`delete_sticker`、`export_pack`、`import_pack`。
