-- Filtro de pandoc para el export de teoria:
-- 1. Ajusta el tamano de letra de cada bloque de codigo para que quepa en la pagina.
--    Los diagramas ASCII y el seudocodigo no pueden partirse: si la linea mas ancha no
--    cabe, se reduce la fuente de ese bloque en lugar de invadir el margen.
-- 2. Limita el ancho de las imagenes al area de texto (solo LaTeX).
--
-- ANCHO_TXT debe coincidir con el area de texto de front_matter() en exportarTeoria.py:
-- A4 (210mm) con 22mm de margen por lado = 166mm = 470pt.
local ANCHO_TXT = 470   -- pt
local CARACTER = 0.52   -- ancho de un caracter de Consolas, en veces el tamano de fuente
local MAXIMO = 9        -- pt
local MINIMO = 5.

function CodeBlock(bloque)
  local ancho = 0
  for linea in (bloque.text .. "\n"):gmatch("([^\n]*)\n") do
    -- Un caracter UTF-8 es todo byte que no es de continuacion (128-191)
    local n = select(2, linea:gsub("[^\128-\191]", ""))
    if n > ancho then ancho = n end
  end
  if ancho == 0 then return end

  local tam = math.min(MAXIMO, ANCHO_TXT * 0.97 / (ancho * CARACTER))
  tam = math.max(MINIMO, tam)

  -- fancyvrb esta roto con el kernel LaTeX actual, asi que usamos el entorno
  -- verbatim de siempre dentro de un grupo con el tamano de fuente pedido
  return pandoc.RawBlock("latex",
    "{\\fontsize{" .. string.format("%.1f", tam) .. "}{" ..
      string.format("%.1f", tam + 1.6) .. "}\\selectfont\n\\begin{verbatim}\n" ..
      bloque.text:gsub("^\n", ""):gsub("\n*$", "") .. "\n\\end{verbatim}\n}")
end

-- Los md guardan las imagenes sin atributo de ancho (para que se vean bien tambien en
-- GitHub). Solo para el PDF se limita el ancho; keepaspectratio evita distorsiones.
function Image(el)
  if FORMAT:match("latex") and el.attributes.width == nil then
    el.attributes.width = "90%"
  end
  return el
end
