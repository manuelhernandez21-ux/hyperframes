# Ejemplo real: «El águila calva» (100 s)

Proyecto: `proyectos/aguila-calva/`, si está en el repo. Las escenas están reproducidas con el kit en `scripts/ejemplo_escenas_aguila.py`, que genera las mismas composiciones byte a byte.

## Voz (inicio en s · archivo · texto)

```
 0.30 q1  Es el ave nacional de Estados Unidos…
 3.40 q2  y estuvo a punto de desaparecer.
 6.20 q3  Es el águila calva, Haliaeetus leucocephalus:
 9.10 q4  «águila marina de cabeza blanca».
11.55 q5  Y no, no es calva:
12.90 q6  en inglés, «bald» viene de una palabra antigua que significaba «blanco».
17.20 r1  Sus alas miden unos dos metros, y las hembras, más grandes que los machos, rozan los dos metros y medio.
23.60 r2  Pico ganchudo, garras afiladas y una vista mucho más aguda que la nuestra.
29.30 r3  Vive desde Alaska y Canadá hasta el norte de México, siempre cerca del agua: lagos, ríos y costas con árboles altos para vigilar.
37.80 r4  Come sobre todo peces: desciende y los atrapa con sus garras.
41.70 r5  También aves, pequeños mamíferos y carroña.
44.80 r6  Y a veces, simplemente roba: acosa al águila pescadora hasta que suelta su presa.
50.80 r7  En lo alto de los árboles construye los nidos más grandes de Norteamérica, y los amplía año tras año.
57.20 r8  El récord: casi tres metros de ancho y seis de alto.
60.80 r9  Ambos padres incuban y crían a los polluelos.
66.40 r10 Pero la caza, la pérdida de hábitat y el pesticida DDT, que adelgazaba los cascarones de sus huevos, la dejaron con apenas cuatrocientas diecisiete parejas.
76.60 r11 Tras prohibir el DDT y protegerla por ley, hoy son más de setenta y un mil.
82.60 r12 El águila calva es más que un símbolo: es la prueba de que, si protegemos la naturaleza, la vida silvestre vuelve a volar.
93.45 c1  Sígueme para más, y comparte este video.
```

236 palabras. La narración del documental termina a los 89.6 s y la llamada dura de 93.45 a 95.84 s.

## Tomas (segundos absolutos)

| Escena | Toma | Tiempo | Qué pasa |
|---|---|---|---|
| E1 Gancho | f01 | 0–3.2 | Águila en vuelo; «EL ÁGUILA CALVA» desde el fotograma 0; «Ave nacional de EE. UU.» con «nacional» |
| | f02 | 3.2–6.0 | Empuje hacia el ojo; la imagen se apaga con «desaparecer» |
| E2 Identidad | f03 | 6.0–11.4 | Retrato; *Haliaeetus* y *leucocephalus* se escriben (wipe) al decirlos; sus traducciones suben |
| | f04b | 11.4–13.6 | Tres etiquetas (cabeza blanca, pico amarillo, cuerpo marrón) con «no, no es calva» |
| | f04 | 13.6–17.0 | BALD entra con el corte, se tacha con «palabra», «uso antiguo del inglés», y «= BLANCO» aterriza tras una pausa |
| E3 Anatomía | f05 | 17.0–19.3 | Regla de envergadura de punta a punta con «alas»; «≈ 2 m» con «dos» |
| | f05b | 19.3–23.4 | Papel: barras a escala (tus brazos 1.70 m, promedio 2 m, hembras 2.4 m) |
| | f06, f07, f08 | 23.4–29.0 | Pico ganchudo, garras afiladas, vista (etiquetas con su palabra) |
| E4 Hábitat | f09 | 29.0–33.0 | Mapa en papel revelado de Alaska a México; «NORTE DE MÉXICO» con «hasta» |
| | f10 | 33.0–37.5 | Foto del hábitat; «lagos · ríos · costas» uno a uno |
| E5 Caza | f11 | 37.5–41.6 | «PECES» con pop |
| | f12 | 41.6–44.6 | Lista escalonada: aves, mamíferos, carroña |
| | f13 | 44.6–50.5 | Sombreado lateral; «Y A VECES… ROBA»; etiqueta del águila pescadora |
| E6 Nido | f14 | 50.5–57.1 | La cámara viaja hasta el nido (origen en el nido) |
| | f15 | 57.1–60.6 | Papel: el nido crece en altura; cotas de 3 m y 6 m dibujadas con «tres» y «seis» |
| | f16, f17 | 60.6–66.0 | Polluelos; «madurez: ~5 años» |
| E7 Conservación | f18 | 66.0–70.2 | Sepia: caza / pérdida de hábitat / píldora DDT |
| | f19 | 70.2–72.7 | Huevos en sepia; la grieta se dibuja con «cascarones» |
| | f20 | 72.7–76.5 | Papel sepia: «1963» y después «417» con golpe grave en «cuatrocientas» |
| | f21 | 76.5–82.0 | Vuelve el color: «1972 · DDT prohibido», «2007 · fuera de peligro», contador de 417 a 71,400 y nota «USFWS, 2020» |
| E8 Cierre | f22 | 82.0–85.1 | Vuelo sin texto («más que un símbolo») |
| | f23 | 85.1–93.0 | La cámara se aleja sobre el lago; «PROTEJAMOS / LA VIDA / SILVESTRE.» palabra a palabra; créditos de imágenes |
| E9 Despedida | f24 | 93.0–100.0 | Águila de frente; «SÍGUEME / PARA MÁS»; botones Seguir y Compartir; aire; fundido a negro |

25 cortes, todos en empuje Z+. El seam gate pasó 25/25.

## Efectos

- Arranque: whoosh-cinematic a 0 s.
- Clics en:
  - las 3 etiquetas de f04b
  - la regla
  - las 3 barras
  - pico y garras
  - NORTE DE MÉXICO
  - la etiqueta de la pescadora
  - las cotas 3 m y 6 m
- Whoosh corto en el tachado de BALD (14.5 s) y en «roba» (46.1 s).
- impact-bass-1 en 417 (74.0 s).
- impact-bass-2 al llegar a 71,400 (80.75 s).

## Pantalla final añadida

El usuario la pidió después de la exportación: «sígueme para más y comparte, dejando un espacio del final para que no suene muy pegado». Se resolvió así:

1. Frase nueva con `tts_es419.py … ef_dora 0.89 0.95 c` y `c1.wav` a 93.45 s en `frases.json`, con coma en vez de puntos suspensivos para que el subtítulo corte ahí. Luego `mix_vo` y `gen_subs`; las palabras anteriores no cambiaron.
2. Escena E9 de 7 s con `end_card_shot()`. La toma f23 pasó a tener empuje de salida (`exit=True`) y se añadió la fila «f23 → f24» al ledger.
3. `#root` y los subtítulos a 100 s. La música se alargó con la sección «Despedida» (D–G suaves bajo la voz y un acorde final que se abre a 96.2 s) y el viento suave hasta el final.
4. Remezcla, check y seam gate, render y copia ligera.

## Lo que se aprendió

- **Hook:** el título visible en el fotograma 0 y la amenaza («…estuvo a punto de desaparecer») en la segunda frase.
- **Etimología:** los mitos de etimología son buen material de E2, pero verifícalos («bald» = blanco, en un uso antiguo del inglés).
- **Ken Burns:** un Ken Burns lento solo, sin los empujones, se lee como cámara quieta en los cortes. Los empujones resolvieron el seam gate.
- **Avisos de `check` que se corrigieron:**
  - contraste de la píldora DDT
  - texto de menos de 28 px
  - cota «6 m» fuera de la zona segura
  - línea guía de GARRAS que cruzaba texto
  - rótulos que duraban muy poco
  - un pop que se salía por el borde izquierdo (`transformOrigin "0% 50%"`)
- **Sonidos reales:** Wikimedia bloqueó (429) todas las descargas de fotos originales y de las llamadas reales del águila. Hubo que dar al usuario la lista de archivos.
- **Primera mezcla:** con loudnorm de una pasada la mezcla bombeaba; la de dos pasadas en modo lineal quedó estable a −14 LUFS.
