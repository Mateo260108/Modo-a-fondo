# Lo que hemos medido

Datos propios, del 11 al 26 de diciembre de 2026: chats guardados en este equipo y el registro del modo a fondo. Casi todo con Opus 5.6 y plan
Pro. Los dólares son **a precio de API**: no es lo que pagas, sirven para comparar unos chats con otros.

## En resumen

| Pregunta | Respuesta medida |
|---|---|
| ¿Cuánto semanal gasta una ventana de 5 h llena? | **13,2 %** (de 12,0 a 13,5 en los tramos largos) |
| ¿Cuántas caben en una semana? | Unas 7,5 |
| ¿En qué se va el gasto? | 73 % en leer y releer la conversación; 27 % en lo que escribe Claude |
| ¿Cuándo conviene cambiar de chat? | Hacia los 250.000 tokens |
| ¿Compensa el modelo local? | Poco: entre un 3 y un 6 % del total, calculado con GPT-OSS 20B |

## 1. Una ventana de 5 h, en uso semanal

| Tramo | Horas | Ventana de 5 h | Semanal | A precio de API |
|---|---|---|---|---|
| 24/12 12:41-16:37 | 3,9 | +75 % | +9 % | 48 $ |
| 24/12 16:57-17:21 | 0,4 | +7 % | +1 % | 2 $ |
| 24/12 18:56-19:40 | 0,7 | +15 % | +2 % | 7 $ |
| 24/12 20:11-20:19 | 0,1 | +4 % | +1 % | 3 $ |
| 25/12 10:53-14:32 | 3,6 | +90 % | +12 % | 69 $ |
| 25/12 16:17-20:08 | 3,9 | +89 % | +12 % | 71 $ |
| 25/12 20:56-21:56 | 1,0 | +15 % | +2 % | 12 $ |
| **Total** | **13,6** | **+295 %** | **+39 %** | **212 $** |

39 / 295 = **13,2 % del semanal por ventana llena**. De ahí salen 7,6 ventanas por semana, unos 72 $ por ventana y 5,4 $ por cada 1 % semanal.

**Con la oferta x2 y sin ella.** Todo lo anterior se midió con los límites duplicados. Si ambos vuelven a la mitad el 4 de enero de 2027:

| Magnitud | Con la oferta x2 (medido) | Sin la oferta (previsto) |
|---|---|---|
| Semanal que gasta una ventana llena | 13,2 % | 13,2 % |
| Ventanas llenas por semana | 7,6 | 7,6 |
| Tiempo en llenar una ventana con trabajo continuo | unas 4 h y media | **unas 2 h y cuarto** |
| Ventana gastada por hora | 22 % | 44 % |
| Semanal gastado por hora | 2,8 % | 5,6 % |
| Horas de trabajo continuo por semana | unas 35 | **unas 18** |
| Trabajo por ventana, a precio de API | 72 $ | 36 $ |

**Cómo se mide.** `control.py` anota los dos porcentajes al abrir y cerrar cada chat. Se juntan los chats seguidos de una misma ventana y se comparan las subidas. Se repite con
`.\fondo gasto`.

**Cuánto fiarse.** Los porcentajes vienen sin decimales, así que los tramos cortos dicen poco; los tres largos coinciden entre 12,0 y 13,5. Son dos días, un modelo y un plan, y
con la oferta x2 activa. Incluye lo que hubiera en marcha a la vez en otros chats.

## 2. En qué se va el gasto

Todos los chats, unos 487 $ a precio de API:

| Parte | Gasto |
|---|---|
| Leer por primera vez lo nuevo | 38 % |
| Releer lo anterior en cada paso | 35 % |
| Pensar | 16 % |
| Escribir código y órdenes | 11 % |
| Texto para ti | 1 % |

De lo que lee y relee:

| Origen | Parte |
|---|---|
| Arranque del chat o resumen de la conversación | 41 % |
| Razonamiento anterior y sin identificar | 24 % |
| Resultados de órdenes | 14 % |
| Código y órdenes que escribió | 8 % |
| Avisos del sistema | 5,5 % |
| Imágenes | 3,5 % |
| Archivos leídos | 1 % |

- Retomar un chat largo tras más de una hora obliga a releerlo entero: unos 2 $ cada vez, un 5 % del total.
- Por eso no compensa pedirle respuestas más cortas (1 %) y sí arrancar con menos y no alargar los chats.

## 3. Arranque de cada chat

| Chat | Tokens al empezar |
|---|---|
| Normal, sin bloquear nada | 62.000-76.000 |
| Normal, con el bloqueo general | 59.000 |
| De una idea, con bloqueo y con navegador | unos 29.000 |
| De una idea, con bloqueo y sin navegador | unos 20.000 |

Un chat de una idea que se abre y no tiene nada que hacer cuesta 0,25 $ sin bloqueo y 0,09 $ con él.

**Bloqueo general del 26/12.** En `~/.claude/settings.json` se han quitado de todos los chats 20 herramientas o grupos que no usabas (Claude Docs, control del
escritorio, Chrome, conectores, paneles y ventanas de la app, sugerencias…) y se han ocultado 9 habilidades, que siguen funcionando si escribes su nombre.

| Chat mínimo, mismo encargo | Tokens al empezar |
|---|---|
| Antes | 71.943 |
| Después | **59.054** (−18 %) |

Es una medida de cada. En el gasto total de un chat normal supone cerca de un 3 %: lo demás del arranque son las herramientas que sí usas. Aún quedan
unos 6.000 tokens que pone la app y que desde ahí no se pueden bloquear: las habilidades de Anthropic (Word, PDF, widgets…) y las instrucciones de Claude Docs y
del control del escritorio.

## 4. Cuándo pasar el relevo

- Un chat de hasta 250.000 tokens: unos 45 pasos y 4,59 $ de mediana.
- Compactar entre 210.000 y 310.000 deja el chat en 74.000-84.000 y cuesta como abrir uno nuevo. Compactar hacia 370.000 lo deja en 98.000-139.000: peor.
- El mejor tamaño depende de la idea, y `optimo.py` lo recalcula al cerrar cada chat:

| Idea | Chats medidos | Más barato en | Zona casi igual de buena |
|---|---|---|---|
| Juego de mesa con simulador | 6 | 169.000 | 133.000-227.000 |
| Estrategia de trading | 25 | 225.000 | 174.000-305.000 |

## 5. Modelo local

Los chats pueden encargar piezas de código a un modelo que corre en el mismo equipo:

| Modelo, con comprobación automática | Aciertos | Tiempo mediano | Ahorro al escribir código |
|---|---|---|---|
| **Qwen4 35B-A3B** (elegido desde el 27 de diciembre) | **30 de 30** | **18 s** | **48 %** |
| GPT-OSS 20B (retirado) | 27 de 30 | 44 s | 37 % |

- El ahorro no cuenta lo que cuesta cada llamada. Con GPT-OSS 20B, al contarlo, bajaba al 34 %, y al 18 % en encargos sueltos.
- En el consumo total, entre un 3 y un 6 %, calculado con GPT-OSS 20B: escribir código es una parte pequeña del gasto.

Todo lo medido sobre modelos locales está en [Modo Qwen](https://github.com/Mateo260108/Modo-qwen).

## 6. Lo que no hemos medido

- Cuánto cambia el gasto entre un esfuerzo y otro. La tabla de dificultad es criterio, no medida.
- La proporción del 13 % sin la oferta x2, con otro modelo o con otro plan.
- El ahorro del modelo local en trabajo real, fuera de las pruebas.
- El gasto trabajando desde la terminal con tu cuenta.
