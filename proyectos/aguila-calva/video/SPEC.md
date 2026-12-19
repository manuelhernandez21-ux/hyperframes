# SPEC — El águila calva

GOAL:    Que el espectador termine asombrado por el águila calva y entienda que su recuperación fue posible gracias a la protección: "si la protegemos, vuelve a volar".
OUTPUT:  HyperFrames, 1080 × 1920 (9:16), 30 fps, MP4 H.264.
TIME:    ~93 s × 30 fps = ~2790 frames. La voz (Kokoro "ef_dora", tono grave) es el reloj: cada texto aparece con la palabra que lo nombra. Los tiempos de este documento se estimaron a 2.6 palabras/s y se ajustan a la voz real en la Fase 5.

LOOK:    Fotografía documental de vida silvestre (fotos reales de dominio público y CC de USFWS, NPS, NASA y Wikimedia Commons), a pantalla completa.
         - Fondo: la propia foto. Nunca un vacío oscuro. Los diagramas (mapa, nido récord, contadores) van sobre una placa de papel topográfico #EDE6D6 con 2 % de grano.
         - Tinta: blanco #FFFFFF sobre la foto, con sombra de texto 0 2px 12px rgba(0,0,0,.55). Sobre papel: #1F1A14.
         - Acento único: amarillo pico #F2B705. Solo en cifras, en la palabra clave de cada toma y en las líneas guía de las etiquetas.
         - Tipografía de títulos: Oswald 700 en mayúsculas, 120 px en el título principal y 88 px en los títulos de toma, tracking +2 %.
         - Tipografía de cuerpo: Inter 700, 40 px en etiquetas y 64 px en subtítulos (palabra activa en #F2B705).
         - Etiquetas anatómicas: punto de 14 px y línea guía de 3 px en #F2B705 hasta un rótulo Inter 700 de 40 px en blanco.
         - Luz: viñeta del 8 % en las fotos y gradiente inferior negro del 45 % → 0 % (altura 700 px) bajo los subtítulos. Gradación por `media-treatment`, nunca con filtros CSS.
         - Sepia: solo en la escena del DDT (E7), como tratamiento "histórico" al 70 %, que vuelve a color con la recuperación.
OBJECTS: El águila (siempre una foto real, con la anatomía correcta: iris amarillo pálido en el adulto, plumón gris en el polluelo, plumaje marrón moteado en el juvenil), el nido de ramas, el cascarón, el mapa de Norteamérica con el área de distribución de la especie (según el mapa CC BY-SA de Commons) y la silueta humana de 1.70 m como escala.
MOTION:  Cámara de "Ken Burns" documental: un solo movimiento lento por toma (push 1.00 → 1.08 de escala o paneo de 4 % del ancho), con ease "sine.inOut".
         - Entradas de texto: 12 frames, power3.out, desplazamiento de 24 px. Etiquetas: la línea se dibuja en 10 frames y el rótulo entra 4 frames después.
         - Contadores: 1.4 s, con ease power2.out, cayendo en el golpe de voz.
         - Cortes: directos o fundido cruzado de 8 frames. Fundido a sepia de 18 frames.
         - Cámara lenta (data-playback-rate 0.5) solo en los clips de video.
SHOTS:   (ver STORYBOARD.md: 23 tomas, una cosa nueva cada 2–4 s)
BANNED:  vacío negro o azul marino con elementos flotando; brillos, neón y partículas; gradientes morados; papel crema con serif e itálicas; chips en forma de píldora; todo centrado; todo apareciendo a la vez; texto que se mueve mientras se lee; marcos y esquinas decorativas; tres tarjetas en fila; logo en una esquina; el grito del aguililla cola roja como voz del águila; águilas caricaturescas o ilustradas en lugar de fotos.
QA:      0.0 s (miniatura: águila + título legibles); 4.5 s (ojo y pico nítidos); 19 s (regla de envergadura legible); 32 s (mapa: norte de México marcado); 49 s (robo de presa); 59 s (escala del nido récord); 74 s (contador 417); 82 s (contador 71,400); 91 s (cierre). Todo el texto dentro de la zona segura de TikTok (y 288–1248, x 120–888).
