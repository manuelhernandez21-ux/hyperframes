# Fase 1: investigación, guion y rigor

## Fuentes (por área, de más a menos fiable)

| Área | Fuentes preferidas |
|---|---|
| Naturaleza | Agencias (USFWS, NPS, NOAA, CONABIO, SEMARNAT), Cornell Lab, Audubon, Smithsonian, IUCN Red List, museos de historia natural |
| Historia y personajes | Archivos nacionales (National Archives, AGN México), Biblioteca del Congreso, bibliotecas nacionales, museos, historiadores con obra publicada, Britannica |
| Ciencia y espacio | NASA, ESA, JAXA, observatorios, universidades, revistas revisadas por pares (Nature, Science), sociedades científicas |
| Salud | OMS/OPS, CDC, NIH, ministerios de salud, revisiones Cochrane. Informa, no aconsejes: «consulta a un profesional» si aplica |
| Lugares y culturas | UNESCO, institutos de estadística (INEGI…), gobiernos locales, museos y antropólogos |
| Tecnología e inventos | Patentes, documentación oficial del fabricante u organismo, IEEE, museos de ciencia y tecnología |
| Curiosidades y récords | La fuente original del dato (no la viral). Si solo aparece en webs de «datos curiosos», no lo uses |

Divulgación seria (National Geographic, BBC, Muy Interesante) sirve para confirmar o para etimologías, pero no es la única fuente de una cifra.

En cada dato: fuente, año del dato y, si aplica, el rango. Si dos fuentes discrepan, usa la oficial más reciente y dilo en el documento. En el video, una nota pequeña bajo la cifra principal: «USFWS, 2020 (datos 2018–2019)».

Errores típicos que hay que evitar:
- Récord presentado como promedio; cifras viejas presentadas como actuales.
- Citas apócrifas (muchas frases «de Einstein» o «de Darwin» no son suyas).
- Fechas de inicio y fin confundidas; «inventó» cuando fue «patentó» o «popularizó».
- Mitos de etimología; correlación presentada como causa.
- Sonido o imagen de otro sujeto u otro evento.

## Plantilla de `FASE-1-investigacion-y-guion.md`

```markdown
# <Tema>: Fase 1, investigación y guion
## 1. Ficha del tema         (naturaleza: nombre científico, tamaño, distribución, estado IUCN; historia: fechas, lugar, protagonistas; ciencia: definición, magnitudes, descubrimiento)
## 2. Datos verificados      (tabla: dato | valor | fuente | año)
## 3. Guion narrado          (por escena: tiempo estimado, texto de la voz, texto en pantalla, imagen, sonido)
## 4. Recursos               (fotos o archivo con licencia, mapas, grabaciones reales del tema)
## 5. Duración estimada      (palabras / 2.6 ≈ segundos; ≥ 60 s)
## 6. Fuentes                (lista con enlaces)
```

## Estructuras por tipo de tema (≈ 90 s de documental + 7 s de pantalla final)

El arco base es siempre el mismo: **gancho → contexto → asombro (datos) → conflicto o giro → presente → mensaje → llamado**. Elige la tabla que encaje con el tema y adáptala; los tiempos son orientativos.

### Naturaleza (animal, planta, ecosistema): el modelo del águila calva

| Acto | Tiempo | Función | Recurso visual |
|---|---|---|---|
| E1 Gancho | 0–6 s | Intriga en 1–2 frases («…y estuvo a punto de desaparecer») | Título desde el fotograma 0, foto potente, empuje hacia el ojo |
| E2 Identidad | 6–17 s | Nombre científico y su significado; un mito corregido | Nombre que se escribe al decirlo, etiquetas, tachado |
| E3 Anatomía | 17–29 s | Medidas y rasgos clave | Regla, barras a escala sobre papel, etiquetas |
| E4 Hábitat | 29–37 s | Distribución y ambiente | Mapa en papel que se revela, foto del hábitat |
| E5 Alimentación | 37–50 s | Qué come y cómo; conducta llamativa | Rótulos grandes, lista escalonada |
| E6 Reproducción | 50–66 s | Nido o crías, ciclo de vida | Viaje de cámara, diagrama con cotas |
| E7 Conservación | 66–82 s | Amenaza → mínimo → recuperación | Sepia y grieta; cifra mínima; color y contador |
| E8 Cierre | 82–93 s | Mensaje y créditos | Alejamiento, frase final en grande |

### Historia o personaje (un suceso, una persona, una civilización)

| Acto | Función | Recurso visual |
|---|---|---|
| E1 Gancho | El momento más dramático o una pregunta («Un error de cálculo cambió…») | Foto de archivo potente, título |
| E2 Contexto | Dónde y cuándo; cómo era el mundo antes | Mapa de época, línea de tiempo corta |
| E3 Protagonistas | Quién y por qué importa | Retratos con etiquetas (nombre, cargo, año) |
| E4 Los hechos | Qué pasó, en orden | Línea de tiempo vertical, fotos de archivo en sepia |
| E5 Giro | El momento decisivo; una cita verificada | `quote()` sobre foto oscurecida, cifra con contador |
| E6 Consecuencias | Qué cambió | Antes y después, barras comparativas |
| E7 Hoy | Su huella actual; mito corregido si lo hay | Vuelve el color, foto actual del lugar |
| E8 Cierre | Lección o reflexión | Alejamiento, frase final |

### Ciencia o fenómeno (cómo funciona algo, el espacio, el cuerpo humano)

| Acto | Función | Recurso visual |
|---|---|---|
| E1 Gancho | Un dato que desafía la intuición | Foto o imagen científica (NASA, ESA), cifra grande |
| E2 Qué es | Definición clara, sin jerga | Etiquetas sobre la imagen |
| E3 Escala | Qué tan grande, rápido o lejano es | Barras a escala, comparación con algo cotidiano |
| E4 Cómo funciona | El mecanismo paso a paso | Diagrama en papel que se construye por partes |
| E5 Descubrimiento | Quién y cuándo lo descubrió | Línea de tiempo, retrato de archivo, cita |
| E6 Lo sorprendente | El dato más llamativo, bien explicado | Pop de cifra, contador |
| E7 Para qué sirve hoy | Aplicaciones o impacto | Fotos actuales, lista escalonada |
| E8 Cierre | Pregunta abierta o asombro final | Alejamiento (del detalle al todo) |

### Lugar, cultura o invento

Usa la de Historia y cambia los actos según convenga. Para un lugar: ubicación (mapa), origen, cómo es, cifras, curiosidad, amenaza o retos, hoy. Para un invento o tecnología: problema que resolvía, inventores, cómo funciona, evolución (línea de tiempo), impacto, hoy.

### Datos curiosos («5 cosas que no sabías de…»)

E1 gancho, luego un dato por acto (cada uno con su recurso visual y su fuente) y el mejor dato al final, antes del cierre. Numera los datos en pantalla (pop del número). No metas más de 6 datos en 90 s.

### Siempre, en todas las estructuras

| Acto | Tiempo | Función | Recurso visual |
|---|---|---|---|
| E9 Despedida | últimos ~7 s | «Sígueme para más, y comparte este video.» | Foto protagonista del tema, botones, ~3 s de aire, fundido |

## Escribir para la voz

- **Presupuesto:** unas 2.6 palabras por segundo, contando las pausas entre frases, con tempo 0.95. Para 85–90 s de documental, 210–235 palabras.
- **Frases de 1–2 líneas**, una idea por frase. Una frase por archivo de voz, para poder colocarla.
- **Números con letras:** «cuatrocientas diecisiete parejas». Siglas como se pronuncian, con su forma visible en los subtítulos (DDT).
- **Comas donde la narradora debe respirar:** los subtítulos anclan cada coma a la pausa real de la grabación.
- **Nombres científicos, extranjeros o en otra lengua:** Kokoro los lee aceptablemente. Revisa la toma y, si falla, escribe una grafía fonética solo en el texto de la voz.
- **Frase final de la llamada:** «Sígueme para más, y comparte este video.» El usuario puede pedir otra.

## Imágenes: licencias y créditos

- **Preferencia:**
  - Dominio público: obras del gobierno de EE. UU. (USFWS, NPS, NOAA, NASA*), Biblioteca del Congreso y National Archives (verifica cada ficha), obras antiguas cuyo autor murió hace más de 70–100 años según el país.
  - CC BY / CC BY-SA, con atribución (Wikimedia Commons, Flickr con licencia, ESA con su licencia CC BY-SA IGO).
  - *NASA: libre en general, pero sin usar logos ni sugerir patrocinio.
- **No uses:** CC BY-NC si el canal se monetiza, imágenes de bancos sin licencia ni capturas de documentales.
- **En el video:** créditos breves al final de E8 («Imágenes: USFWS, NPS y autores de Wikimedia Commons (CC BY / CC BY-SA). Créditos completos en la descripción.»).
- **Lista completa para la descripción:** en `FOTOS-ALTA-RESOLUCION.md`, con una tabla de nombre de archivo, página de Commons, autor y licencia. Incluye solo las fotos que se usan.
- **Fotos de ilustración IA o realistas generadas:** solo si el usuario lo pide. Este estilo es foto real.
