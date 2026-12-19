# Clips de video para el águila calva

Dónde un clip real en movimiento mejora el documental, y qué buscar. Las tomas con etiquetas, mapas
y gráficas se quedan como están: ahí lo que importa es la información.

**Dónde descargarlos (gratis, uso comercial permitido, sin atribución obligatoria):**
- Pexels: https://www.pexels.com/search/videos/bald%20eagle/ (licencia Pexels)
- Pixabay: https://pixabay.com/videos/search/bald%20eagle/ (licencia de contenido Pixabay)

**Qué descargar:** la mayor calidad que ofrezcan (1080p o 4K). Si hay versión vertical, mejor; si es horizontal,
la recorto al centro (conviene que el águila no esté pegada a un borde). Con 4–8 s por clip basta.
**Cómo nombrarlos:** como en la columna «Archivo», y súbelos aquí al chat.

| # | Archivo | Toma (segundo) | Qué se dice | Qué buscar |
|---|---|---|---|---|
| 1 | v01-vuelo.mp4 | f01 (0–3.2 s) | «Es el ave nacional de Estados Unidos…» | bald eagle flying slow motion |
| 2 | v02-cabeza.mp4 | f02 (3.2–6 s) | «…y estuvo a punto de desaparecer.» | bald eagle head close up |
| 3 | v05-alas.mp4 | f05 (17–19.3 s) | «Sus alas miden unos dos metros» | bald eagle spreading wings |
| 4 | v10-habitat.mp4 | f10 (33–37.5 s) | «lagos, ríos y costas con árboles altos» | bald eagle perched lake / river trees |
| 5 | v11-pesca.mp4 | f11 (37.5–41.6 s) | «Come sobre todo peces: desciende y los atrapa» | bald eagle catching fish |
| 6 | v14-nido.mp4 | f14 (50.5–57.1 s) | «construye los nidos más grandes de Norteamérica» | bald eagle nest |
| 7 | v16-crias.mp4 | f16 (60.6–64.1 s) | «Ambos padres incuban y crían a los polluelos» | eagle feeding chicks / eaglets |
| 8 | v22-planeo.mp4 | f22 (82–85.1 s) | «El águila calva es más que un símbolo» | bald eagle soaring sky |
| 9 | v24-mirada.mp4 | f24 (93–100 s) | «Sígueme para más…» | bald eagle portrait looking at camera |

Si solo consigues algunos, no pasa nada: cada toma sin clip se queda con su foto actual.

**Cómo los integro:**
- El clip sustituye a la foto de esa toma y conserva el mismo encuadre.
- Va sin su sonido.
- Lleva un empujón de cámara suave en cada corte.
- Los textos y etiquetas siguen saliendo con la voz.
- Repito la revisión automática, la de cortes y el render final.

**Probado y descartado (dominio público, Servicio de Parques Nacionales):**
- «Bald Eagle Nest» (New River Gorge): solo hay versión de 480×270.
- «Classic Video: Eagles' Annual Convention» (Chilkat, Alaska): 480×270 y con subtítulos en inglés incrustados.

A pantalla completa en 1080×1920 se ven borrosos.

## Integrados (diciembre de 2026)

Llegaron 6 clips HD (1440p). Entraron 5; los originales están en `clips-originales/` (fuera de git) y los recortes,
en `video/assets/video/` (`clips.json` guarda tramo, encuadre y color de cada uno).

| Toma | Clip | Original | Ajuste |
|---|---|---|---|
| f02 (3.2–6 s) | v02-mirada | cabeza-gira.mp4 | primer plano; la cabeza gira hacia la cámara antes de «desaparecer» |
| f10 (33–37.5 s) | v10-vigia | vigia-pino.mp4 | posada en la copa de un pino con agua al fondo; zoom 1.25, cielo un poco más oscuro para el título |
| f11 (37.5–41.6 s) | v11-pesca | pesca.mp4 | atrapa el pez con las garras, coincide con «desciende y los atrapa» |
| f22 (82–85.1 s) | v22-vuelo | vuelo-frente.mp4 | vuela de frente; el fondo blanco de estudio pasa a cielo nublado |
| f24 (93–100 s) | v24-bosque | bosque-posada.mp4 | posada en el bosque, en franja con aire arriba para «Sígueme» y los botones; 0.8× y último cuadro congelado durante el fundido |

**Descartado:** el clip del águila de cabeza y **pecho** blancos que grita con la cabeza hacia atrás.
Es un pigargo vocinglero (*Haliaeetus vocifer*), del África subsahariana, no un águila calva:
- El águila calva adulta tiene blancas solo la cabeza y la cola; el pecho es café oscuro.
- Las dos especies son del mismo género, por eso se parecen.

f01, f05, f14 y f16 siguen con foto. f05 lleva la regla de envergadura anclada a la foto.
