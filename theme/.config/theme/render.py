#!/usr/bin/env python3
"""把单一主题定义渲染成各工具的配置片段。

单一来源：
  ~/.config/theme/themes/<name>.conf   主题定义（Ghostty 兼容 palette + 工具映射）
  ~/.config/theme/current              当前主题名

生成物全部落在 stow 目标目录（家目录）里，不进仓库：
  ~/.config/ghostty/theme.conf
  ~/.config/kitty/theme.conf
  ~/.config/tmux/theme.conf
  ~/.config/nvim/lua/theme/generated.lua
  ~/.config/fish/conf.d/theme.fish
  ~/.config/theme/generated/delta.gitconfig

用法：
  python3 ~/.config/theme/render.py            # 按 current 渲染
  theme set <name>                             # fish 函数：切换 + 渲染 + reload tmux
"""

from __future__ import annotations

import sys
from pathlib import Path

HOME = Path.home()
CONFIG = HOME / ".config"
THEME_DIR = CONFIG / "theme"


def die(msg: str) -> None:
    print(f"❌ 主题渲染失败：{msg}", file=sys.stderr)
    raise SystemExit(1)


def parse_theme(path: Path) -> tuple[dict[str, str], dict[int, str]]:
    meta: dict[str, str] = {}
    palette: dict[int, str] = {}

    for lineno, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        # 只认行首注释，hex 颜色值里的 # 必须保留
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            die(f"{path}:{lineno} 不是 key = value 形式")
        key, value = (part.strip() for part in line.split("=", 1))
        if key == "palette":
            if "=" not in value:
                die(f"{path}:{lineno} palette 需要写成 palette = <0-15>=<#hex>")
            idx, color = (part.strip() for part in value.split("=", 1))
            try:
                palette[int(idx)] = color
            except ValueError:
                die(f"{path}:{lineno} palette 索引不是数字：{idx}")
        else:
            meta[key] = value

    required = ("mode", "nvim-style", "bat-theme", "background", "foreground")
    missing = [key for key in required if key not in meta]
    if missing:
        die(f"{path} 缺少必填键：{', '.join(missing)}")
    if set(palette) != set(range(16)):
        die(f"{path} 的 palette 必须正好包含 0-15（当前：{sorted(palette)}）")
    if meta["mode"] not in ("light", "dark"):
        die(f"{path} 的 mode 只能是 light 或 dark")

    return meta, palette


def render_ghostty(meta: dict[str, str], palette: dict[int, str]) -> str:
    bg, fg = meta["background"], meta["foreground"]
    lines = [
        "# 由 ~/.config/theme/render.py 生成，勿手改；改主题请编辑 ~/.config/theme/",
        f"background = {bg}",
        f"foreground = {fg}",
        f"cursor-color = {meta.get('cursor-color', fg)}",
        f"cursor-text = {meta.get('cursor-text', bg)}",
        f"selection-background = {meta.get('selection-background', palette[8])}",
        f"selection-foreground = {meta.get('selection-foreground', fg)}",
    ]
    lines += [f"palette = {i}={palette[i]}" for i in range(16)]
    return "\n".join(lines) + "\n"


def render_kitty(meta: dict[str, str], palette: dict[int, str]) -> str:
    bg, fg = meta["background"], meta["foreground"]
    lines = [
        "# 由 ~/.config/theme/render.py 生成，勿手改；改主题请编辑 ~/.config/theme/",
        f"foreground {fg}",
        f"background {bg}",
        f"selection_foreground {meta.get('selection-foreground', fg)}",
        f"selection_background {meta.get('selection-background', palette[8])}",
        f"cursor {meta.get('cursor-color', fg)}",
        f"cursor_text_color {meta.get('cursor-text', bg)}",
    ]
    lines += [f"color{i} {palette[i]}" for i in range(16)]
    return "\n".join(lines) + "\n"


def render_tmux(meta: dict[str, str], palette: dict[int, str]) -> str:
    bg, fg = meta["background"], meta["foreground"]
    accent = meta.get("tmux-accent", palette[4])
    yellow = meta.get("tmux-yellow", palette[3])
    muted = meta.get("tmux-muted", palette[7])
    selected = meta.get("tmux-selected", palette[8])
    pane = meta.get("tmux-pane", palette[8])
    # PREFIX / 响铃块是黄底：亮色主题用深色前景字，暗色主题用深色背景字
    highlight_fg = meta.get("tmux-highlight-fg", fg if meta["mode"] == "light" else bg)

    lines = [
        "# 由 ~/.config/theme/render.py 生成，勿手改；改主题请编辑 ~/.config/theme/",
        f'set -g status-style "bg=default,fg={fg}"',
        f'set -g status-left "#[fg={accent},bg=default]#[fg={bg},bg={accent},bold] #S #[fg={accent},bg=default]#[default] "',
        f'set -g status-right "#{{?client_prefix,#[fg={highlight_fg}#,bg={yellow}#,bold] PREFIX #[default] ,}}#[fg={muted}]%m-%d #[fg={fg},bold]%H:%M "',
        f'set -g message-style "fg={accent},bg={selected}"',
        f'setw -g window-status-format "#{{?window_bell_flag,#[fg={highlight_fg}#,bg={yellow}#,bold] #I #W ,#[fg={muted}] #I #W }}"',
        f'setw -g window-status-current-format "#[fg={selected},bg=default]#[fg={accent},bg={selected},bold]#I #W#[fg={selected},bg=default]#[default]"',
        f"set -g pane-border-style fg={pane}",
    ]
    return "\n".join(lines) + "\n"


def render_nvim(meta: dict[str, str]) -> str:
    mode = meta["mode"]
    return f"""-- 由 ~/.config/theme/render.py 生成，勿手改；改主题请编辑 ~/.config/theme/
return {{
  mode = "{mode}",
  style = "{meta['nvim-style']}",
  background = "{mode}",
}}
"""


def render_fish(meta: dict[str, str]) -> str:
    return (
        "# 由 ~/.config/theme/render.py 生成，勿手改；改主题请编辑 ~/.config/theme/\n"
        f"set -gx BAT_THEME '{meta['bat-theme']}'\n"
    )


def render_delta(meta: dict[str, str]) -> str:
    flavor = "light" if meta["mode"] == "light" else "dark"
    return (
        "# 由 ~/.config/theme/render.py 生成，勿手改；改主题请编辑 ~/.config/theme/\n"
        "[delta]\n"
        f"\t{flavor} = true\n"
    )


def write_if_changed(path: Path, content: str) -> bool:
    """内容没变就不写，避免每次 install 都刷新 mtime。"""
    if path.exists() and path.read_text(encoding="utf-8") == content:
        return False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return True


def main() -> None:
    # --theme 只临时渲染指定主题，不改写 current（便于测试/预览）
    name = None
    if len(sys.argv) == 3 and sys.argv[1] == "--theme":
        name = sys.argv[2]
    elif len(sys.argv) != 1:
        die("用法：render.py [--theme <name>]")

    current_file = THEME_DIR / "current"
    if name is None:
        if not current_file.exists():
            die(f"找不到 {current_file}")
        name = current_file.read_text(encoding="utf-8").strip()
        if not name:
            die(f"{current_file} 为空")

    theme_file = THEME_DIR / "themes" / f"{name}.conf"
    if not theme_file.exists():
        available = ", ".join(sorted(p.stem for p in (THEME_DIR / "themes").glob("*.conf")))
        die(f"找不到主题 {name}，可用：{available}")

    meta, palette = parse_theme(theme_file)

    targets: list[tuple[Path, str, Path | None]] = [
        (CONFIG / "ghostty" / "theme.conf", render_ghostty(meta, palette), CONFIG / "ghostty"),
        (CONFIG / "kitty" / "theme.conf", render_kitty(meta, palette), CONFIG / "kitty"),
        (CONFIG / "tmux" / "theme.conf", render_tmux(meta, palette), CONFIG / "tmux"),
        (
            CONFIG / "nvim" / "lua" / "theme" / "generated.lua",
            render_nvim(meta),
            CONFIG / "nvim" / "lua",
        ),
        (CONFIG / "fish" / "conf.d" / "theme.fish", render_fish(meta), CONFIG / "fish" / "conf.d"),
        (THEME_DIR / "generated" / "delta.gitconfig", render_delta(meta), None),
    ]

    changed: list[Path] = []
    for path, content, guard in targets:
        # 终端/编辑器可能只装了一端：目标目录不存在就跳过，避免在错误的平台造目录
        if guard is not None and not guard.is_dir():
            continue
        if write_if_changed(path, content):
            changed.append(path)

    print(f"🎨 主题：{name}（{meta['mode']}）")
    if changed:
        for path in changed:
            print(f"   ↻ {path.relative_to(HOME)}")
    else:
        print("   已是最新，无变化")


if __name__ == "__main__":
    main()
