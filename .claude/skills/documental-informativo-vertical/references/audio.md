# Audio

## Voz

- `tts_es419.py frases.txt <salida> [voz] [tono] [tempo] [prefijo]`, con una frase por línea. Por defecto, `ef_dora`, 0.89, 0.95 y el prefijo `q`. Para generar más frases sin pisar las anteriores, usa otro prefijo (`r`, `c`…).
- La salida procesada pasa por rubberband (tono y tempo con formantes preservados) y un recorte de silencios.
- `video/assets/voice/frases.json`: lista de `{"file": "q1.wav", "start": 0.30, "text": "…"}`. `mix_vo.py` añade el campo `end` y escribe `narracion.wav` (loudnorm −16).
  - Coloca cada frase dentro de la ventana de su escena.
  - Deja 0.3–0.8 s entre frases y 1–1.5 s en los cambios de acto. La música llena esas pausas.
  - Nunca aceleres la voz para que quepa: se mueve la escena.
- `text` es también el texto de los subtítulos. La voz se genera con el texto del archivo de frases; en `frases.json` puedes cambiar los puntos suspensivos por coma para que el subtítulo corte ahí.
- Revisa la pronunciación de los nombres científicos y las siglas. Si una frase sale mal, regenérala sola con otro prefijo.

## Subtítulos

`gen_subs.py`:
- Reparte cada frase por sílabas y ancla cada coma a la pausa real más cercana (silencedetect −32 dB, 70 ms, a menos de 0.45 s de la estimación).
- Escribe `compositions/subtitulos.html` y `assets/voice/palabras.json` (`w`, `t`, `e`).

Las escenas leen `palabras.json`. Cuando regeneres la voz, comprueba con un diff que las palabras anteriores no se movieron.

## Música (original, sin licencias de terceros)

`make_music.py` escribe un MIDI con mido y lo toca con FluidSynth y `/usr/share/sounds/sf2/FluidR3_GM.sf2` (licencia MIT), a 72 bpm. Canales:
- cuerdas pad (48)
- contrabajo (43)
- arpa (46)
- trompa (60)
- timbal (47)
- violines (49)
- chelo (42)
- piano (0)
- coro (52)

La expresión se controla con rampas CC11 (`ramp`).

**El tono según el tema:**

| Tema | Tonalidad y color | Instrumentos que mandan |
|---|---|---|
| Naturaleza, asombro | Menor → mayor (re menor → re mayor) | Arpa, cuerdas, trompa, coro al final |
| Historia, épica o guerra | Menor, pulso marcado | Timbal, chelo en ostinato, trompa, cuerdas graves |
| Misterio, crimen, enigma | Menor con acordes suspendidos, tempo lento (60–66 bpm) | Pad de cuerdas, piano grave y escaso, violines agudos en trémolo |
| Ciencia, espacio | Mayor o modal, acordes abiertos (sus2, sus4) | Pad, arpa o piano en arpegios, coro suave |
| Tecnología, inventos | Mayor, pulso constante (80–90 bpm) | Piano en ostinato, cuerdas en pizzicato (GM 45), golpe de timbal en los hitos |
| Salud, cuerpo humano | Mayor, cálido, sin dramatismo | Piano, cuerdas suaves |

Cambia los programas GM en `CH` y las progresiones en `CHORDS`. Los helpers (`chord`, `arpeggio`, `ostinato`, `roll`, `ramp`, `prog`) sirven para cualquier estilo.

**Arco por acto del águila calva (re menor → re mayor), el que funcionó:**

| Acto | Música |
|---|---|
| Gancho | Acorde grave de Dm, violines suspendidos, redoble de timbal que crece hacia el primer corte |
| Identidad y anatomía | Arpa en arpegios sobre Dm–Bb–F–C (asombro) |
| Hábitat y caza | Ostinato de chelo, timbal, entra la trompa (acción) |
| Reproducción | Melodía de piano (ternura); un acorde Csus crece en la pausa de la voz antes del declive |
| Declive | Dm–Gm–A, chelo solo; golpe en la cifra mínima |
| Recuperación | Crescendo, vuelve el pulso y la trompa, redoble hacia el cierre |
| Cierre | Re mayor D–G–A–D, tema de trompa, coro en el acorde final |
| Despedida | Cuerdas y arpa suaves bajo la llamada (D–G); a los ~96 s el acorde final se abre y se apaga hasta el final |

Escribe la música **después** de fijar los tiempos de la voz: los acentos caen en los cortes y en las pausas. La salida se normaliza a −20 LUFS; la mezcla la ecualiza y la agacha.

## Ambiente

`make_ambience.py` trae dos capas de ejemplo:
- **Viento:** ruido rosa de 150–1400 Hz con ráfagas y un silbido suave.
- **Agua:** oleaje grave más chapoteo agudo.

Las envolventes `(segundo, ganancia)` siguen las escenas; la semilla es fija, así que sale igual en cada render. El ambiente va siempre por debajo de la música y solo donde la imagen lo justifica. Recetas para otros temas, con las mismas funciones `band`, `pink`, `slow` y `env`:

| Ambiente | Receta |
|---|---|
| Lluvia | ruido blanco 1–8 kHz constante + gotas: ruido 2–6 kHz con envolvente de impulsos aleatorios (rng con semilla) |
| Ciudad o multitud lejana | ruido rosa 100–900 Hz con ráfagas lentas, nivel bajo; nada de voces sintéticas |
| Espacio, laboratorio | zumbido: senos de 55 y 110 Hz muy suaves + ruido 200–500 Hz casi plano |
| Sala o archivo antiguo | ruido 300–3000 Hz muy bajo + crepitar: impulsos cortos de 2–8 kHz (disco antiguo) bajo fotos de época |
| Fuego | ruido 200–2000 Hz con chasquidos (impulsos 3–7 kHz) |

Si no encaja ninguno, mejor sin ambiente que uno que distraiga.

## Efectos (discretos)

Usa la paleta de la skill `media-use` de HyperFrames (licencia Pixabay). `mix_audio.py` la busca sola, o defínela con `HF_SFX_DIR`.

| Efecto | Dónde | Volumen |
|---|---|---|
| `click-soft` | cada etiqueta, línea o barra que se dibuja | 0.26–0.32 |
| `whoosh-short` | un tachado, un robo, un movimiento brusco | 0.30 |
| `whoosh-cinematic` | arranque (0 s) | 0.22 |
| `impact-bass-1` | la cifra mínima (el golpe dramático) | 0.50 |
| `impact-bass-2` | el contador que llega a la cifra actual | 0.38 |

Cada efecto cae en el mismo fotograma que su causa visual. Menos es más: unos 18 efectos en 90 s.

## Sonidos reales del tema

El sonido del protagonista es una grabación real y libre. Fuentes según el tema:

| Tema | Fuentes |
|---|---|
| Animales | NPS Sound Library, USFWS y NOAA (dominio público); Wikimedia Commons (verifica cada licencia); xeno-canto (CC por grabación; evita NC si el canal se monetiza). Macaulay Library no es libre |
| Espacio | NASA Audio y Sounds (dominio público): despegues, comunicaciones de misiones, sonificaciones |
| Historia | Discursos y grabaciones de archivo en la Biblioteca del Congreso, National Archives, Internet Archive (verifica la licencia de cada ítem), Wikimedia Commons |
| Máquinas y lugares | Wikimedia Commons, Freesound (solo CC0 o CC BY), grabaciones propias del usuario |

Reglas:
- No hagas pasar una recreación por una grabación auténtica: si no hay audio real de un hecho, no lo inventes. El ambiente genérico sí puede ser sintético.
- **Huecos típicos:** uno en el gancho (~0.9 s) y otro tras la última palabra del documental. En historia, un fragmento corto de un discurso real (2–4 s) puede ir en el acto del giro, con la voz de la narradora callada.
- **Cómo se usan:** `mix_audio.py` coloca los dos primeros archivos de `video/assets/audio/llamadas/` en esos huecos, con un pasa-altos de 300 Hz y volumen 0.45–0.55. Ajusta los segundos en `call_cues`.
- **Si la descarga falla** (429 o bloqueo): no lo resuelvas con síntesis. Pide al usuario los archivos concretos (título exacto de la página de Commons y licencia) y vuelve a mezclar cuando los suba.

## Mezcla (`mix_audio.py`)

- **Música:**
  - Pasa-altos de 38 Hz.
  - Grave −5 dB a 110 Hz.
  - Hueco de −4 dB a 2.6 kHz para la voz.
  - Compresor suave (umbral 0.08, ratio 3).
- **Ambiente:** viento a 0.16 con pasa-altos de 120 Hz, agua a 0.20.
- **Ducking:** `sidechaincompress` de toda la cama bajo la voz (umbral 0.02, ratio 5, ataque de 60 ms, release de 900 ms). Bajo la voz, la cama queda 14–18 dB por debajo; en las pausas vuelve.
- **Normalización:** suma de cama y voz, loudnorm **en dos pasadas en modo lineal** (I −14, TP −1.5, LRA 11) y fundido de 0.6 s al final. En una sola pasada, loudnorm bombea.
- **Verificación:**
  - `ffmpeg -i mezcla.wav -af ebur128=peak=true -f null -` debe dar I ≈ −14 y pico ≤ −1.3.
  - Mira el short-term cada 3 s: no debe haber saltos de cama por encima de la voz, salvo los crescendos intencionales en las pausas.
