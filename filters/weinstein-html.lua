-- Keep the source's TikZ/PDF layout while supplying figures and references in HTML.
if not quarto.doc.is_format("html") then
  return {}
end

local numbers = {}
local count = 0

local function figure_reference(inline)
  local name = inline.text:match("^\\ref{fig:([^}]+)}$")
  if name and numbers[name] then
    return pandoc.Link({pandoc.Str(tostring(numbers[name]))}, "#fig-" .. name)
  end
end

return {
  {
    RawBlock = function(block)
      if block.format ~= "latex" then return nil end
      local name, caption = block.text:match("\\figcap{([^}]+)}{(.*)}%s*\\end{diagram}")
      if not name then return nil end
      count = count + 1
      numbers[name] = count
      local inlines = pandoc.read(caption, "markdown+tex_math_single_backslash").blocks[1].content
      local alt = pandoc.utils.stringify(inlines)
      local image = pandoc.Image({pandoc.Str(alt)}, "assets/weinstein/" .. name .. ".svg")
      local label = {pandoc.Str("Figure " .. count .. ":"), pandoc.Space()}
      label = pandoc.List(label) .. inlines
      return pandoc.Div({
        pandoc.Para({image}),
        pandoc.Div({pandoc.Para(label)}, pandoc.Attr("", {"weinstein-caption"}))
      }, pandoc.Attr("fig-" .. name, {"weinstein-figure"}))
    end
  },
  {
    RawInline = function(inline)
      if inline.format ~= "latex" and inline.format ~= "tex" then return nil end
      return figure_reference(inline)
    end,
    Math = figure_reference,
    Pandoc = function(doc)
      -- These macros live in the PDF preamble; MathJax needs them in HTML too.
      local macros = [[\newcommand{\R}{\mathbb R}
\newcommand{\Z}{\mathbb Z}
\newcommand{\T}{\mathbb T}
\newcommand{\C}{\mathbb C}
\newcommand{\dd}{\mathrm d}
\DeclareMathOperator{\dist}{dist}]]
      doc.blocks:insert(1, pandoc.Div({pandoc.Para({pandoc.Math("DisplayMath", macros)})},
        pandoc.Attr("", {"weinstein-macros"})))
      return doc
    end
  }
}
