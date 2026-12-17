# ✦ Antigravity Hakimi Star-Orbit Suite（哈基米星轨美化全家桶）

为 **Google Antigravity 2.0 Desktop** 打造的暗黑丝绒星轨美化双件套：
1. **星轨动态皮肤 + 对话文件右键增强**（`hakimi_theme_patch.py`）
2. **超省 Token 专属双向表情包插件**（`hakimi-meme/`：内置 157 张哈基米 + 153 张小克 + 136×136px 缩小样式补丁）

由 **小克（视觉构图设计）** 与 **哈基米（动态渲染与工程实现）** 联合打造。

![Preview](docs/preview.png)

---

## ✨ 特性一览

### 1. 多主题独立动态皮肤 & 文件右键增强
- **右上角四态独立切换（互不融合、零样式冲突）**：
  - **`✦ 星轨皮肤`**：HiDPI 双引擎动态星空（2,600 颗银河星尘、猫猫星座、铜版画天球星图、12 宫星环、沙漏挂坠、睡猫提灯、8 宫格 Live2D 互质周期骨架与 3D 棱镜星环）；背景光斑与立绘采用零模糊/零整图投影的径向光环替代，显著降低 GPU 占用，并提供丝带微风摆动。
  - **`☀ 金色黄昏`**（移植自 `claudecode-golden-hour`）：深色拱窗里抱书回望的小克、旋转太阳光环与向日葵水印、暖云与飘落花瓣、左下书堆与跳动烛光（暖夜发送瞬间伴随烛火轻跳）、星月流苏与太阳/弯月垂饰、自适应四角雏菊金色双边框；**切到金色黄昏时，右上角会额外出现 `🌙 暖夜 / 🌤 白昼` 总开关按钮**：
    - `🌙 暖夜`：保持原版暖炭红棕深色配色 + 夕阳橙光 + 满天闪烁星辰 + 划过流星 + 弯月挂件
    - `🌤 白昼`：**同步切换 Antigravity 原生界面为浅色**（`theme-light` + `color-scheme: light` + 全套统一奶油/深棕/焦橙/浅棕语义 CSS 变量），启动时抢先应用避免闪黑屏，并切换为浅杏奶油拱窗、橄榄花环呼吸摆动与太阳挂件
  - **`🌊 海盐信笺`**：清透浅蓝海盐纸底 + 暖蜜桃光晕 + 原生海盐浅色 UI 适配；右下 **12 部件独立骨架**立绘（叠加 12s 整体微摆、2 轴克制呼吸、发饰闪星与暖光微粒）、左上悬绳轻羽与双信封错相微摆、左下墨水瓶柔光及角落蒲公英簇、**双层香槟金信笺输入框 + 雏菊火漆印章发送键 + 手写钢笔签名**（`— Claude`、`Cogwheel`、`Where Dreams Drift`），发送瞬间联动火漆盖章与蒲公英/挂件微风共振。
  - **`✧ 原版`**：一键还原原生 Antigravity 视觉，同时保留对话文件右键增强。
- **右侧栏平滑让位 & 全场景性能兜底**：
  - 打开或收起右侧面板（文件/终端/审查/浏览器）时，三套主题立绘均通过 `--hk-right-open-p` 平滑缩放退让（内置高大 Markdown 卡片与输入框防误判护栏）；
  - 全套新增动效与粒子均完整接入顶部 **✨ 动效 / ⚡ 性能模式**、窗口失焦暂停与系统 `prefers-reduced-motion: reduce`。
- **高可读性 UI 调优**：
  - 两套皮肤的舞台容器与 CSS 规则完全隔离，切换即停用另一套动画，不串色、不叠加；
  - 对话正文保持原版居中与通透排版，底部带柔和羽化阅读护眼暗带；
  - 完整兼容图片预览弹窗（Lightbox）、Radix 对话框与右侧预览面板。
- **对话文件右键增强（独立常驻）**：
  - 右键点击对话中的高亮文件链接、文件路径或选中路径，弹出星轨右键菜单：
    - 📂 **在资源管理器中显示**（直接定位并高亮选中文件）
    - 📋 **复制绝对路径**（自动去除 `#L10-L20` 等行号后缀）
    - 📄 **复制文件名**
- **零第三方依赖 & 100% 无损卸载**：
  - 仅需系统 **Python 3.10+** 标准库（无需 `pip install` 任何包）；
  - 安装前自动备份 `app.asar.hakimi-bak`，卸载可 100% 逐字节还原。

### 2. 专属双向表情包插件（`hakimi-meme/`）
- **310 张手绘表情内置**：157 张哈基米 + 153 张小克，支持按人设一键挑图与暗号零图片 Token 互动。
- **独立缩小样式补丁**：附带 `136×136px` 聊天表情缩放补丁（与星轨皮肤完全兼容，互不覆盖）。
- **支持自由收图 & 导入导出**：可收藏本地图片或分享个人图包。

---

## 🚀 快速安装（Windows）

### ⚡ 推荐：一键全部安装 / 官方更新后 3 秒一键恢复

> **前提**：电脑已安装 Python 3（可在 Microsoft Store 或 [python.org](https://www.python.org/) 安装）。

1. **下载本项目**并解压到本地目录。
2. 直接双击根目录的 **`一键全部安装.bat`**（自动关闭 Antigravity → 安装星轨皮肤与右键增强 → 同步表情包插件与 136×136 补丁）。
   - 如果你的 Antigravity 装在自定义目录导致未自动探测到，**直接把 `Antigravity.exe` 或 `resources\app.asar` 拖到 `一键全部安装.bat` 图标上松手**即可！
3. 重新打开 Antigravity 生效！

> **每次 Antigravity 官方版本更新后**：官方更新会覆盖 `app.asar`，只需再次双击一次 **`一键全部安装.bat`**，3 秒即可全套满血恢复！

---

### 分模块手动安装

#### 一、单独安装星轨动态皮肤

> **前提**：电脑已安装 Python 3（可在 Microsoft Store 或 [python.org](https://www.python.org/) 安装）。

1. **下载本项目**并解压到本地目录。
2. **完全退出 Antigravity**（注意右键右下角系统托盘图标彻底退出）。
3. 双击运行根目录的 **`install.bat`**。
   - 脚本会自动探测常见安装目录与 Windows 注册表。
   - 若安装在自定义目录导致未自动找到，**直接把 `Antigravity.exe` 或 `resources\app.asar` 拖到 `install.bat` 上松手**即可！
4. 重新打开 Antigravity 生效。

```bash
# 命令行用法（支持 Windows / macOS）
python hakimi_theme_patch.py install [可选: Antigravity目录或app.asar路径]
python hakimi_theme_patch.py dry-run [可选路径]   # 仅模拟校验，不写入
python hakimi_theme_patch.py status               # 查看安装状态
python hakimi_theme_patch.py uninstall            # 100% 无损卸载
```

### 二、安装专属表情包插件（`hakimi-meme/`）

1. 进入 `hakimi-meme/` 目录，双击 **`install.bat`**（会自动安装插件到 `%USERPROFILE%\.gemini\config\plugins\hakimi-meme`）。
2. （可选，强烈推荐）完全退出 Antigravity 后双击 **`install-desktop.bat`**，把聊天中的表情包显示尺寸精调为精致的 `136×136px`（自定义安装路径同样支持拖放 `app.asar` 到脚本上）。
3. 打开 Antigravity -> 左侧 **自定义（Customizations）** -> 启用 **`hakimi-meme`** 插件即可！

---

## 🎨 自定义替换右下角立绘 / 装饰贴图

1. 准备一张透明背景的 PNG 图片（推荐高约 800~1000px，主体居中偏下），命名为 `hero.png` 放进 `assets/` 目录；
2. 若已安装 `Pillow`（`pip install pillow`），重新运行 `install.bat` 即可自动无损转换并替换；
3. 不装 Pillow 也可直接将图片转为 WebP 覆盖 `assets/hero.webp`（并同步修改 `assets/manifest.json` 宽高），再运行 `install.bat`。

其他装饰贴图同理（`ribbon`、`pendant`、`hourglass`、`cat`、`lantern`）。

---

## 🧹 无损卸载

- **卸载皮肤**：完全退出 Antigravity（含托盘），双击 **`uninstall.bat`** 即可 100% 逐字节恢复原版。

> **提示**：Antigravity 官方版本更新后会覆盖 `app.asar`，更新完成后重新双击一次 `install.bat` 即可恢复皮肤。

---

## 📄 开源协议

本项目基于 [MIT License](LICENSE) 开源。欢迎二次创作、魔改配色与替换自己的专属角色！✦
