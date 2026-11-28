# AGENTS.md

## Comandos

- Ejecutar desde la raíz del repo: `.venv\Scripts\python.exe invasores.py` (Windows; `requirements.txt` solo contiene `windows-curses`). El juego necesita una terminal interactiva de al menos 70x25; si es más pequeña espera en bucle a que se redimensione (o a `Q`). No se puede verificar en un shell sin TTY.
- Verificación sin curses: `.venv\Scripts\python.exe prueba_entidades.py` (usa `assert`, termina con código 0). `prueba_pantalla.py` es una demo interactiva de curses: requiere TTY y `Q`/`q` para salir; no es un test automático.
- No hay build, lint, typecheck, pytest ni CI. No inventar comandos que no existen.

## Estructura y flujo real

- `invasores.py` → `curses.wrapper(ejecutar)` → `Juego(ventana).ejecutar()` en `sistema/juego.py`. Arranca en menú principal: W/S (o flechas arriba/abajo) seleccionan, Enter o Espacio confirman, Q sale. Al perder las vidas se muestra «DERROTA» con el puntaje total y cualquier tecla vuelve al menú.
- Los imports son absolutos (`sistema.*`, `entidades.*`, `recursos.*`) y asumen la raíz del repo o el directorio del script en `sys.path`.
- `Juego` concentra estado, input, temporizadores, colisiones, niveles y render; `Juego.reiniciar_partida()` recrea entidades y restaura marcador/nivel/intervalos sin reconstruir `Juego`; `Pantalla` posee toda la salida curses; `Controlador` traduce teclas y expone `leer_tecla_cruda()`/`vaciar_teclas()`; `Colisiones` es estática; `FabricaEnemigos` crea las oleadas; `Puntuacion` encapsula el marcador. `Colisiones` devuelve un `int` de puntos; `Juego` lo suma a `Puntuacion`. Las dos `lambda` exigidas por el enunciado ya están en `Juego.procesar_teclas()` como tabla de movimientos. El bono por oleada se calcula en `Puntuacion.sumar_oleada()` con `BONO_OLEADA` (100 × nivel completado). En resize, `Juego.ejecutar()` pausa si la terminal baja de 70×25 y llama a `Juego.adaptar_redimension()` solo cuando cambian las dimensiones: recentra enemigos en X (sin tocar Y), recoloca escudos con clamp y reancla al jugador. Los valores iniciales (vidas, puntos, intervalos, separaciones, colores) salen de `recursos/configuracion.py`; `modulos.txt` ya incluye `ctypes` como módulo estándar. El descenso de la horda está limitado por `MARGEN_DESCENSO_ENEMIGOS=6` (tope `alto - 6`, es decir `y=12` en 70×25) y el jefe se clampa a ese mismo tope desde su creación; los cuatro temporizadores se reanclan con `time.monotonic()` en `reiniciar_partida()`.

## Gotchas del repo

- `.gitignore` ignora `*.md`, `*.pdf` y a sí mismo: para versionar `AGENTS.md` u otra documentación hace falta `git add -f`. `debug.log` es ruido de Crashpad de Chrome, no output del juego.
- El enunciado es `ProgII_ProyectoFinal.pdf`; `SpaceInvaders_Explicacion.md` documenta el código. Ante un conflicto, mandan el PDF y el código ejecutable; actualizar la doc. El §15 registra los pendientes y ya marca como resueltos el softlock al descender la horda, el jefe inalcanzable en 70x25 y los temporizadores inicializados a 0; sigue pendiente la fórmula `1 seg/N` con `N=12`: leerlo antes de tocar las reglas del juego.
- Código, identificadores y comentarios están en español; mantener la convención. En `prueba_entidades.py` los bloques `█` del escudo se imprimen como `#` a propósito para evitar `UnicodeEncodeError` en consolas `cp1252`.
