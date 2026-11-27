# AGENTS.md

## Comandos

- Ejecutar desde la raíz del repo: `.venv\Scripts\python.exe invasores.py` (Windows; `requirements.txt` solo contiene `windows-curses`). El juego necesita una terminal interactiva de al menos 70x25; si es más pequeña espera una tecla y sale. No se puede verificar en un shell sin TTY.
- Verificación sin curses: `.venv\Scripts\python.exe prueba_entidades.py` (usa `assert`, termina con código 0). `prueba_pantalla.py` es una demo interactiva de curses: requiere TTY y `Q`/`q` para salir; no es un test automático.
- No hay build, lint, typecheck, pytest ni CI. No inventar comandos que no existen.

## Estructura y flujo real

- `invasores.py` → `curses.wrapper(ejecutar)` → `Juego(ventana).ejecutar()` en `sistema/juego.py`. No hay menú principal: arranca directamente la partida.
- Los imports son absolutos (`sistema.*`, `entidades.*`, `recursos.*`) y asumen la raíz del repo o el directorio del script en `sys.path`.
- `Juego` concentra estado, input, temporizadores, colisiones, niveles y render; `Pantalla` posee toda la salida curses; `Controlador` traduce teclas; `Colisiones` es estática; `FabricaEnemigos` crea las oleadas; `Puntuacion` encapsula el marcador. `Colisiones` devuelve un `int` de puntos; `Juego` lo suma a `Puntuacion`. Las dos `lambda` exigidas por el enunciado ya están en `Juego.procesar_teclas()` como tabla de movimientos. El bono por oleada se calcula en `Puntuacion.sumar_oleada()` con `BONO_OLEADA` (100 × nivel completado).

## Gotchas del repo

- `.gitignore` ignora `*.md`, `*.pdf` y a sí mismo: para versionar `AGENTS.md` u otra documentación hace falta `git add -f`. `debug.log` es ruido de Crashpad de Chrome, no output del juego.
- El enunciado es `ProgII_ProyectoFinal.pdf`; `SpaceInvaders_Explicacion.md` documenta el código. Ante un conflicto, mandan el PDF y el código ejecutable; actualizar la doc. El §15 ya registra los pendientes y bugs críticos conocidos (softlock al descender la horda, jefe inalcanzable en 70x25, temporizadores inicializados a 0): leerlo antes de tocar las reglas del juego.
- Código, identificadores y comentarios están en español; mantener la convención. En `prueba_entidades.py` los bloques `█` del escudo se imprimen como `#` a propósito para evitar `UnicodeEncodeError` en consolas `cp1252`.
