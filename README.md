# Tern Plugins

五个自用的 [Tern](https://github.com/stencil-hq/tern) 插件。每个插件都有独立仓库，可以单独安装；这个仓库用 Git submodule 固定各插件的版本。

| [Codex Meter](https://github.com/Caph-dev/tern-codex-meter) | [Grok Meter](https://github.com/Caph-dev/tern-grok-build-meter) | [Antigravity Meter](https://github.com/Caph-dev/tern-antigravity-meter) |
| :--- | :--- | :--- |
| 周额度、Token、费用估算、可选跨设备同步和 Reset Bank | Grok 订阅等级、额度、产品消耗和 OMP 本机用量 | Gemini 5 小时额度、分组重置时间和近 7 天 Token |
| <img src="https://github.com/Caph-dev/tern-codex-meter/blob/main/screenshot.png?raw=true" alt="Codex 用量卡片与 Reset Bank" width="280"> | <img src="https://github.com/Caph-dev/tern-grok-build-meter/blob/main/screenshot.png?raw=true" alt="Grok Build 用量卡片与七天趋势" width="280"> | <img src="https://github.com/Caph-dev/tern-antigravity-meter/blob/main/screenshot.png?raw=true" alt="Antigravity 分组额度与本机用量" width="280"> |

| [Tern Plugin Updater](https://github.com/Caph-dev/tern-plugin-updater) | [Flow Sync](https://github.com/Caph-dev/tern-flow-sync) |
| :--- | :--- |
| 仅有可用更新时显示，支持查看日志、单独更新和全部更新 | 在侧边栏高亮已完成、尚未查看的标签页 |
| <img src="https://github.com/Caph-dev/tern-plugin-updater/blob/main/screenshot.png?raw=true" alt="插件更新卡片，使用示例版本演示两项待更新" width="340"> | <img src="https://github.com/Caph-dev/tern-flow-sync/blob/main/screenshot.png?raw=true" alt="Flow Sync 在侧边栏高亮已完成的构建" width="212"> |

## 单独安装

确保终端可以运行 `tern` 和 `git`，然后只执行需要的命令：

```sh
tern plugin install https://github.com/Caph-dev/tern-codex-meter.git
tern plugin install https://github.com/Caph-dev/tern-grok-build-meter.git
tern plugin install https://github.com/Caph-dev/tern-antigravity-meter.git
tern plugin install https://github.com/Caph-dev/tern-flow-sync.git
tern plugin install https://github.com/Caph-dev/tern-plugin-updater.git
```

三个 Meter 都需要 Python 3.9+（Windows 使用 `python.exe`，其他平台使用 `python3`）。安装后，在 Tern 的状态栏编辑器中添加对应组件，点击查看详情。

- **Codex** 和 **Grok**：在 [Oh My Pi (OMP)](https://github.com/can1357/oh-my-pi) 登录对应订阅。Grok 优先读取 `xai-oauth`，兼容 `cursor`。Grok Meter 可使用 OMP 登录授权向 Grok 查询订阅等级，详见[订阅查询与隐私](https://github.com/Caph-dev/tern-grok-build-meter#订阅查询与隐私)。
- **Antigravity**：在 [Antigravity CLI](https://antigravity.google/docs/cli/commands/usage/) 登录 Google 账号，确认 `agy usage --json` 能返回额度，无需 OMP。
- **Flow Sync**：安装后直接作用于侧边栏，无需 Python 或登录。
- **Tern Plugin Updater**：需要 Python 3.11+，支持 Windows 和 Unix 文件锁。在状态栏编辑器中添加「插件更新」。没有更新时图标隐藏，可在命令面板搜索「管理插件更新」。

用 `tern plugin list` 查看加载状态。更新器每 6 小时检查三个 Meter、Flow Sync 和自身的独立仓库，默认手动确认。从 1.2.0 起可以在卡片中更新管理器自身；此操作始终需要确认，批量更新时最后执行。旧版用户需在更新器的安装命令末尾加 `--force` 手动升级一次。

## 获取整套固定版本

```sh
git clone --recurse-submodules https://github.com/Caph-dev/tern-plugins.git
cd tern-plugins
tern plugin install ./codex-meter
tern plugin install ./grok-build-meter
tern plugin install ./antigravity-meter
tern plugin install ./flow-sync
tern plugin install ./tern-plugin-updater
```

如果克隆时漏掉了 `--recurse-submodules`，或希望同步总仓库选定的新版本，在总仓库目录执行：

```sh
git pull --ff-only
git submodule update --init --recursive
```

同步源码不会自动更新 Tern 已安装的副本。重新执行对应的本地安装命令并加 `--force` 即可。若要严格跟随总仓库固定的版本，请不要开启自动安装或从更新器升级到各仓库的最新版本。

## 兼容性检查

GitHub Actions 在推送和 Pull Request 时只运行 Windows 检查。macOS 不再排队使用 GitHub 托管机器。推送前，请在 Mac 上用 Python 3.11+ 从总仓库根目录运行：

```sh
python3 -I -B -X utf8 test_compat.py
```

请先确认所有子模块已初始化，且插件改动已提交到各自的仓库。测试会比较每个子模块的本地文件和它的 `HEAD`。本机检查不会向 GitHub 上报状态。

## 数据说明

额度来自对应账号的报告，Token 默认来自本机会话，两者覆盖范围不同。Codex Meter 可通过自建 [Tern Meter Sync](https://github.com/Caph-dev/tern-meter-sync) 汇总多台设备的本周期用量，默认关闭，详见[配对说明](https://github.com/Caph-dev/tern-codex-meter#跨设备同步可选)。Antigravity Meter 会合并 CLI 和桌面端记录。卡片会显示完整账号邮箱，分享截图前请注意遮挡。各插件的数据口径、依赖和排查步骤见上面的独立仓库。
