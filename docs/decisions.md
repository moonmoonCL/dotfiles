# 决策记录

带日期的决策日志，新条目追加在末尾。只记"决定了什么、为什么"，实现细节以代码和对应文档为准。

## 2026-07-04 清理孤儿并收编本地漂移文件

- 删除 `zoxide/` 空 stow 包：zoxide 实际由 `fish/.config/fish/config.fish` 的 `zoxide init fish | source` 接入，包从未进 `PACKAGES` 数组且无文件。
- 删除 `karabiner/.config/karabiner/switch_to_abc.sh`：输入法切换逻辑已被 `karabiner.json` 内联 `shell_command`（im-select）取代，无调用方。
- 将机器本地未跟踪文件收进 fish 包（`conf.d/yazi.fish` 定义 `yy`、`conf.d/opencode-background-subagents.fish`），消除新机器上 `abbr y yy` 失效的漂移风险。

原则：孤儿文件会误导未来的维护判断；`abbr` 依赖的东西必须随包入库。

## 2026-07-05 stow 目录折叠事故 → 全线 `--no-folding`

不加 `--no-folding` 时，目标目录尚不存在则 stow 把整个目录折叠成一条指向仓库的软链，程序随后把运行时数据写进仓库（codex 的 sqlite/日志曾因此污染 git）。修复：`install.sh` 与手动 restow 一律 `stow --no-folding -R`，只对文件建链接、目录一律真实目录。见 [stow-and-install.md](stow-and-install.md)。

## 2026-09-30 双平台单仓库改造（linux 分支）

在 Pop!_OS 上复刻 macOS 终端体验，单仓库单历史：平台差异在安装时消化（`install.sh` 按平台选包）+ 少量运行时守卫，而不是拆两个仓库人肉同步。

- Brewfile 剪枝拆分：两平台共用 CLI 在 `Brewfile`，mac-only tap/cask 移入 `Brewfile.macos`。
- 路径归一：gitconfig credential helper 去 `/opt/homebrew` 绝对路径；tmux 删写死的 `default-shell`；剪贴板 `if-shell` 选 pbcopy/wl-copy/xclip。
- 新包：`kitty`（Ghostty 平替）、`keyd/default.conf`（Karabiner 平替，不走 stow）、`mise/.config/mise/config.toml.example`（工具版本锚，仅示例）。
- CI 冒烟闸门：macos+ubuntu 矩阵跑 fish 语法、install.sh dry-run + 实装、fish 启动、tmux 解析；nvim headless 先非阻塞。
- 平台专属内容只允许两种形态：独立 stow 包（另一平台不链接），或共享文件内运行时守卫且守卫另一半保持原行为。

## 2026-11-10 `~/.ssh/config` 纳入 stow（ssh 包，Darwin 专属）

`gitconfig` 的 `insteadOf` 把 https 地址重写为 SSH，github:22 直连被限速导致 SwiftPM 拉依赖卡死。保留 insteadOf（https 凭证链依赖 gh），在 `~/.ssh/config` 加 `ProxyCommand nc -X 5 -x 127.0.0.1:7890` 走 Clash，配置收入 `ssh/` 包消除重装漂移。验证：`ssh -T git@github.com` 经代理 5.4s 认证成功。

## 2026-11-11 精简仓库：llmdoc → docs，移除 agent 配置与通知包

- llmdoc 体系（must/overview/architecture/guides/reference/memory 六层目录）对这个规模的仓库太重，降级为一个独立 `AGENTS.md`（不 @import）+ `docs/` 三份文档（stow-and-install / terminal-integration / decisions）。`CLAUDE.md` 变为指向 `AGENTS.md` 的软链，单一来源。
- 移除 `claude/`、`codex/`、`opencode/` stow 包：全局 agent 配置（`~/.claude/CLAUDE.md` 等）在别处统一管理，本仓库不再负责分发入口文件；但 `agent-rules/` 包保留——外部全局配置 `@import` 了它 stow 出的 `~/.config/agent-rules/comment-policy.md`，是唯一仍被外部引用的仓库内容。
- 移除 `agent-notify/` 包（`~/.local/bin/agent-notify`）：桌面通知的接线在机器本地的 agent hook（ccswitch 管理），脚本在本仓库无调用方；终端内的 tmux 黄名兜底不受影响。
- 拉取后的一次性迁移自动化为 `scripts/cleanup-removed-packages.sh`（install.sh 非 dry-run 时自动调用）：清理四个包遗留的悬空软链。只删「软链 + 已悬空 + 指向已删包路径」的链接，外部管理写入的真实文件与有效软链不受影响；幂等可重跑，两台机器都迁移完成后可删。

## 2026-12-04 全站切换亮色主题（TokyoNight Day）

整套终端栈原先都是暗色（Ghostty 默认背景 + tmux 手写 Tokyo Night Night 调色板 + tokyonight 默认 night 变体 + delta --dark）。按要求统一换成亮色，且选 TokyoNight Day 而非各家默认浅色主题，避免终端背景、tmux 状态栏、nvim 高亮出三套观感。

- 终端：ghostty 用内置 `theme = TokyoNight Day`（单值 = 固定亮色，不跟随 macOS 深浅色）；kitty 直接写同一套调色板，不依赖 `kitty +kitten themes` 生成的外部文件。
- tmux：状态栏从 Night 调色板换成 Day（`#3760bf` 前景、`#2e7de9` 强调、`#d0d5e3` 选中块），`bg=default` 继续透出终端背景；pane 边框从中灰 `colour240` 换成 `#a1a6c5`。
- nvim：tokyonight `style = "day"`，保留原有透明化设置。
- diff/语法高亮：delta 改 `--light`（同时在 `[delta]` 写 `light = true` 覆盖 `git add -p` 等交互式 diff），lazygit pager 同步；bat 固定 `BAT_THEME=OneHalfLight`——`--color=always` 输出到 fzf 预览管道时 `--theme=auto` 探测不到终端背景。
- starship 时间戳由 `dimmed white` 换成 Day muted `#6172b0`，亮底上更可读。

## 2026-12-04 主题收敛为单一来源（theme 包 + render.py）

上一版全站换色的实现是 8 处手写颜色：改主题要同时动 Ghostty、kitty、tmux、nvim、gitconfig、lazygit、fish、starship，漏一处就会观感打架。改为单一来源：

- 主题定义收进 `theme/.config/theme/themes/<name>.conf`（Ghostty 兼容 palette + `nvim-style`/`bat-theme`/`mode` 映射），`current` 一行指向当前主题。
- `render.py` 按目录存在与否，把定义展开到各工具的 stow 目标目录：`ghostty/kitty/tmux` 的 `theme.conf`、`nvim/lua/theme/generated.lua`、`fish/conf.d/theme.fish`（`BAT_THEME`）、`theme/generated/delta.gitconfig`（`[delta] light/dark`）。生成物在仓库外，主配置只留 `config-file` / `include` / `source-file` 一行。
- `theme set <name>` 一条命令完成切换、渲染、tmux 热加载与当前 shell 的 `BAT_THEME` 刷新；终端与 nvim 重开生效。
- starship 改回 ANSI 色（`dimmed white`），自动跟随终端 palette；lazygit 不再传 `--light`，delta 的明暗从 gitconfig include 读取。
- 新增 `theme` stow 包，已加入 `PACKAGES` 的 macOS/Linux 两个数组；`install.sh` 在 stow 后自动渲染一次。

## 2026-12-04 扩充亮色主题库（8 个主流方案）

按「最流行」补齐亮色主题定义：GitHub Light Default、Catppuccin Latte、Ayu Light、Solarized Light、Gruvbox Light、Atom One Light、Rosé Pine Dawn、Everforest Light Med，加原有 TokyoNight Day/Night 共 10 套。

- 主题定义支持 tmux 覆盖键（`tmux-accent`/`tmux-yellow`/`tmux-muted`/`tmux-pane`/`tmux-highlight-fg`/`tmux-selected`）。Solarized、Ayu 等主题的 ANSI 7/8 是浅色，不能直接当状态栏次要文字/边框色，必须能单独指定。
- 亮色主题的黄底高亮块改用深色文字（`tmux-highlight-fg`），否则白字压在 `#df8e1d` 一类浅黄上对比不足。
- nvim 端不跟随每个主题装独立 colorscheme：所有亮色统一 `nvim-style = day`（tokyonight），靠透明背景透出终端底色。取舍是避免为 8 套主题引入 8 个插件；终端/tmux/bat/delta 仍然精确跟随。
- `render.py` 增加 `--theme <name>` 预览参数，不改写 `current`，便于批量验证。
