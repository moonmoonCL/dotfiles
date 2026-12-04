set -gx EDITOR nvim
set -gx VISUAL nvim

# 亮色主题：bat 默认 --theme=auto，但 --color=always 输出到 fzf 预览管道时探测不到终端背景，
# 固定成浅色主题，保证 tty 与管道里的语法高亮都是浅底可读的
set -gx BAT_THEME OneHalfLight
