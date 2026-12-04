return {
  "folke/tokyonight.nvim",
  opts = (function()
    -- 主题由 ~/.config/theme 单一来源渲染；文件缺失时回退到亮色
    local ok, generated = pcall(dofile, vim.fn.stdpath("config") .. "/lua/theme/generated.lua")
    local style = (ok and type(generated) == "table" and generated.style) or "day"

    return {
      style = style,
      transparent = true,
      styles = {
        sidebars = "transparent",
        floats = "transparent",
      },
    }
  end)(),
}
