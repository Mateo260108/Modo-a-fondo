# Trabajo por iteraciones

Cada iteración es un chat nuevo. Lo que hay que recordar vive en archivos, no en la conversación.

## Archivos de cada proyecto

| Archivo | Contenido | Se lee al empezar | Límite |
|---|---|---|---|
| `BASE.md` | Lo que sigue vigente: objetivo, guidelines, decisiones y mapa de archivos | Siempre | 150 líneas |
| `UPDATE.md` | Solo la última iteración | Siempre | 40 líneas |
| `HISTORIAL.md` | Updates anteriores, la más reciente arriba | Nunca, salvo para buscar algo concreto | Sin límite |

## Ciclo

1. **Abrir:** chat nuevo, con todos los cambios de la iteración en el primer mensaje. Que sean del mismo tema.
2. **Leer:** `BASE.md`, `UPDATE.md` y solo el código necesario: primero buscar, luego leer el trozo.
3. **Hacer y probar** los cambios.
4. **Cerrar:** al decir «cierra la iteración», Claude:
   - mueve la `UPDATE.md` anterior al principio de `HISTORIAL.md`;
   - escribe la nueva `UPDATE.md`;
   - pasa a `BASE.md` las decisiones que siguen vigentes y borra de ahí las que ya no valen;
   - comprueba los límites de tamaño.
5. **No volver a ese chat.** Lo siguiente empieza en otro.

Cerrar también a medias si el chat pasa de unos 200.000 tokens o si se va a parar más de una hora.

## Plantilla de `BASE.md`

    # <Proyecto>
    ## Objetivo
    Qué es, para quién y cuándo se considera terminado.
    ## Guidelines
    Estética, estilo de código, tecnologías y lo que no se debe hacer.
    ## Decisiones vigentes
    - <decisión> — <por qué>
    ## Mapa
    - `ruta/archivo`: qué contiene
    ## Cómo probarlo
    Orden para arrancarlo y para pasar los tests.

## Plantilla de `UPDATE.md`

    # Iteración <n> — <fecha>
    ## Hecho
    - <cambio> (`archivo`)
    ## Pendiente o con fallos
    - <qué y dónde>
    ## Siguiente
    - <próximo paso>

## Plantilla del primer mensaje

    Iteración <n>. Lee BASE.md y UPDATE.md.
    Cambios:
    1. <qué quiero> — en <archivo o zona> — está bien cuando <resultado>
    2. ...
    No tocar: <lo que debe quedar igual>

## Instrucciones para el `CLAUDE.md` del proyecto

    Al empezar lee solo BASE.md y UPDATE.md. No leas HISTORIAL.md salvo para buscar algo concreto.
    Busca antes de leer y lee solo el trozo necesario.
    Si BASE.md contradice al código, avisa: no elijas por tu cuenta.
    Avisa cuando convenga cerrar la iteración. Ciérrala solo cuando lo pida el usuario.
