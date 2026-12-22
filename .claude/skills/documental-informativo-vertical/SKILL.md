---
name: documental-informativo-vertical
description: Produce videos informativos cortos en vertical 9:16 (TikTok, Reels, Shorts) con HyperFrames, en estilo documental realista, sobre cualquier tema. Sirve para naturaleza y animales, historia y personajes, ciencia y espacio, lugares y culturas, inventos y tecnología, salud o curiosidades. Usa fotos reales o de archivo con movimiento de cámara, narración en español latino (voz Kokoro es-419), subtítulos palabra por palabra, etiquetas, mapas, líneas de tiempo, barras y citas, música orquestal original, ambiente, sonidos reales y pantalla final con botones «Like / Sígueme / Comparte». Trabaja en 6 fases con aprobación del usuario entre una y otra. Úsala siempre que pidan un video explicativo, documental, reel informativo o de datos curiosos sobre cualquier tema, o «otro video como el del águila calva», aunque no nombren la skill.
---

# Documental informativo vertical (estilo «Águila calva»)

Esta skill reproduce un formato que ya funcionó: un documental de 75–100 s para TikTok. Tiene un aspecto realista y cinematográfico, con rigor y una voz femenina grave en español latinoamericano. Nació con un video de naturaleza, pero el método vale para **cualquier tema informativo**: lo que cambia es la estructura de actos, el tipo de imágenes y el ambiente sonoro (ver `references/guion-y-rigor.md` § «Estructuras por tipo de tema»). El ejemplo completo está en `proyectos/aguila-calva/` (si existe en el repo) y resumido en `references/ejemplo-aguila-calva.md`.

Habla con el usuario en español. Antes de escribir composiciones, carga la skill `/hyperframes`: tiene el contrato de render y la CLI. Si el repo tiene `motion-doctrine` en `.claude/skills/`, cárgala también, porque los cortes de este estilo la siguen.

## Qué se entrega

| | |
|---|---|
| Formato | MP4 H.264 + AAC, 1080×1920, 30 fps, −14 LUFS, pico real ≤ −1 dB |
| Duración | **mínimo 60 s, nunca menos**; objetivo 75–90 s más la pantalla final (≈100 s en total) |
| Imagen | clips de video reales (Pexels, Pixabay, archivos públicos) donde hay acción, y fotos reales o de archivo (dominio público o CC con atribución) con Ken Burns y empujones de corte; diagramas, mapas, líneas de tiempo y barras sobre papel; nunca caricatura |
| Voz | Kokoro `ef_dora` con fonemas `es-419` (seseo), tono 0.89 y tempo 0.95 («Dora grave»), salvo que el usuario elija otra |
| Texto | subtítulos palabra por palabra (la palabra dicha en amarillo) y rótulos breves que llegan con la palabra exacta |
| Audio | narración + música orquestal original + ambiente del tema + efectos discretos + sonidos **reales** del tema (animal, archivo histórico, NASA…), mezclado con ducking |
| Cierre | tres botones apilados y centrados: «Like» (ámbar), «Sígueme» y «Comparte» (blancos), sobre la foto protagonista; cada uno aparece con su palabra en la voz («Dale like, sígueme y comparte»), ~3 s de aire y fundido a negro. Usa `end_card_stack()` |
| Extras | máster de alta calidad + copia ligera (<70 MB) para subir desde el móvil |

## Reglas que no se negocian (y por qué)

- **Rigor.** No inventes hechos, fechas, medidas, cifras, citas ni estadísticas. Cada dato lleva fuente y año en el documento de la Fase 1. Usa «unos», «hasta», «~» cuando la fuente da rangos. Un error factual en un documental destruye la confianza en todo lo demás. En salud, informa pero no des consejo médico personal; en temas actuales, verifica que el dato siga vigente.
- **Citas textuales.** Solo citas verificadas en una fuente primaria o fiable, con autor y año. Si una frase célebre es apócrifa, dilo o no la uses.
- **Duración mínima de 60 s.** Si el guion se queda corto, añade contenido verdadero. No estires con silencios.
- **Sonidos reales.** El sonido del protagonista (un animal, un discurso histórico, un despegue, una máquina) debe ser una grabación real y libre. Nunca lo sintetices ni lo hagas pasar por auténtico, ni uses el de otra especie u otro evento (el clásico «grito de águila» del cine es de un busardo colirrojo). El ambiente genérico (viento, lluvia, ciudad) sí puede ser sintético. Si no puedes descargar la grabación, deja el hueco en la mezcla y pide al usuario que la suba (ver `references/audio.md`).
- **Español latinoamericano.** `hyperframes tts` solo ofrece `es`, que es castellano con /θ/. Usa `scripts/tts_es419.py`, que llama a Kokoro con `lang="es-419"`. Escribe los números con letras en el texto que se locuta.
- **Aprobación por fases.** No pases a la fase siguiente sin un «sí» explícito del usuario. Cada fase termina con una pregunta concreta en un párrafo propio.
- **Determinismo.** Las composiciones de HyperFrames no pueden usar `Date.now()`, `Math.random()` sin semilla ni peticiones de red en el render.

## Flujo en 6 fases

**Fase 1: investigación y guion.** Lee `references/guion-y-rigor.md`.
- Elige la estructura de actos según el tipo de tema (naturaleza, historia, ciencia, lugar, invento, curiosidades).
- Escribe `<proyecto>/FASE-1-investigacion-y-guion.md` con:
  - Ficha del tema (científica, biográfica o técnica, según el caso).
  - Datos con fuente.
  - Guion en 8 escenas más la frase final, con tiempos estimados.
  - Lista de recursos visuales y sonoros.
- Si no sabes qué voz o tipo de imagen quiere el usuario, pregúntalo aquí con opciones. Recomienda «Dora grave» y fotos de dominio público o de archivo.
- Pregunta: «¿Apruebas el guion para pasar a la Fase 2 (storyboard)?».

**Fase 2: storyboard.**
- Elige las fotos (ver la sección Entorno) y escribe `video/STORYBOARD.md`, con un frame por toma: ventana de tiempo, encuadre, texto en pantalla, voz y sonido.
- Arma las escenas posadas en su estado final con `scene_kit.py` (tomas sin `anim`) y saca una hoja de contactos con `hyperframes snapshot`.
- Entrega `boards/storyboard.html` o la hoja en JPG.
- Pregunta si lo aprueba para animar la prueba.

**Fase 3: animación de prueba (gancho y primera escena).**
- Genera la voz de esas frases, los subtítulos y `palabras.json`.
- Anima con cámara y revelados atados a las palabras.
- Pasa `lint`, `check` y la verificación de cortes (seam gate).
- Renderiza solo ese tramo (`--end`) y envíalo.
- Pregunta si continúa.

**Fase 4: todas las escenas.**
- Genera la narración completa, ajusta los tiempos de cada escena a la voz real y anima el resto.
- Renderiza un borrador completo, con la narración sola si quieres.
- Pregunta si lo aprueba para la Fase 5.

**Fase 5: audio.**
- Haz la música (`make_music.py`), el ambiente (`make_ambience.py`), los efectos y la mezcla con ducking (`mix_audio.py`).
- Cambia el `<audio>` del `index.html` por `assets/audio/mezcla.wav`.
- Mide la sonoridad, renderiza y envía.
- Pregunta si lo aprueba para exportar.

**Fase 6: exportación final.**
- Renderiza con `--quality delivery --crf 14`.
- Haz una copia ligera con ffmpeg a dos pasadas (~5.2 Mb/s, `-movflags +faststart`).
- Verifica: decodifica completo, comprueba duración ≥ 60 s, 1080×1920, sonoridad, y compara un fotograma entre las dos versiones.
- Envía ambos archivos.

La pantalla final con los botones Like / Sígueme / Comparte (`end_card_stack()`) va incluida desde la Fase 4 como escena E9 (ver abajo). Si el usuario la pide más tarde, añádela como en `references/ejemplo-aguila-calva.md` § «Pantalla final añadida».

## Estructura del proyecto

```
proyectos/<tema>/
  FASE-1-investigacion-y-guion.md
  FOTOS-ALTA-RESOLUCION.md        # lista de originales para que el usuario los descargue
  tools/                          # copia aquí los scripts de esta skill y edítalos
  video/                          # proyecto HyperFrames (hyperframes init o copia del ejemplo)
    index.html                    # host: e1…e9 en pista 1, subs en pista 2, <audio id="mezcla"> en pista 3
    compositions/e1-gancho.html … e9-final.html, subtitulos.html
    assets/photos/*.jpg  assets/voice/{frases/, frases.json, narracion.wav, palabras.json}
    assets/audio/{musica.wav, viento.wav, agua.wav, mezcla.wav}  assets/vendor/gsap.min.js
    STORYBOARD.md  ledger.json  renders/ (ignorado por git)
```

`#root` de `index.html` lleva `data-duration` con la duración total. Los scripts de audio y subtítulos la leen de ahí, así que cambia ese valor y todo lo demás se ajusta.

## Scripts (cópialos a `<proyecto>/tools/`)

| Script | Qué hace |
|---|---|
| `scene_kit.py` | Helpers de escenas: fotos, `cam()`, `rise/wipe/pop/draw_line/counter/draw_label`, `label()`, `block()`, `bar_row/bar_in`, `timeline/timeline_in`, `quote()`, `end_card_stack()` (pantalla final actual), `end_card_shot()` (la antigua), `write_scenes()` |
| `ejemplo_escenas_aguila.py` | Las 9 escenas reales del águila calva hechas con el kit. Es la mejor referencia de cómo escribir una tabla de tomas |
| `prep_clips.py` | Clips de video: recorte vertical 1080×1920, tramo, cámara lenta, franja con aire para títulos, color y cuadro congelado, sin sonido (lee `video/assets/video/clips.json`) |
| `tts_es419.py` | Frases (una por línea) a WAV en es-419 con tono y tempo |
| `mix_vo.py` | Coloca cada frase en su segundo según `frases.json` y escribe `narracion.wav` |
| `gen_subs.py` | Subtítulos palabra por palabra con pausas reales; escribe `palabras.json` |
| `make_music.py` | Partitura MIDI (mido) tocada con FluidSynth y FluidR3_GM; edita las secciones por acto |
| `make_ambience.py` | Ambiente con ruido filtrado y envolventes por escena (semilla fija): viento y agua de ejemplo; adapta las bandas al tema (lluvia, ciudad, zumbido espacial, sala) |
| `mix_audio.py` | EQ de música, ducking bajo la voz, efectos, llamadas reales y normalización a −14 LUFS en dos pasadas |

Orden del pipeline: `tts_es419.py` → escribir `frases.json` (archivo, inicio, texto) → `mix_vo.py` → `gen_subs.py` → `gen_scenes.py` (el tuyo, con el kit) → `hyperframes lint/check` → seam gate → `make_music.py` → `make_ambience.py` → `mix_audio.py` → render.

Si cambias una frase de la voz o su inicio, rehaz `mix_vo` → `gen_subs` → `gen_scenes`. Los revelados se mueven solos, porque leen `palabras.json`. Comprueba con un diff que las palabras anteriores no cambiaron.

## Estilo en una mirada

Los detalles y las medidas están en `references/estilo-visual.md`.

- **Gancho.** El título está en pantalla desde el fotograma 0. Una frase intriga en menos de 6 s.
- **Cámara.** La cámara nunca se detiene. Cada toma tiene Ken Burns lineal y, en cada corte, un empujón (salida 1→1.035 y entrada 0.965→1). Todos los cortes van hacia adelante (Z+), cortados a mitad del movimiento y sin fundidos. La única llegada (alejamiento) es la toma final del documental.
- **Ritmo.** Las tomas duran de 1 a 7 s. Cada dato aparece 0.05–0.1 s antes de su palabra. Una pausa breve (0.3–0.7 s) antes del dato climático.
- **Recursos.**
  - Etiquetas con punto, línea guía y rótulo.
  - Láminas de papel para escalas, mapas, líneas de tiempo y comparaciones.
  - Cifras grandes con contador.
  - Citas con autor.
  - Tachado para corregir mitos.
  - Sepia para el pasado, color para el presente.
- **Tipografía y color.**
  - Oswald 700 en mayúsculas para los títulos.
  - Inter 700/900 para datos y subtítulos.
  - Acento amarillo `#F2B705`, papel `#EDE6D6`.
  - Texto mínimo de 28 px.
- **Zona segura de TikTok.** Títulos y rótulos en y 288–1248 y x 120–888. Subtítulos debajo, centrados en x 540: caja `left:140px; width:800px; bottom:480px`, para que nunca tapen la imagen ni los rótulos.

## Entorno: lo que suele fallar

- **Wikimedia Commons** (API y upload.wikimedia.org) responde a menudo 429 «too many requests / robot policy». Haz pocas peticiones con un User-Agent genérico. Si se bloquea:
  - Trabaja con las miniaturas que tengas.
  - Escribe `FOTOS-ALTA-RESOLUCION.md` (nombre de archivo, página de Commons, autor, licencia) para que el usuario suba los originales.
  - Haz lo mismo con las grabaciones de sonido.
  
  No inventes URLs de descarga sin verificarlas.
- **huggingface.co y HeyGen** pueden estar bloqueados. Por eso la música se compone con MIDI y FluidSynth, y los subtítulos usan las pausas reales en vez de whisper.
- **Instalación** (pypi y apt suelen funcionar):
  - `python3 -m venv <scratch>/kvenv && <scratch>/kvenv/bin/pip install kokoro-onnx soundfile mido numpy`.
  - `apt-get install -y fluidsynth fluid-soundfont-gm rubberband-cli`. ffmpeg necesita el filtro `rubberband`; compruébalo con `ffmpeg -filters | grep rubberband`.
  - Modelos de Kokoro: `~/.cache/hyperframes/tts/models/kokoro-v1.0.onnx` y `voices/voices-v1.0.bin`. Si faltan, ejecuta una vez `hyperframes tts` para que los descargue.
- **Seam gate:**
  - `node .claude/skills/motion-doctrine/scripts/seam-gate.mjs verify --ledger ledger.json --url http://127.0.0.1:3002`, con `hyperframes preview --background` corriendo. El modo `--project` puede fallar.
  - Usa `#fXX-img` como selector en las tomas con foto y `#fXX-push` en las de papel.
- **Avisos de `check` que se aceptan:**
  - `container_overflow` de `#fXX-cam`: es la cámara escalada dentro de una toma recortada.
  - Zonas seguras de Instagram y YouTube: el objetivo es TikTok.
  - `timeline_track_too_dense` en los subtítulos.
  - `text_occluded` durante el fundido final.
  
  Todo lo demás se corrige: contraste, texto pequeño, texto fuera de la zona de TikTok, líneas guía que cruzan texto, textos visibles muy poco tiempo.
- **Push a GitHub:** si responde 403, el commit queda en local. Díselo al usuario con el enlace para instalar la app de Claude y reintenta cuando lo pida.

## Referencias

- `references/guion-y-rigor.md`: plantilla de la Fase 1, fuentes por área, estructuras de actos por tipo de tema, presupuesto de palabras, licencias de imagen y archivos.
- `references/estilo-visual.md`: medidas, CSS, tipos de toma, cámara, cortes, ledger y pantalla final.
- `references/audio.md`: voz, `frases.json`, subtítulos, música por actos y por tono del tema, ambiente, efectos, mezcla y sonidos reales.
- `references/ejemplo-aguila-calva.md`: la película completa toma por toma, con tiempos, voz y efectos, y lo que se aprendió. Es de naturaleza, pero sirve de modelo de ritmo para cualquier tema.
