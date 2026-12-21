-- IA: Qwen4-35B-A3B, Qwen3.8-Flash-Next
-- Pandoc filter for the theory export:
-- 1. Adjusts each code block's font size so it fits on the page.
--    ASCII diagrams and pseudo-code cannot wrap: if the widest line does not
--    fit, the block's font is reduced instead of overflowing the margin.
-- 2. Limits image width to the text area (LaTeX only).
--
-- TEXT_WIDTH must match the text area of front_matter() in export_theory.py:
-- A4 (210mm) with 22mm margin per side = 166mm = 470pt.
local TEXT_WIDTH = 470   -- pt
local CHAR_WIDTH = 0.52  -- width of one Consolas character, as a multiple of the font size
local MAX_SIZE = 9       -- pt
local MIN_SIZE = 5.

function CodeBlock(block)
  local width = 0
  for line in (block.text .. "\n"):gmatch("([^\n]*)\n") do
    -- A UTF-8 character is any byte that is not a continuation byte (128-191)
    local n = select(2, line:gsub("[^\128-\191]", ""))
    if n > width then width = n end
  end
  if width == 0 then return end

  local size = math.min(MAX_SIZE, TEXT_WIDTH * 0.97 / (width * CHAR_WIDTH))
  size = math.max(MIN_SIZE, size)

  -- fancyvrb is broken with the current LaTeX kernel, so we use the classic
  -- verbatim environment inside a group with the requested font size
  return pandoc.RawBlock("latex",
    "{\\fontsize{" .. string.format("%.1f", size) .. "}{" ..
      string.format("%.1f", size + 1.6) .. "}\\selectfont\n\\begin{verbatim}\n" ..
      block.text:gsub("^\n", ""):gsub("\n*$", "") .. "\n\\end{verbatim}\n}")
end

-- The md files store images without a width attribute (so they also look right
-- on GitHub). Only for the PDF the width is limited; keepaspectratio avoids distortion.
function Image(el)
  if FORMAT:match("latex") and el.attributes.width == nil then
    el.attributes.width = "90%"
  end
  return el
end