function __theme_list
    set -l theme_dir ~/.config/theme
    for file in $theme_dir/themes/*.conf
        basename $file .conf
    end
end

function __theme_apply
    set -l theme_dir ~/.config/theme
    python3 $theme_dir/render.py
    or return 1
    # fish 片段里是 BAT_THEME，需要刷新当前 shell 才能立即生效
    if test -f ~/.config/fish/conf.d/theme.fish
        source ~/.config/fish/conf.d/theme.fish
    end
    # tmux 可以无痛热加载（不在 tmux 内也尝试，有 server 才执行）
    if command -v tmux >/dev/null 2>&1; and tmux has-session 2>/dev/null
        tmux source-file ~/.config/tmux/theme.conf 2>/dev/null
    end
end

function theme --description "切换/应用终端主题（单一来源：~/.config/theme）"
    set -l theme_dir ~/.config/theme

    if test (count $argv) -eq 0
        echo "当前主题："(cat $theme_dir/current)
        echo "可用主题："
        __theme_list
        echo ""
        echo "用法：theme set <name> | theme apply | theme list"
        return 0
    end

    switch $argv[1]
        case list
            __theme_list
        case apply
            __theme_apply
            or return 1
            echo ""
            echo "提示：已运行的 Ghostty/kitty 需重载或重开；nvim 需重启。"
        case set
            if test (count $argv) -lt 2
                echo "用法：theme set <name>" >&2
                return 1
            end
            set -l name $argv[2]
            if not test -f $theme_dir/themes/$name.conf
                echo "找不到主题：$name" >&2
                echo "可用："(__theme_list | string join ", ") >&2
                return 1
            end
            printf '%s\n' $name > $theme_dir/current
            __theme_apply
            or return 1
            echo ""
            echo "提示：已运行的 Ghostty/kitty 需重载或重开；nvim 需重启。"
        case '*'
            echo "未知子命令：$argv[1]" >&2
            echo "用法：theme set <name> | theme apply | theme list" >&2
            return 1
    end
end
