# Estilo visual

## Lienzo y zonas

- 1080×1920, fondo `#14110d` (el `#stage-ground` del host evita destellos blancos en los cortes).
- **Zona segura de TikTok:** texto en y 288–1248 y x 120–888. Por debajo de y 840, el ancho baja hasta x 780 por los botones laterales. Lo que pase de y ≈ 1250 lo tapan la descripción y la barra de TikTok. Ahí solo van los créditos, que son secundarios (`data-layout-ignore`).
- **Subtítulos:** caja `left:140px; width:800px; bottom:480px` (centrada en x 540, borde inferior en y ≈ 1440: por debajo de títulos y rótulos, que viven en y 288–1248, y por encima de la descripción de TikTok), texto centrado, Inter 900, 58 px, blancos con la palabra dicha en `#F2B705`. Fondo `rgba(10,8,5,.42)` con radio de 6 px. Grupos de hasta 4 palabras; se cortan en la puntuación.

## Tipografía y color

| Uso | Estilo |
|---|---|
| Título (`.title`) | Oswald 700, 88 px, mayúsculas, interlineado 1.02 |
| Título grande (`.title.xl`) | Oswald 700, 132 px |
| Dato o kicker (`.kick`) | Inter 700, 40 px |
| Rótulo de etiqueta (`.lbl`) | Inter 700, 40 px, sin saltos |
| Cifra (`.big`) | Oswald 700, 210–220 px, `#F2B705` |
| Nota o fuente (`.note`) | Inter 700, 28–30 px (nunca menos de 28) |
| Acento (`.acc`) | `#F2B705` (sobre papel: `#C98F00`) |
| Papel (`.paper`) | `#EDE6D6` con un punteado sutil; texto `.ink` `#1F1A14` sin sombra |
| Pasado | foto en sepia (`sepia=True` en `ph`) + `.paper-sepia` (multiply `#d9c7a3`) |

Legibilidad sobre la foto:
- Todo el texto lleva sombra (`0 2px 14px rgba(0,0,0,.55)`).
- `shade_top` (degradado de 760 px) bajo los títulos de arriba, `shade_bot` abajo.
- `shade-left` cuando el texto va sobre una zona clara.
- `check` mide el contraste WCAG. Si falla, añade un sombreado o una píldora de fondo; no aclares el texto.

## Fotos (`ph()` y `photo_html()`)

- `mode="cover"` (por defecto): llena el cuadro. `pos=(u,v)` es el punto de la imagen que va al centro.
- `mode="fitw"`: ancho completo con `zoom`, `top` y `dx`. Bordes difuminados (`feather` en %) y fondo con el color de los bordes. Úsalo para fotos horizontales (cielo, agua) o de poca resolución.
- `focus=(u,v)` u `origin=(x,y)`: hacia dónde empuja la cámara (el `transform-origin`).
- `pt(photo, u, v)`: convierte un punto de la imagen a píxeles del cuadro, para anclar etiquetas.
- Resolución: una miniatura de 500 px escalada ×3 se ve blanda. Prefiere originales de 1600 px o más. Si no hay, usa `fitw` con un zoom moderado y deja la lista de originales para el usuario.

## Tipos de toma

0. **Clip de video** (donde hay acción: vuelo, caza, crías, paisaje en movimiento). En `ph()` pon `video=True`
   y el nombre del clip preparado con `prep_clips.py` (`assets/video/<nombre>.mp4`, 1080×1920, sin sonido).
   - La toma usa el clip en lugar de la foto. La cámara (Ken Burns y empujones) y los revelados funcionan igual.
   - El `<video>` va temporizado fuera de la toma, con `data-hf-media-start-basis="local"`.
   - La fuente tiene que ser HD: 1080p o 4K. `prep_clips.py` avisa si escala más de 2×; con material de 480p se ve borroso.
   - Fuentes:
     - Pexels y Pixabay: licencia libre; el usuario suele tener que descargarlas.
     - Archivo del NPS: API Solr en `https://www.nps.gov/solr/`; el campo `Media_Versions_JSON` trae los MP4, pero casi todo está a 480p.
     - NASA y NOAA: dominio público.
   - Las tomas con etiquetas, mapas o gráficas se quedan en foto o papel: ahí manda la información.
   - Antes de usar un clip, revisa cuadro por cuadro que sea la especie, el lugar o la época correctos. En el águila calva
     llegó un pigargo vocinglero (*Haliaeetus vocifer*: pecho blanco, África) y se descartó.
   - Si un texto o un botón tapan al sujeto, prueba en este orden:
     1. Mueve el recorte con `x`/`y` (con `zoom` > 1 hay margen vertical).
     2. Reasigna el clip a una toma sin texto.
     3. Usa la franja: `top` y `h`, con un relleno del color del borde y `feather`.
     La franja no sirve si el sujeto toca el borde del original: el corte se nota.
   - Un fondo blanco de estudio o de cielo quemado se baja a cielo nublado con `grade`
     (`curves=all='0/0 0.5/0.46 1/0.84'`). Así los subtítulos y los títulos blancos se leen.
   - Si un clip es más corto que la toma, combina `speed` de 0.8 o más con `hold`, que congela el último cuadro
     durante un fundido. Por debajo de 0.8, un clip de 24 fps se ve a saltos.

1. **Foto con Ken Burns:** el caso base. Escala 1.0 → 1.04–1.08 en la toma; hasta 1.16 si la cámara va hacia el ojo.
2. **Etiquetas:** `label(sid, n, ancla, punto_texto, "TEXTO")` y luego `draw_label(sid, n, t)`. El punto aparece, la línea se dibuja y llega el rótulo. Que la línea no cruce otro texto.
3. **Lámina de papel** (`paper=True`): toda la lámina va dentro de la cámara.
   - Barras proporcionales con `bar_row(sid, n, top, valor, máximo, rótulo, valor_txt)` y `bar_in(sid, n, t)`, que crecen con `scaleX`. Sirven para tamaños a escala, poblaciones, precios, distancias. Separa las barras 140 px.
   - Mapas que se revelan con `wipe` en el sentido de lo que se dice (de norte a sur).
   - Diagramas con cotas (`draw_line`).
4. **Cifra grande:** `pop` con la palabra y `counter(sel, t, a, b)` para subir de la cifra mínima a la actual, con separador de miles.
5. **Corrección de un mito:** palabra con `.strike`, la barra se dibuja (`scaleX` 0→1) con la palabra que corrige, una pausa y la verdad aterriza con `pop`.
6. **Pasado y presente:** sepia y una grieta dibujada en las amenazas; vuelve el color con la recuperación.
7. **Línea de tiempo** (historia, inventos, descubrimientos, la conservación de una especie): `timeline(sid, [("1963", "texto"), …], top, step=170)` sobre papel. Revela cada hito con `timeline_in(sid, i, t)` en la palabra del año. Máximo 4–5 hitos por toma; si hay más, parte en dos tomas.
8. **Cita** (historia, ciencia, personajes): `quote(sid, "texto", "Autor, año", top)` sobre foto oscurecida (`shade_top` o `.dim` al 0.4) o sobre papel (`ink=True`). La cita llega con `rise` al empezar a decirla y el autor 0.5–0.8 s después. Solo citas verificadas, de 25 palabras como mucho.
9. **Foto de archivo:** las fotos antiguas en blanco y negro o sepia van tal cual (no las colorees). Para el pasado de un tema actual, `sepia=True`. El paso al color marca el presente.
10. **Llegada final** (E8): la cámara se aleja (1.12 → 1.0) y el protagonista se hace pequeño en su contexto (paisaje, ciudad, planeta). Es el único movimiento hacia atrás de la película.
11. **Pantalla final** (E9): `end_card_shot()`.
   - Usa la foto protagonista del tema: un animal o una persona mirando a cámara, el objeto o el lugar icónico. Deja aire arriba para el título.
   - La cámara sigue entrando (1.0 → 1.08).
   - «Sígueme» llega con «sígueme», «para más» con «para», el botón Seguir con «más» y Compartir con «comparte».
   - Después de la voz, ~3 s de aire con el acorde final y fundido a negro de 1.3 s.

## Cámara y cortes

- **Cada toma tiene dos capas:**
  - `#id-cam`: Ken Burns lineal.
  - `#id-push`: empujón de entrada de 0.965 a 1 en 0.4 s (power3.out) y de salida de 1 a 1.035 en 0.3 s (power2.in).
  
  `cam()` ya compensa la escala del Ken Burns (×1.035) para que no se vean los bordes.
- **La corriente de la película es Z+.** Todos los cortes van hacia adelante, cortados a mitad del movimiento a ambos lados, sin fundidos ni pantallas negras.
- **Ledger:** una fila por corte en `ledger.json`:
  ```json
  {"id": "f22 → f23", "cut": 85.1, "technique": "corte en empuje Z+",
   "exit": {"selector": "#f22-img", "axis": "z", "dir": 1},
   "entry": {"selector": "#f23-img", "axis": "z", "dir": 1, "scanRoot": "#f23"}}
  ```
  En las tomas de papel, el selector es `#fXX-push`. El seam gate tiene que pasar todos los cortes.
- **Clip gating:** el `data-start` de cada toma coincide exactamente con su corte. Los elementos que entran con `from`/`fromTo` parten ocultos.
- **Sin balanceos en reposo** (respirar, flotar, pulsos). Cada segundo debe estar ganando información o viajando con la cámara.

## Revelados atados a la voz

- `word("palabra", host, n)` devuelve el segundo de la n-ésima aparición, relativo a la escena. `word_after(w, t0, host)` busca la primera aparición después de t0, para palabras repetidas como «más».
- Adelanto típico: −0.05 a −0.1 s para `rise` y `pop`, +0.2 s para la verdad de un mito (la pausa dramática).
- Un título puede llegar con el corte. Un dato llega con su palabra; nunca todos a la vez al empezar la toma.
- Duraciones: `rise` de 0.4 s y 36 px; `pop` de 0.45 s con `back.out(1.6)` desde 0.86 (`transformOrigin "0% 50%"` para que no sobrepase el borde izquierdo); `wipe` de 0.6 s. Los elementos parecidos comparten curva y duración.

## Host (`index.html`)

- Escenas en la pista 1 (`data-composition-src="compositions/eN-*.html"`), subtítulos en la pista 2 y `<audio id="mezcla" src="assets/audio/mezcla.wav" data-start="0" data-track-index="3">` en la pista 3.
- `#root` con `data-duration` igual a la duración total.
- Cada escena es un `<template>` con un timeline de GSAP en pausa registrado en `window.__timelines[id]`, terminado con `tl.set({}, {}, dur)`.
- GSAP va copiado en `assets/vendor/gsap.min.js`: sin CDN en el render.
