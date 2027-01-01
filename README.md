# Tern Plugins

三个自用的 [Tern](https://github.com/stencil-hq/tern) 插件。每个插件都有独立仓库，可以单独安装；这个仓库用 Git submodule 固定各插件的版本。

| [Codex Meter](https://github.com/Caph-dev/tern-codex-meter) | [Grok Build Meter](https://github.com/Caph-dev/tern-grok-build-meter) | [Flow Sync](https://github.com/Caph-dev/tern-flow-sync) |
| :--- | :--- | :--- |
| 状态栏 · 周额度、Token、缓存命中率和 Reset Bank | 状态栏 · 周额度、OMP 本机用量和估算费用 | 侧边栏 · 高亮已完成、尚未查看的标签页 |
| <img src="https://github.com/Caph-dev/tern-codex-meter/blob/main/screenshot.png?raw=true" alt="Codex 用量卡片与 Reset Bank" width="280"> | <img src="https://github.com/Caph-dev/tern-grok-build-meter/blob/main/screenshot.png?raw=true" alt="Grok Build 用量卡片与七天趋势" width="280"> | <img src="https://github.com/Caph-dev/tern-flow-sync/blob/main/screenshot.png?raw=true" alt="Flow Sync 在侧边栏高亮已完成的构建" width="212"> |

## 单独安装

确保终端可以运行 `tern` 和 `git`，然后只执行需要的命令：

```sh
tern plugin install https://github.com/Caph-dev/tern-codex-meter.git
tern plugin install https://github.com/Caph-dev/tern-grok-build-meter.git
tern plugin install https://github.com/Caph-dev/tern-flow-sync.git
```

两个 Meter 还需要 `python3`（3.9 或更高）和已登录对应订阅的 [Oh My Pi (OMP)](https://github.com/can1357/oh-my-pi)。安装后，在 Tern 的状态栏编辑器中添加 **Codex** 或 **Grok Build**，点击组件查看详情。Flow Sync 安装后直接作用于侧边栏。

用 `tern plugin list` 查看加载状态。更新时，在对应的安装命令末尾加 `--force`；这会替换已安装的插件副本。

## 获取整套固定版本

```sh
git clone --recurse-submodules https://github.com/Caph-dev/tern-plugins.git
cd tern-plugins
tern plugin install ./codex-meter
tern plugin install ./grok-build-meter
tern plugin install ./flow-sync
```

如果克隆时漏掉了 `--recurse-submodules`，或希望同步总仓库选定的新版本，在总仓库目录执行：

```sh
git pull --ff-only
git submodule update --init --recursive
```

同步源码不会自动更新 Tern 已安装的副本。重新执行对应的本地安装命令并加 `--force` 即可。

## 数据说明

两个 Meter 的额度来自 OMP 账号报告，Token 来自本机 OMP 会话，两者覆盖范围不同。卡片会显示完整账号邮箱，分享截图前请注意遮挡。各插件的数据口径、依赖和排查步骤见上面的独立仓库。
