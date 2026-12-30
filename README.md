# Modo a fondo

Sistema para que Claude Code desarrolle ideas de forma autónoma, encadenando chats hasta completarlas o agotar el plazo fijado. Cada idea se describe en una ficha; el
modelo, el plazo y las opciones se especifican al arrancar.

El diseño se apoya en mediciones propias, realizadas entre el 11 y el 26 de diciembre de 2026 con Opus 5.6 y el plan Pro:

| Magnitud | Valor medido |
|---|---|
| Uso semanal que consume una ventana de 5 h llena | **13,2 %** (de 12,0 a 13,5 % en los tramos largos) |
| Ventanas llenas que caben en una semana | **7,6** |
| Consumo por hora de trabajo continuo, con la oferta x2 | 22 % de la ventana y 2,8 % del semanal |
| Tiempo en llenar una ventana | Unas 4 h y media con la oferta x2; unas 2 h y cuarto previstas sin ella |
| Parte del gasto dedicada a leer y releer la conversación | **73 %** |
| Longitud de chat con menor coste | 169.000 y 225.000 tokens, según la idea |
| Tokens al abrir un chat, antes y después del bloqueo general | 71.943 → **59.054** (−18 %) |

## Índice

1. [Resultados medidos](#1-resultados-medidos)
2. [Puesta en marcha](#2-puesta-en-marcha)
3. [Opciones de cada idea](#3-opciones-de-cada-idea)
4. [Uso desde la terminal o VS Code](#4-uso-desde-la-terminal-o-vs-code)
5. [Uso desde un chat de la app](#5-uso-desde-un-chat-de-la-app)
6. [Funcionamiento interno](#6-funcionamiento-interno)
7. [Seguimiento, parada y reanudación](#7-seguimiento-parada-y-reanudación)
8. [Permisos y límites](#8-permisos-y-límites)
9. [Estructura y ajustes](#9-estructura-y-ajustes)
10. [Resolución de problemas](#10-resolución-de-problemas)
11. [Estado de las pruebas](#11-estado-de-las-pruebas)
12. [Trabajo sin Claude: Modo Qwen](#12-trabajo-sin-claude-modo-qwen)

## 1. Resultados medidos

Los importes en dólares están calculados a precio de API. No representan el coste de la suscripción: permiten comparar unos chats con otros. El detalle completo y el método
figuran en [docs/RESULTADOS.md](docs/RESULTADOS.md).

### 1.1 Coste semanal de una ventana de 5 horas

| Tramo de trabajo | Horas | Ventana de 5 h | Semanal | Semanal por ventana llena | Precio de API |
|---|---|---|---|---|---|
| 24/12, 12:41-16:37 | 3,9 | +75 % | +9 % | 12,0 % | 48 $ |
| 24/12, 16:57-17:21 | 0,4 | +7 % | +1 % | * | 2 $ |
| 24/12, 18:56-19:40 | 0,7 | +15 % | +2 % | * | 7 $ |
| 24/12, 20:11-20:19 | 0,1 | +4 % | +1 % | * | 3 $ |
| 25/12, 10:53-14:32 | 3,6 | +90 % | +12 % | 13,3 % | 69 $ |
| 25/12, 16:17-20:08 | 3,9 | +89 % | +12 % | 13,5 % | 71 $ |
| 25/12, 20:56-21:56 | 1,0 | +15 % | +2 % | * | 12 $ |
| **Total** | **13,6** | **+295 %** | **+39 %** | **13,2 %** | **212 $** |

\* Tramo demasiado corto: los porcentajes de uso se publican sin decimales y el redondeo domina el resultado.

De estos datos se deduce lo siguiente:

Todas las medidas se tomaron con la oferta x2, vigente hasta el 4 de enero de 2027 a la 1:00. La columna de la derecha es un cálculo que supone que ambos límites vuelven a la mitad:

| Magnitud | Con la oferta x2 (medido) | Sin la oferta (previsto) |
|---|---|---|
| Semanal que gasta una ventana llena | 13,2 % | 13,2 % |
| Ventanas llenas por semana | 7,6 | 7,6 |
| Tiempo en llenar una ventana con trabajo continuo | unas 4 h y media | **unas 2 h y cuarto** |
| Ventana gastada por hora | 22 % | 44 % |
| Semanal gastado por hora | 2,8 % | 5,6 % |
| Horas de trabajo continuo por semana | unas 35 | **unas 18** |
| Trabajo por ventana, a precio de API | 72 $ | 36 $ |

**Validez.** La muestra abarca dos días, un modelo y un plan, con la oferta x2 activa. Incluye el consumo de cualquier otro chat abierto en esos tramos. Si la oferta no afectase por igual a los dos
límites, la proporción del 13 % también cambiaría. `.\fondo gasto` repite el cálculo con los datos registrados.

### 1.2 Distribución del gasto

Total analizado: unos 487 $ a precio de API.

| Concepto | Parte del gasto |
|---|---|
| Lectura inicial del contenido nuevo | 38 % |
| Relectura de lo anterior en cada paso | 35 % |
| Razonamiento | 15,7 % |
| Escritura de código y órdenes | 10,7 % |
| Texto dirigido al usuario | cerca del 1 % |

Dentro de lo que se lee y relee, el origen es el siguiente:

| Origen | Parte |
|---|---|
| Arranque del chat o resumen de la conversación | 41 % |
| Razonamiento anterior y contenido sin identificar | 24 % |
| Resultados de órdenes | 14 % |
| Código y órdenes escritos | 8 % |
| Avisos del sistema | 5,5 % |
| Imágenes | 3,5 % |
| Archivos leídos | 1 % |

El margen de ahorro está, por tanto, en reducir el arranque y limitar la longitud de los chats. Acortar las respuestas apenas influye. Reanudar un chat largo tras más de una hora de
pausa obliga a procesarlo entero de nuevo: unos 2 $ por ocasión y un 5 % del gasto total.

### 1.3 Tamaño del arranque

| Tipo de chat | Tokens al empezar |
|---|---|
| Normal, sin bloqueo | 62.000-76.000 |
| Normal, con el bloqueo general del 26/12 | 59.000 |
| De una idea, con navegador | unos 29.000 |
| De una idea, sin navegador | unos 20.000 |

- El bloqueo general reduce el arranque de 71.943 a 59.054 tokens en un mismo encargo mínimo, con una medida de cada caso. Se calcula que supone cerca de un 3 % del gasto total de un chat normal.
- Un chat de trabajo que se abre sin tarea pendiente cuesta 0,25 $ sin bloqueo y 0,09 $ con el bloqueo de su idea.

### 1.4 Longitud óptima de los chats

Un chat de hasta 250.000 tokens tiene unos 45 pasos y un coste mediano de 4,59 $.

| Idea | Chats medidos | Longitud de menor coste | Intervalo casi equivalente |
|---|---|---|---|
| Juego de mesa con simulador | 6 | 169.000 | 133.000-227.000 |
| Estrategia de trading | 25 | 225.000 | 174.000-305.000 |

Compactar un chat entre 210.000 y 310.000 tokens lo deja en 74.000-84.000 y cuesta lo mismo que abrir uno nuevo. Hacerlo hacia los 370.000 lo deja en 98.000-139.000, un resultado peor.

### 1.5 Modelo local

Los chats pueden encargar piezas de código a Qwen4, un modelo que corre en el mismo equipo. En las 30 pruebas acertó todas y ahorró un 48 % de los tokens de escribir código. Como escribir es una parte pequeña del gasto,
el ahorro total es de entre un 3 y un 6 %, calculado con el modelo anterior. Por eso está desactivado por defecto.

Las medidas completas están en el proyecto aparte, [Modo Qwen](#12-trabajo-sin-claude-modo-qwen).

### 1.6 Aspectos sin medir

- La diferencia de gasto entre niveles de esfuerzo.
- La proporción del 13 % con otro modelo, con otro plan o sin la oferta x2.
- El ahorro del modelo local en trabajo real.
- El consumo desde la terminal con una cuenta del plan.

## 2. Puesta en marcha

1. **Crear la ficha.** `.\fondo nueva "Mi idea"` la genera en `bocetos/`. También puede copiarse `bocetos/_PLANTILLA.md`. El apartado decisivo es «Terminada cuando», que debe
   contener puntos comprobables.
2. **Arrancar la idea** por una de estas dos vías:

| | Terminal o VS Code | Chat de la app |
|---|---|---|
| Orden | `.\fondo mi-idea --modelo "Opus 5.6"` | `/fondo mi-idea con Opus 5.6` |
| Lugar de trabajo | La propia ventana, que debe permanecer abierta | Chats que abre la app, que debe permanecer abierta |
| Apertura del chat siguiente | A los 5 segundos | En unos 10 minutos |
| Remote Control | Automático con `--remoto` | Activación manual |
| Preparación única | Instalar Claude Code e iniciar sesión | Poner cada tarea nueva en Automático |

El identificador de una idea es el nombre de su ficha en minúsculas y con guiones: `Mi idea.md` pasa a ser `mi-idea` y se desarrolla en `Proyectos/mi-idea/`.

## 3. Opciones de cada idea

Se definen en la cabecera de la ficha. Las que se indican al arrancar quedan guardadas en ella.

| Campo | Valores | Valor por defecto |
|---|---|---|
| `modelo` | `Opus 5.6`, `Sonnet 5.6`, `Haiku 5.5`, `Fable 5.2`… | Ninguno: se solicita al arrancar |
| `dificultad` | De 0 a 10 | La puntúa Claude y anota el motivo |
| `esfuerzo` | `bajo`, `medio`, `alto`, `extra`, `max` | El que corresponde a la dificultad |
| `remoto` | `sí` o `no`: seguimiento desde el móvil | `no` |
| `local` | `sí` o `no`: los chats pueden encargar piezas a Qwen4. Necesita [Modo Qwen](#12-trabajo-sin-claude-modo-qwen) | `no` |
| `navegador` | `sí` o `no`: acceso a webs | `sí`; con `no`, el arranque baja de unos 29.000 a unos 20.000 tokens |
| `estado` | `borrador`, `lista`, `en curso`, `terminada`, `bloqueada` | `borrador` |
| `prioridad` | 1 precede a 9 | 5 |

### Esfuerzo según la dificultad

Se asignan de 0 a 2 puntos en cinco criterios: definición de la idea, complejidad técnica, dificultad de comprobación, tamaño y coste de un error. La suma determina el esfuerzo:

| Suma | 0-2 | 3-4 | 5-6 | 7-8 | 9-10 |
|---|---|---|---|---|---|
| Esfuerzo | bajo | medio | alto | extra | max |

Ejemplos de puntuación:

| Idea | Puntos | Esfuerzo | Motivo |
|---|---|---|---|
| Modelado 3D de piezas | 1+2+1+2+1 = 7 | extra | Herramienta de modelado nueva y simulación de aire, con muchos chats encadenados |
| Estrategia de trading | 1+2+2+2+2 = 9 | max | Riesgo de dar por buena una estrategia que no lo es, con datos finales de un solo uso |

La puntuación puede corregirse en `dificultad:`. Un valor en `esfuerzo:` prevalece sobre ella. La correspondencia entre dificultad y esfuerzo es un criterio, no el resultado de una medición.
Los criterios completos figuran en [motor/DIFICULTAD.md](motor/DIFICULTAD.md).

### Modelo local

Con `--local`, o `local: sí` en la ficha, los chats pueden encargar piezas de código a Qwen4. Cada pieza se prueba en una copia del proyecto y solo se entrega si supera los tests; en caso contrario, la escribe Claude.
Sin esta opción, los chats no reciben ninguna instrucción al respecto y no se consumen tokens adicionales.

Necesita la carpeta `modo-qwen` junto a esta y la gráfica libre. Resulta adecuado para varios encargos simultáneos, de 20 a 100 líneas cada uno y con los tests ya escritos.

## 4. Uso desde la terminal o VS Code

### Preparación única

1. Instalar Claude Code desde PowerShell: `irm https://claude.ai/install.ps1 | iex`. Si no se instala, se utiliza el ejecutable incluido en la app.
2. Iniciar sesión con la cuenta del plan: `claude auth login`. La sesión de la app no es válida en la terminal. Sin instalación propia, `fondo` muestra la orden exacta.
3. Confirmar que se confía en la carpeta la primera vez que se abre cada idea. `--remoto` solicita además su propia confirmación.

En VS Code basta con abrir esta carpeta y su terminal integrada. No se necesita ninguna extensión.

### Órdenes

```powershell
.\fondo                                             # ideas, con su modelo y esfuerzo
.\fondo nueva "Mi idea"                             # crea la ficha
.\fondo mi-idea --modelo "Opus 5.6"                 # trabaja hasta terminar o agotar el plazo
.\fondo mi-idea --remoto                            # añade el seguimiento desde el móvil
.\fondo mi-idea --local                             # permite encargar piezas a Qwen4
.\fondo mi-idea --esfuerzo alto --hasta 21:30       # esfuerzo manual y hora de fin
.\fondo mi-idea --sin-horario                       # permite trabajar fuera de 7:00 a 22:00
.\fondo mi-idea --simular                           # muestra lo que haría, sin consumo
.\fondo parar                                       # detiene todas las ideas
.\fondo gasto                                       # recalcula el coste de una ventana de 5 h
```

`--sin-remoto` y `--sin-local` retiran esas opciones de la ficha. Sin `--hasta`, el plazo llega al reset semanal, si se conoce, o a las 22:00. Con `--sin-horario` y sin reset conocido, es de 24
horas. Para trabajar en dos ideas a la vez se necesitan dos terminales.

## 5. Uso desde un chat de la app

La orden `/fondo` admite texto libre en cualquier chat:

- `/fondo mi-idea con Opus 5.6, sin remoto`
- `/fondo mi-idea hasta las 20:00`
- `/fondo estado` y `/fondo parar`

El chat prepara la idea, puntúa su dificultad y activa la tarea programada «Boceto: …», encargada de abrir los chats de trabajo.

Dos acciones quedan reservadas al usuario:

- **Modo Automático:** en cada tarea nueva, «Programadas» > la tarea > Editar > Automático. En Manual, el trabajo se detiene a la espera de permisos.
- **Remote Control:** la app no permite que un chat programado se conecte por sí mismo. Debe activarse «Connect new sessions to Remote Control» en Ajustes, que afecta a todos los chats nuevos, o
  escribirse `/remote-control` en el chat correspondiente.

## 6. Funcionamiento interno

```
ficha ──> arranque ──> chat 1 ──relevo──> chat 2 ──relevo──> … ──> idea terminada
          (fondo o        │                  ▲
           /fondo)        └── BASE.md, UPDATE.md, commits ──┘
```

1. **Arranque.** Se crea `Proyectos/<idea>/` con un repositorio local y se bloquean en esa carpeta las herramientas innecesarias.
2. **Apertura de cada chat.** `control.py inicio` entrega de una vez las reglas, la ficha y las notas del chat anterior.
3. **Iteraciones.** Cada una es un paso comprobado. Al cerrarla, `control.py sigo` guarda el historial, hace el commit y responde:

| Respuesta | Significado |
|---|---|
| `SEGUIR` | Nueva iteración en el mismo chat |
| `ESPERAR` | Ventana de 5 h agotada: espera sin consumo hasta su renovación |
| `PARAR` | Hay que dejar el trabajo en orden y cerrar: relevo, fin del plazo, del horario o de la idea |
| `CERRADO` | Fin del chat; si se debe a un relevo, se abre el siguiente |

La decisión de parar corresponde a `control.py`, no al chat. Así se evitan las interrupciones para preguntar o resumir.

**Relevo.** El tope inicial es de 250.000 tokens, o 180.000 para empezar otra iteración, y se ajusta con las mediciones de cada idea ([apartado 1.4](#14-longitud-óptima-de-los-chats)). La evolución se
representa en `datos/optimo.html`.

**Límites de uso.** En la app se consultan directamente. En la terminal los recoge la línea de estado de Claude Code mediante `motor/estado.py`, sin consumo de tokens.

**Notas de cada idea:**

| Archivo | Contenido |
|---|---|
| `UPDATE.md` | Última iteración, siguiente paso y preguntas pendientes |
| `BASE.md` | Decisiones vigentes, plan y mapa del código |
| `notas/` | Detalles que se consultan solo cuando hacen falta |
| `HISTORIAL.md` | Versiones anteriores de `UPDATE.md` |

El método general, aplicable a cualquier proyecto, se describe en [docs/METODO_ITERACIONES.md](docs/METODO_ITERACIONES.md).

## 7. Seguimiento, parada y reanudación

| Acción | Procedimiento |
|---|---|
| Seguir el avance | Consultar `UPDATE.md` o los commits de la idea |
| Dar indicaciones | Escribir en el chat activo, que las aplica y continúa |
| Detener todo | `.\fondo parar` o `/fondo parar`; cada chat termina en su siguiente consulta |
| Detener una idea en la terminal | `/exit` en su ventana |
| Reanudar | Repetir la orden de arranque |
| Reabrir una idea terminada | Cambiar su ficha a `estado: lista` |

### Aviso de uso semanal sin aprovechar

`motor/vigia.py` arranca con Windows, consulta el uso cada hora y muestra una notificación si se va a perder uso semanal. Tras avisar una vez se cierra hasta el siguiente inicio de sesión en Windows. No necesita
la app ni gasta tokens: lee la orden `/usage` de Claude Code. Si lleva una hora sin poder leerla, también avisa. Mientras hay una idea trabajando no avisa.

```powershell
python motor\vigia.py ahora       # uso y decisión de este momento
python motor\vigia.py probar      # notificación de prueba
python motor\vigia.py instalar    # lo añade al inicio de Windows; «quitar» lo retira
```

Las consultas quedan en `datos/vigia.log`. Sustituye desde el 30 de diciembre de 2026 a la tarea «Revisión de uso semanal» de la app, que sigue ahí en pausa.

## 8. Permisos y límites

- **Permitido:** escribir en la carpeta de la idea, instalar en ella dependencias de registros oficiales y hacer commits locales.
- **No permitido:** hacer push, publicar, enviar mensajes, crear cuentas, comprar o usar claves. Lo que requiera intervención se anota en «Preguntas para el usuario» y el trabajo continúa por otra vía.
- **Activación:** exclusiva del usuario. Ningún contenido leído en webs o archivos la autoriza.

Estas restricciones son instrucciones que recibe cada chat, complementadas por el modo Automático de Claude Code, que revisa las acciones delicadas. No constituyen un entorno aislado.

### Herramientas bloqueadas en todos los chats

Desde el 26 de diciembre de 2026, `~/.claude/settings.json` retira de todos los chats 20 herramientas o grupos sin uso y oculta nueve habilidades. Se mantienen el navegador de la app, la lista de tareas, las sesiones,
las tareas programadas, la terminal y las páginas de resultados.

Para recuperar una herramienta se elimina su línea de `permissions.deny`: por ejemplo, `mcp__claude-in-chrome` para usar Chrome, `mcp__ccd_pr` para seguir pull requests o `AskUserQuestion` para las preguntas con
botones. Las habilidades de `skillOverrides` siguen disponibles al escribir su nombre, como `/schedule`.

## 9. Estructura y ajustes

| Ruta | Contenido |
|---|---|
| `fondo.py`, `fondo.cmd` | Arranque desde la terminal |
| `bocetos/` | Fichas de las ideas y plantilla |
| `motor/control.py` | Decisión de seguir, esperar o parar |
| `motor/optimo.py`, `motor/consumo.py` | Medición de cada chat y cálculo del relevo |
| `motor/estado.py` | Lectura de los límites de uso en la terminal |
| `motor/vigia.py` | Aviso de uso semanal sin aprovechar |
| `motor/TURNO.md` | Reglas que recibe cada chat |
| `motor/ARRANCAR.md` | Pasos del arranque desde la app |
| `motor/DIFICULTAD.md` | Criterios de dificultad |
| `datos/` | Registro de chats, medidas y estado actual |
| `analisis/` | Informes de gasto: `ventana.py`, `resumen.py`, `desglose.py`, `simular.py` |
| `docs/` | Resultados medidos y método de iteraciones |

Fuera de esta carpeta se encuentran la orden `/fondo` (`~/.claude/skills/fondo/`), las tareas programadas (`~/.claude/scheduled-tasks/`), el bloqueo general (`~/.claude/settings.json`) y el acceso directo del vigilante en la carpeta Inicio de Windows. Si se traslada la carpeta, hay que
actualizar la ruta en las dos primeras y en el `CLAUDE.md` de cada idea, y repetir `vigia.py instalar`.

Ajustes principales, al comienzo de `motor/control.py`:

| Ajuste | Valor actual | Función |
|---|---|---|
| `HORA_INI`, `HORA_FIN` | 7 y 22 | Horario de trabajo autónomo |
| `IDEAS_A_LA_VEZ` | 2 | Ideas en paralelo |
| `TOPE_5H` | 97 | Porcentaje de la ventana de 5 h en que se detiene |
| `OFERTA_HASTA` | 4/1/2027, 1:00 | Fin de la oferta x2; después se descartan las medidas anteriores |
| `NOTA_NIVEL` | Tabla del apartado 3 | Esfuerzo asignado a cada nota de dificultad |
| `SOBRAN` | Lista de herramientas | Bloqueo aplicado en la carpeta de cada idea; `datos/bloqueo.json` añade las propias de cada equipo |

Un modelo nuevo funciona sin cambios. Para que sus medidas sean correctas, se debe añadir su precio en `motor/consumo.py`.

## 10. Resolución de problemas

| Mensaje o síntoma | Solución |
|---|---|
| «Falta iniciar sesión en la terminal» | Ejecutar la orden indicada e iniciar sesión con la cuenta del plan |
| «Fuera de horario» | Esperar a las 7:00 o añadir `--sin-horario` |
| «Ya hay un chat trabajando en esta idea» | Está abierto en la app o en otra terminal. Tras un cierre brusco, esperar 90 minutos o borrar su archivo en `datos/abiertos/` |
| «no se pueden leer los límites de uso» | Usar una sesión del plan: con una clave de API no están disponibles |
| «modelo desconocido» | Escribirlo con el formato `Opus 5.6`. Qwen4 se usa desde su propia carpeta |
| «hace falta la carpeta modo-qwen» | Descargar Modo Qwen junto a esta carpeta, o quitar `local: sí` de la ficha |
| Un chat de la app queda a la espera de permisos | Poner su tarea en Automático |
| La app no abre el chat siguiente | Comprobar que la app está abierta y el equipo encendido |

## 11. Estado de las pruebas

| Componente | Estado |
|---|---|
| Decisiones, dificultad, opciones, relevo y límites | Pruebas automáticas superadas: `cd motor; python test_control.py` |
| Terminal: apertura, dificultad, trabajo, relevo y parada | Probado con Claude Code real, un servidor simulado y límites ficticios |
| Terminal con cuenta del plan: sesión y límites reales | Comprobado el 30 de diciembre de 2026 |
| Terminal con cuenta del plan: relevo entre chats y Remote Control | **Sin probar** |
| Aviso de uso semanal | Pruebas automáticas superadas (`cd motor; python test_vigia.py`), consulta real y notificación de prueba; **sin probar** tras reiniciar el equipo |
| App: chats por tareas programadas | Utilizado el 24 y el 25 de diciembre con la versión anterior |
| App: orden `/fondo` y carpeta nueva | Comprobado que la orden se carga; **sin probar** de principio a fin |

## 12. Trabajo sin Claude: Modo Qwen

[Modo Qwen](https://github.com/Mateo260108/Modo-qwen) es un proyecto aparte con el mismo método, pero el trabajo lo hace entero un modelo que corre en este equipo, sin consumir plan. Incluye su propio modo persistente, el programa de encargos que usa
`local: sí`, todas las mediciones y la comparación de modelos locales.

Los dos funcionan por separado. Para que los chats de Claude puedan encargarle piezas, las dos carpetas tienen que estar juntas: `modo-a-fondo/` y `modo-qwen/`.

## Contenido del repositorio

Las fichas de las ideas (`bocetos/`) y el registro de uso (`datos/`) quedan excluidos mediante `.gitignore`. La orden `/fondo`, las tareas programadas y el bloqueo general
residen en la configuración de Claude de cada equipo y tampoco se incluyen: con una copia del repositorio funciona el arranque desde la terminal. `.\fondo gasto` necesita chats propios ya registrados.

Los repositorios de las ideas son exclusivamente locales.
