# theme

终端全栈主题的单一来源。颜色只在这里改一次，Ghostty / kitty / tmux / Neovim / fish（bat）/ delta 都会跟着变。

## 目录

```
theme/.config/theme/
├── current                  # 当前主题名（一行）
├── render.py                # 渲染器：把主题展开成各工具片段
└── themes/
    ├── tokyonight-day.conf
    ├── tokyonight-night.conf
    ├── github-light-default.conf
    ├── catppuccin-latte.conf
    ├── ayu-light.conf
    ├── solarized-light.conf
    ├── gruvbox-light.conf
    ├── atom-one-light.conf
    ├── rose-pine-dawn.conf
    └── everforest-light-med.conf
```

## 内置主题

`theme list` 会按文件名列出。选的都是主流亮色方案；`tokyonight-night` 留作一键切回暗色。

| 名称 | 风格 | bat 映射 |
|---|---|---|
| `github-light-default` | GitHub 网页同款，最稳（安装量最大） | `GitHub` |
| `catppuccin-latte` | 柔和粉彩，社区热度最高 | `OneHalfLight` |
| `ayu-light` | 暖色低对比，长时间看不累 | `OneHalfLight` |
| `solarized-light` | 经典低对比，偏暖米色 | `Solarized (light)` |
| `gruvbox-light` | 暖色复古 | `gruvbox-light` |
| `atom-one-light` | Atom One 经典浅色 | `OneHalfLight` |
| `rose-pine-dawn` | 玫瑰灰调，柔和 | `OneHalfLight` |
| `everforest-light-med` | 护眼绿调，中等对比 | `OneHalfLight` |
| `tokyonight-day` | TokyoNight 浅色（默认） | `OneHalfLight` |
| `tokyonight-night` | TokyoNight 暗色 | `Monokai Extended` |

**nvim 取舍**：终端 / tmux / bat / delta 会精确跟随所选主题；nvim 端统一用 tokyonight 的 `day`/`night`（定义里的 `nvim-style`），因为为每个主题装一个 colorscheme 插件会让启动和配置变重。nvim 背景是透明的，会透出终端背景，所以观感仍然一致，只是语法色不完全同源。

## 切换

```bash
theme                 # 当前主题 + 可用列表
theme list
theme set <name>      # 改 current → 渲染 → reload tmux + 当前 shell 的 BAT_THEME
theme apply           # 只重新渲染（改过主题定义后）
```

- tmux 立即热加载。
- 已运行的 Ghostty / kitty 需重载配置或重开；Neovim 需重启。
- `theme set` 会写 `current`，因为它是 stow 软链，这个选择会进入仓库（新机器克隆后沿用）。

## 加一个主题

在 `themes/` 放一份同格式文件，然后 `theme set <name>`：

```ini
mode = light              # light | dark，驱动 delta 与 nvim 的 light/dark
nvim-style = day          # tokyonight 的 style：day | night | storm | moon
bat-theme = OneHalfLight  # bat 内置主题名（bat --list-themes）
tmux-selected = #d0d5e3   # 可选：tmux 窗口选中块背景
tmux-highlight-fg = #1a1b26  # 可选：PREFIX/响铃块（黄底）的文字色
tmux-accent = #2e7de9     # 可选：session/窗口强调色，默认 palette[4]
tmux-yellow = #8c6c3e     # 可选：PREFIX/响铃块背景，默认 palette[3]
tmux-muted = #6172b0      # 可选：日期等次要文字，默认 palette[7]
tmux-pane = #a1a6c5       # 可选：非活动 pane 边框，默认 palette[8]

background = #e1e2e7
foreground = #3760bf
cursor-color = #3760bf
cursor-text = #e1e2e7
selection-background = #99a7df
selection-foreground = #3760bf

palette = 0=#e9e9ed
# ...必须补齐 0-15
```

palette 与 Ghostty 主题文件格式兼容：可以直接把 `ghostty +list-themes` 对应主题文件里的颜色抄过来。

## 生成物（不入库）

渲染器写到各工具的 stow 目标目录，主配置只留一行 include/source：

| 目标 | 主配置里的消费方式 |
|---|---|
| `~/.config/ghostty/theme.conf` | `config-file = ?theme.conf` |
| `~/.config/kitty/theme.conf` | `include theme.conf` |
| `~/.config/tmux/theme.conf` | `source-file -q ~/.config/tmux/theme.conf` |
| `~/.config/nvim/lua/theme/generated.lua` | `pcall(dofile, ...)` |
| `~/.config/fish/conf.d/theme.fish` | fish 自动加载（`BAT_THEME`） |
| `~/.config/theme/generated/delta.gitconfig` | `~/.gitconfig` 的 `[include]` |

不要手改这些文件，改定义后跑 `theme apply`。临时预览某个主题而不改 `current`：`python3 ~/.config/theme/render.py --theme <name>`（记得再跑一次 `theme apply` 恢复）。
