# ✦ Hakimi Theme Suite（星轨 · 金色黄昏 · 海盐信笺主题全家桶）

面向 **Google Antigravity 2.0 Desktop** 与 **Google Gemini（网页版 & Chrome/Edge PWA 独立窗口）** 的二次开发美化主题集合。

---

## 📁 目录结构

| 目录 | 适用端 | 核心特性 |
| :--- | :--- | :--- |
| [`antigravity-theme/`](antigravity-theme/) | **Google Antigravity 2.0 Desktop** | 四态独立切换（**`✦ 星轨皮肤` / `☀ 金色黄昏` / `🌊 海盐信笺` / `✧ 原版`**）+ 昼夜原生总开关（`🌙 暖夜` / `🌤 白昼`），海盐信笺含 12 部件立绘骨架、蒲公英与轻羽动效、双金线火漆信笺输入框与手写钢笔签名；支持 P1/P2 零滤镜降 GPU 优化、发送瞬间微交互及右侧分栏平滑让位（`--hk-right-open-p`），零依赖无损 ASAR 补丁 + 100% 逐字节卸载 |
| [`gemini-web-extension/`](gemini-web-extension/) | **Google Gemini 网页版 & Edge/Chrome PWA** | Manifest V3 浏览器扩展，完整移植紫色猫猫星轨动态主题并升级为 **五层星轨晶透毛玻璃版 v1.1.0**（2,600 颗 HiDPI 星尘、8 层互质骨架与零模糊光斑、L2 晶透 AI 回复卡配视口 6 卡片磨砂上限与代码块/表格零嵌套守卫、完整兼容 **Agent** 多气泡流、`--hk-bg-clarity` 独立胶囊/`Alt+Shift+C` 三档通透度调节、全表面毛玻璃、账号切换弹窗与 PWA 标题栏同步） |

---

## 🚀 快速使用

### 1. Antigravity 2.0 多主题补丁（`antigravity-theme/`）
1. **完全退出 Antigravity**（含右下角系统托盘）；
2. 双击 [`antigravity-theme/install.bat`](antigravity-theme/install.bat)（或 [`一键全部安装.bat`](antigravity-theme/%E4%B8%80%E9%94%AE%E5%85%A8%E9%83%A8%E5%AE%89%E8%A3%85.bat) 连同表情包插件一起安装）；
3. 重新打开 Antigravity，点右上角胶囊一键切换 **`✦ 星轨皮肤` / `☀ 金色黄昏`（含 `🌙 暖夜 · 🌤 白昼` 总开关）/ `🌊 海盐信笺` / `✧ 原版`**。

> 详细说明见 [`antigravity-theme/README.md`](antigravity-theme/README.md)。

### 2. Gemini 网页版 & PWA 星轨扩展（`gemini-web-extension/`）
1. 在 Chrome 打开 `chrome://extensions`（或 Edge 打开 `edge://extensions`），开启右上角 **「开发者模式」**；
2. 点击 **「加载已解压的扩展程序」**，选择本仓库的 `gemini-web-extension` 目录；
3. 打开 `https://gemini.google.com` 刷新即生效；可在浏览器菜单点击 **「应用 → 将此站点作为应用安装」** 变身无地址栏独立桌面窗口。

> 详细说明见 [`gemini-web-extension/README.md`](gemini-web-extension/README.md)。

---

## 🙏 致谢与许可

本项目基于以下开源作品进行二次创作与跨平台适配，原视觉美术素材版权归原作者所有：
- [qq13113013831-web/antigravity-hakimi-theme](https://github.com/qq13113013831-web/antigravity-hakimi-theme)（MIT）
- [qq13113013831-web/claudecode-golden-hour](https://github.com/qq13113013831-web/claudecode-golden-hour)（MIT）

本项目代码按 [MIT License](LICENSE) 开源。
