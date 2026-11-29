# Segundo feedback — Proyecto final de Programación II

**Fecha:** 28/11/2026
**Entrega y presentación:** 01/12/2026, 13:00 h
**Alcance:** revisión completa del enunciado (`ProgII_ProyectoFinal.pdf`) contra el código, los entregables y la documentación.
**Base de análisis original:** el estado en disco del 28/11, no el commit `d7cce32` (27/11), que no contenía el menú, la derrota ni la adaptación a *resize*. **Estado 29/11:** esos cambios y todas las correcciones de este documento están commiteados en `fcb85aa` y pusheados a `origin/main`.

> **Actualización 29/11:** los hallazgos del 28/11 se han ido cerrando y este documento refleja el estado actual. Quedan resueltos la bomba del jugador (§4.1), la velocidad `1 seg/N` (§4.5), los temporizadores (§4.6), el *softlock* de la horda (§4.3), el jefe inalcanzable (§4.4), las constantes duplicadas y `ctypes` en `modulos.txt` (§5). `diagrama.puml` y el bloque PlantUML de `SpaceInvaders_Explicacion.md` están sincronizados con el código, y se eliminó la definición duplicada de `Colisiones.detectar_bombas_jugador()`. Sigue pendiente la vida extra por nivel (§4.2) y los entregables JPG/ZIP (§3). En particular, la velocidad `1 seg/N` usa `Juego._calcular_intervalo_enemigos()`, con `N = min(30, 12 + nivel - 1)` y acumulador de tiempo, y el disparo enemigo pasó a 3.0 s de base para preservar el ritmo. Después se ajustó el control del jugador a 3 columnas por tecla y 0.25 s de *cooldown* (4 disparos/s), descartando el misil a 2 celdas/frame porque dejaba inalcanzable la fila `y=12`. La prueba en TTY real mostró 12 columnas de sobrepaso al soltar `D`; `Controlador.leer_tecla()` drena ahora toda la cola del frame y el sobrepaso quedó en 3 columnas. Ver `SpaceInvaders_Explicacion.md`, §8.1, §11 y §15.

---

## 1. Contexto y metodología

No existe un documento de «primer feedback» en el repositorio, en la carpeta de la asignatura ni en el ZIP de respaldo. La primera ronda quedó registrada como autocrítica en `SpaceInvaders_Explicacion.md`, §15, y se materializó en los dos commits del 27/11 y en los cambios sin commitear del 28/11. Este segundo feedback evalúa **lo que queda después de esa primera ronda**.

Revisado:

- Los 23 archivos `.py` (16 clases de producción), `invasores.py`, `prueba_entidades.py` y `prueba_pantalla.py`.
- `SpaceInvaders_Explicacion.md` (17 secciones), `AGENTS.md`, `diagrama.puml`, `modulos.txt` y `.gitignore`.
- El enunciado `ProgII_ProyectoFinal.pdf` y `git log` / `git diff`.
- Verificación automática: `.venv\Scripts\python.exe prueba_entidades.py` → `TODAS LAS PRUEBAS FINALIZARON.` (código de salida 0).

**Limitación:** la partida real no se puede verificar de forma automática porque curses necesita una TTY interactiva de al menos 70×25; `prueba_pantalla.py` es una demo interactiva, no un test. Los hallazgos de jugabilidad se derivan del código y deben confirmarse en la demo del 01/12.

---

## 2. Resumen ejecutivo

| Severidad | Cantidad | Temas |
|---|---|---|
| Crítica | 1 | Vida extra ausente |
| Alta | 1 | Temporizador de transición corriendo en pausa |
| Media | 3 | Diagrama JPG, ZIP de entrega, escudos no regenerados |
| Baja | 3 | `Q` no visible en controles, *tunneling*, sin récord persistente |

**Estado 29/11:** de los once hallazgos del 28/11 se han resuelto siete (bomba, velocidad, *softlock*, jefe, temporizadores, constantes y `modulos.txt`); los cuatro restantes son la vida extra, el JPG, el ZIP y el temporizador de transición, más las molestias menores.

**Veredicto (actualizado 29/11):** la arquitectura y la POO están en buen estado (encapsulación, tres clases abstractas, polimorfismo, colecciones, dos `lambda`, marcador y bono de oleada centralizados). Ya no hay defectos que traben la partida y el requisito de velocidad y el de bomba están cumplidos. Siguen pendientes para la entrega del 01/12: vida extra, diagrama JPG y ZIP; el temporizador de transición durante el *resize* es una mejora deseable.

---

## 3. Cumplimiento del enunciado

Leyenda: ✅ cumplido · ⚠️ cumplido con reservas · ❌ incumplido.

| Requisito del PDF | Estado | Evidencia / observación |
|---|---|---|
| Ejecución en CLI y ocupar el 100 % de la pantalla | ⚠️ | `invasores.py:37-47` usa `curses.wrapper` e intenta maximizar con `ctypes`; exige ≥70×25 y espera en bucle (`juego.py:140-168`, `484-505`). |
| Menú principal con *Iniciar partida* y *Salir* | ✅ | `juego.py:181-238`; W/S o flechas, Enter/Espacio, `Q` para salir. Ya incluido en el commit `fcb85aa`. |
| Vidas siempre visibles | ✅ | `pantalla.py:148,170-173` (`VIDAS` en el marco). |
| Nave abajo con cuatro acciones: izquierda, derecha, misiles y **bombas** | ✅ | `juego.py:321-365`: IZQUIERDA/DERECHA (3 columnas), DISPARAR (0.25 s) y BOMBA (2 por nivel, explosión radio 5) en `jugador.py:50-56` y `colisiones.py:99-193`. |
| Colisiones que decrementan vidas de jugador y enemigos (1-N vidas) | ✅ | `colisiones.py:5-193`, `nave.py:32-37`. |
| Escudos inmóviles en el tercio inferior que se desintegran | ⚠️ | `escudo.py` y `Juego._reposicionar_escudos()` (`juego.py:289-308`); no se reconstruyen entre niveles (`juego.py:616-640`). Decisión intencionada. |
| Oleadas en zigzag: al llegar al borde descienden una fila y cambian de dirección | ✅ | `juego.py:672-725`, a `1 seg/N` con acumulador. |
| Al morir un enemigo deja su hueco sin reacomodarse | ✅ | `colisiones.py:54-58` filtra solo los enemigos vivos. |
| Puntos por enemigo | ✅ | `colisiones.py:30-34`, `configuracion.py:18-20`. |
| Puntos extra por limpiar oleada | ✅ | `puntuacion.py:19-25` (`BONO_OLEADA * nivel`), `juego.py:590-614`. |
| Velocidad `1 seg/N`, con **N iniciando en 12** | ✅ | `juego.py:121-129` y `configuracion.py:26-28`: `N = min(30, 12 + nivel - 1)`, intervalo `1/N` con acumulador en `actualizar_enemigos()`. |
| Vida extra cada cierto número de niveles | ❌ | No hay código: `jugador.py:13-14` toma `VIDAS_INICIALES` e `iniciar_siguiente_nivel()` (`juego.py:590-614`) solo da bonus y velocidad. |
| Derrota con mensaje y puntaje total; cualquier tecla vuelve al menú | ✅ | `juego.py:240-269` (incluido en `fcb85aa`). |
| Una clase por archivo y atributos/métodos encapsulados | ✅ | 16 clases; atributos privados y `@property` en `nave.py:5-24`. |
| Al menos dos clases abstractas (`Nave`, `Proyectil`) | ✅ | Hay tres: `Nave`, `Enemigo` y `Proyectil`. |
| Polimorfismo y colecciones de primera clase | ✅ | `prueba_entidades.py` ejerce `mover()`/`dibujar()` por subclase; listas de enemigos, misiles, bombas y escudos. |
| Al menos dos funciones `lambda` en la ejecución | ✅ | `juego.py:325-332`, tabla `movimientos`. |
| ZIP `equipoN.zip` con código fuente, sin ejecutables | ❌ | No generado. |
| Archivo de texto con los módulos externos | ✅ | `modulos.txt:7-12` lista `ctypes`, usado en `invasores.py:3,18-31`. |
| Diagrama UML en **JPG** | ❌ | Solo existe la fuente `diagrama.puml` (actualizada) y el bloque PlantUML embebido en la documentación. |
| `invasores.py` ejecutable con `py equipoN/invasores.py` | ✅ | `invasores.py:50-60`. |

---

## 4. Incidencias críticas

### 4.1. Bomba del jugador no operativa — Crítica, requisito directo — RESUELTO 29/11

- **Síntoma (28/11):** el marco anuncia `B: BOMBA` (`pantalla.py:213-216`), pero al pulsar `B` no ocurría nada.
- **Causa (28/11):** `Juego.procesar_teclas()` tenía `elif accion == "BOMBA": pass`; `Jugador.lanzar_bomba()` y los temporizadores no estaban cableados.
- **Estado actual:** la rama `BOMBA` (`juego.py:350-361`) llama a `Jugador.lanzar_bomba()` (`jugador.py:50-56`) cuando quedan bombas y pasaron 3.0 s; `bombas_disponibles = 2` se restaura en `reiniciar_partida()` y en cada nivel. `Colisiones.detectar_bombas_jugador()` (`colisiones.py:99-193`) gestiona el impacto directo y una explosión de radio 5 con 2 puntos de daño por enemigo. Hay una sola definición del método: se eliminó el duplicado que había en `colisiones.py`.
- **Impacto resuelto:** las cuatro acciones del nave (izquierda, derecha, misiles y bombas) funcionan y son visibles en la demo.

### 4.2. Vida extra por nivel — Crítica, requisito directo

- **Síntoma:** no se otorga nunca una vida adicional al superar oleadas.
- **Causa:** `Jugador.__init__()` toma `VIDAS_INICIALES` (`jugador.py:13-14`); `iniciar_siguiente_nivel()` (`juego.py:590-614`) solo calcula el bono y los intervalos. No existe ningún contador de vidas ganadas.
- **Impacto:** incumple el requisito explícito «vida extra cada cierto número de niveles».
- **Corrección sugerida:** definir `NIVEL_POR_VIDA` en `configuracion.py` (p. ej. 3), contar oleadas completadas y, al alcanzar el múltiplo, incrementar las vidas del jugador con un tope. Mostrar el aviso en `Juego.dibujar_mensaje_nivel()` (`juego.py:642-670`) y actualizar `prueba_entidades.py`.

### 4.3. *Softlock* de la horda descendida — Crítica, bloqueo de partida

- **Síntoma:** tras varios rebotes en los bordes, la formación baja a filas desde las que ningún misil puede alcanzarla; el nivel nunca termina y la partida se queda trabada.
- **Causa:** combinación de tres decisiones:
  1. `Enemigo.mover()` limitaba Y a `alto - 1` (`enemigo.py:20-42`), es decir hasta 17 en una terminal de 25 filas (`area_alto = 18`).
  2. El jugador se ancla en `area_alto - 4 = 14` (`juego.py:69-72`, `juego.py:310-319`) y el misil nace en `jugador.y - 1 = 13` (`jugador.py:43-48`), subiendo hacia filas menores.
  3. `Colisiones.detectar_misiles()` exige igualdad exacta de fila (`colisiones.py:22-28`) y `Pantalla.dibujar_sprite()` descarta las filas con `posicion_y >= alto - 3` (`pantalla.py:231-265`).
  Resultado: un enemigo en `y >= 14` quedaba por debajo del origen de los misiles y además su sprite se recortaba; no podía ser destruido, y `Juego.ejecutar()` solo avanza de nivel cuando `self.enemigos` está vacío (`juego.py:536-589`).
- **Impacto:** bloqueo definitivo de la partida, incluso en la resolución mínima exigida (70×25).
- **Corrección sugerida:** impedir que la horda descienda por debajo del jugador (p. ej. `min(nueva_y, alto - 6)` en `Enemigo.mover()`, o un límite en `actualizar_enemigos()`), y al llegar al fondo aplicar daño al jugador o reiniciar la formación. Comprobar también que las filas superiores visibles sigan siendo alcanzables.
- **Resuelto:** `Enemigo.mover()` usa `alto - MARGEN_DESCENSO_ENEMIGOS` (`configuracion.py:45`, `enemigo.py:31-36`). En 70×25 el tope es `12`, la fila más baja alcanzable por un misil; `prueba_entidades.py` verifica 30 descensos consecutivos sin perder alcance.

### 4.4. Jefe inalcanzable en 70×25 — Crítica, bloqueo de partida

- **Síntoma:** a partir del nivel 2 aparece el jefe, pero no se ve completo y jamás recibe daño: el nivel 2 es imposible de limpiar.
- **Causa (28/11):** `FabricaEnemigos.crear_formacion()` lo creaba en `inicio_y + 15 = 17` sin tener en cuenta `alto`. Con `area_alto = 18`, su sprite de 4 filas (`enemigo_jefe.py:9-17`) se dibujaba en `posicion_y = 4 + 17 + fila` y `dibujar_sprite()` descartaba todo lo que superase `alto - 3 = 22` (`pantalla.py:231-265`): solo se veía 1 de las 4 filas. Además, en `y=17`, por debajo del misil que nace en `y=13`, las colisiones de `colisiones.py:24` nunca se producían.
- **Impacto:** el nivel 2 se vuelve inviable y la demo puede trabarse delante del docente.
- **Corrección sugerida:** calcular la posición del jefe en función de `alto` (p. ej. `min(inicio_y + 15, alto - 8)`) y verificar que `y + len(sprite)` quede dentro del área de juego y por encima del jugador. Añadir un `assert` en `prueba_entidades.py` que compruebe este caso en 70×25.
- **Resuelto:** `FabricaEnemigos.crear_formacion(ancho, nivel, alto)` calcula `y_jefe = min(inicio_y + 3 * SEPARACION_FILAS_ENEMIGOS, alto - MARGEN_DESCENSO_ENEMIGOS)` (`fabrica_enemigos.py:64-77`). En 70×25 nace en `y=12`, con las 4 filas visibles; `prueba_entidades.py` comprueba que 3 misiles lo eliminan y suman 50 puntos.

### 4.5. Velocidad `1 seg/N` con N=12 — Alta — RESUELTO 29/11

- **Causa (28/11):** `Juego` definía su propia progresión (`max(0.25, 0.8 - (nivel-1)*0.08)` y `max(0.45, 1.5 - (nivel-1)*0.12)`), sin relación con el parámetro N=12 que pide el enunciado.
- **Impacto (28/11):** incumplimiento literal del requisito y justificación débil en la defensa.
- **Estado actual:** `configuracion.py:26-28` declara `N_INICIAL = 12`, `INCREMENTO_N = 1` y `N_MAXIMO = 30`; `Juego._calcular_intervalo_enemigos()` (`juego.py:121-129`) calcula `N = min(30, 12 + nivel - 1)` y el intervalo `1/N`. `actualizar_enemigos()` (`juego.py:672-725`) acumula `tiempo += intervalo`, así que un segundo produce exactamente `N` movimientos aunque el frame dure `0.05` s. El disparo enemigo base subió a `3.0` s y el jugador pasó a 3 columnas/tecla y 4 disparos/s para conservar el ritmo (TTY real verificado).

### 4.6. Temporizadores inicializados a 0 — Alta

- **Causa (28/11):** `tiempo_movimiento_enemigos`, `tiempo_disparo_enemigo`, `tiempo_ultimo_misil` y `tiempo_ultima_bomba` se ponían a `0` (`juego.py:99-119`), pero las comparaciones usan `time.monotonic()` (`juego.py:672-685`, `727-739`). `ahora - 0` es enorme, así que la horda se movía y disparaba en el primer frame.
- **Corrección sugerida:** inicializar todos los temporizadores con `time.monotonic()` en `reiniciar_partida()` y en `preparar_nuevo_nivel()`.
- **Resuelto:** `reiniciar_partida()` usa una sola marca `time.monotonic()` para los cuatro temporizadores (`juego.py:64-119`); `preparar_nuevo_nivel()` y `_reanclar_tiempos()` (`juego.py:131-138`) reanclan movimiento y disparo, también al salir de una pausa por *resize*. `prueba_entidades.py` verifica que todos son `> 0` tras reiniciar.

### 4.7. Temporizador de transición avanza durante la pausa por *resize* — Alta

- **Causa:** `tiempo_inicio_nivel` se fija con `time.monotonic()` (`juego.py:538`) y se consulta en `juego.py:536-541`, después de la rama que detecta una terminal más pequeña que 70×25 (`juego.py:500-505`). Si la terminal se reduce durante el mensaje de cambio de nivel, el reloj sigue corriendo mientras la partida está pausada; al restaurar el tamaño el mensaje puede haberse saltado.
- **Corrección sugerida:** pausar y reanclar `tiempo_inicio_nivel` al entrar y salir del estado de tamaño inválido, igual que se hace con el resto del bucle.

---

## 5. Calidad, POO y mantenimiento

- **Constantes unificadas (resuelto).** `VIDAS_INICIALES`, `PUNTOS_ENEMIGO_*`, `N_INICIAL`/`INCREMENTO_N`/`N_MAXIMO`, `COLUMNAS_ENEMIGOS`, `SEPARACION_ENEMIGOS_X`, `SEPARACION_FILAS_ENEMIGOS`, `MARGEN_DESCENSO_ENEMIGOS` y los intervalos se leen desde `configuracion.py:17-45`. Se eliminaron `VELOCIDAD_ENEMIGOS`, `VELOCIDAD_PROYECTILES`, `FILAS_ENEMIGOS` y las antiguas constantes de progresión.
- **Movimiento vertical muerto.** `Jugador.mover()` calcula y limita `dy` (`jugador.py:27-35`), pero `_reanclar_jugador()` (`juego.py:310-319`) fuerza la posición a `area_alto - 4` en cada frame y la tabla de movimientos solo pasa `dy=0` (`juego.py:325-332`). No es requisito del PDF; está documentado como decisión de diseño en `SpaceInvaders_Explicacion.md` §9.1.
- **Escudos entre niveles.** `preparar_nuevo_nivel()` (`juego.py:616-640`) recrea enemigos pero no los escudos. El PDF no exige regenerarlos; está documentado como decisión intencionada para no perder dificultad.
- **`modulos.txt` (resuelto).** Incluye `ctypes` (`modulos.txt:8`), usado en `invasores.py:3,18-31`.
- **Controles visibles.** `Q` aparece en el menú pero no en la línea de controles del marco (`pantalla.py:213-216`). Añadir `Q: SALIR` si cabe en 70 columnas.
- **Posible *tunneling*.** La colisión exige igualdad exacta de fila (`colisiones.py:24-28`) y los proyectiles avanzan por saltos cada frame; con intervalos bajos un misil puede atravesar un sprite. Revisar el paso por fotograma o comprobar el rango `[y_nueva, y_actual]`.
- **Extras opcionales.** Sin récord persistente y sin sonido; no son requisitos, solo mejoras de `§15`.
- **Ruido en el ZIP.** `debug.log` es output de Crashpad de Chrome, no del juego; `.venv/` y `__pycache__` tampoco deben incluirse en `equipoN.zip`.

---

## 6. Plan de prioridades antes del 01/12 (estado 29/11)

### P0 — Imprescindible para la entrega (1 pendiente)

1. Generar `equipoN.zip` con fuentes, `modulos.txt`, `invasores.py` y **diagrama en JPG** (exportar `diagrama.puml`), sin ejecutables ni dependencias.
2. ~~Implementar la **bomba del jugador** (`B`).~~ Resuelto el 29/11 (§4.1).
3. Implementar la **vida extra** cada N niveles.
4. ~~Ajustar la **velocidad** a `1 seg/N` con N=12 (tras aclarar la interpretación).~~ Resuelto el 29/11 (§4.5).
5. ~~Corregir el **softlock** de la horda y la posición del **jefe**, para que la demo no se trabe en nivel 2.~~ Resuelto en el *working tree* antes de tocar la velocidad.

### P1 — Correcciones de jugabilidad y robustez (1 pendiente)

6. ~~Inicializar los **temporizadores** con `time.monotonic()`.~~ Resuelto en el *working tree*.
7. Pausar el **temporizador de transición** durante el *resize*.
8. ~~Actualizar `modulos.txt` y la documentación (`§15`, `diagrama.puml`) con todos los cambios anteriores.~~ Resuelto el 29/11: `modulos.txt`, `AGENTS.md`, `SpaceInvaders_Explicacion.md`, `diagrama.puml` y este documento están sincronizados; falta solo exportar el JPG.

### P2 — Pulido (si sobra tiempo)

9. Unificar constantes y quitar valores duplicados.
10. Mostrar `Q: SALIR` en el marco.
11. Evitar el *tunneling* de proyectiles.
12. Reconstruir escudos entre niveles y/o persistir el récord.

---

## 7. Verificación y cierre

- Ejecutar `.venv\Scripts\python.exe -B prueba_entidades.py`: pasa con código 0. Ya cubre bomba, colisiones en las filas más bajas, posición del jefe en 70×25, `1 seg/N` (12/13/30 movimientos por segundo), cadencia de 4 disparos/s y drenaje de la cola de teclas. Falta un `assert` para la concesión de vida extra.
- Verificación en TTY real (29/11) con `CreateProcessW` + `WriteConsoleInputW`: menú → partida, movimiento y disparo, y drenaje de teclas (12 columnas de sobrepaso antes, 3 después; 4 disparos/s). Pendiente de comprobar en la demo del 01/12: pulsar `B`, llegar al nivel 2 con el jefe visible y alcanzable, perder las vidas y reducir/restaurar la terminal a mitad de una transición.
- `SpaceInvaders_Explicacion.md` y `diagrama.puml` están sincronizados con el código (29/11); ante conflicto mandan el PDF y el ejecutable.
- **Git:** `.gitignore` ignora `*.md`, así que este archivo se añadió con `git add -f SEGUNDO_FEEDBACK.md`; está incluido en el commit `fcb85aa`.
