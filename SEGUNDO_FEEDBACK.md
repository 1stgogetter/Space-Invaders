# Segundo feedback — Proyecto final de Programación II

**Fecha:** 28/11/2026
**Entrega y presentación:** 01/12/2026, 13:00 h
**Alcance:** revisión completa del enunciado (`ProgII_ProyectoFinal.pdf`) contra el código, los entregables y la documentación.
**Base de análisis:** el estado real en disco (*working tree* del 28/11), **no** el último commit (`d7cce32`, 27/11 17:42). El menú principal, la pantalla de derrota y la adaptación a *resize* existen solo en el *working tree*: `HEAD` no los contiene.

> **Actualización 29/11:** el apartado 4.5 (velocidad `1 seg/N`) ya está resuelto. `Juego._calcular_intervalo_enemigos()` usa `N = min(30, 12 + nivel - 1)` con acumulador de tiempo, y el disparo enemigo pasó a 3.0 s de base para preservar el ritmo. Después se ajustó el control del jugador a 3 columnas por tecla y 0.25 s de *cooldown* (4 disparos/s), descartando el misil a 2 celdas/frame porque dejaba inalcanzable la fila `y=12`. La prueba en TTY real mostró 12 columnas de sobrepaso al soltar `D`; `Controlador.leer_tecla()` drena ahora toda la cola del frame y el sobrepaso quedó en 3 columnas. Ver `SpaceInvaders_Explicacion.md`, §8.1, §11 y §15.

---

## 1. Contexto y metodología

No existe un documento de «primer feedback» en el repositorio, en la carpeta de la asignatura ni en el ZIP de respaldo. La primera ronda quedó registrada como autocrítica en `SpaceInvaders_Explicacion.md`, §15 (líneas 746-797), y se materializó en los dos commits del 27/11 y en los cambios sin commitear del 28/11. Este segundo feedback evalúa **lo que queda después de esa primera ronda**.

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
| Crítica | 4 | Bomba `B` sin implementar, vida extra ausente, *softlock* de la horda, jefe inalcanzable |
| Alta | 3 | Velocidad `1 seg/N`, temporizadores a 0, temporizador de transición corriendo en pausa |
| Media | 4 | Diagrama JPG, ZIP de entrega, constantes duplicadas, escudos no regenerados |
| Baja | 4 | `ctypes` ausente en `modulos.txt`, `Q` no visible en controles, *tunneling*, sin récord persistente |

**Veredicto:** la arquitectura y la POO están en buen estado (encapsulación, tres clases abstractas, polimorfismo, colecciones, dos `lambda`, marcador y bono de oleada centralizados). Sin embargo **no está listo para entregar**: hay cinco incumplimientos directos del PDF —bomba, vida extra, velocidad, diagrama JPG y ZIP— y dos defectos que pueden trabar la partida en vivo (horda inalcanzable y jefe fuera del área). La prioridad es cerrar P0 antes del 01/12 a las 13:00.

---

## 3. Cumplimiento del enunciado

Leyenda: ✅ cumplido · ⚠️ cumplido con reservas · ❌ incumplido.

| Requisito del PDF | Estado | Evidencia / observación |
|---|---|---|
| Ejecución en CLI y ocupar el 100 % de la pantalla | ⚠️ | `invasores.py:37-57` usa `curses.wrapper` e intenta maximizar con `ctypes`; exige ≥70×25 y espera en bucle (`juego.py:421-424`). |
| Menú principal con *Iniciar partida* y *Salir* | ✅ | `juego.py:149-206`; W/S o flechas, Enter/Espacio, `Q` para salir. Solo en el *working tree*. |
| Vidas siempre visibles | ✅ | `pantalla.py:148,171-173` (`VIDAS` en el marco). |
| Nave abajo con cuatro acciones: izquierda, derecha, misiles y **bombas** | ❌ | `juego.py:293-319`: IZQUIERDA/DERECHA/DISPARAR funcionan; `BOMBA` es `pass`. |
| Colisiones que decrementan vidas de jugador y enemigos (1-N vidas) | ✅ | `colisiones.py:5-96`, `nave.py:32-37`. |
| Escudos inmóviles en el tercio inferior que se desintegran | ⚠️ | `escudo.py` y `Juego._reposicionar_escudos()` (`juego.py:257`); no se reconstruyen entre niveles (`juego.py:552-558`). |
| Oleadas en zigzag: al llegar al borde descienden una fila y cambian de dirección | ✅ | `juego.py:603-649`. |
| Al morir un enemigo deja su hueco sin reacomodarse | ✅ | `colisiones.py:54-58` filtra solo los enemigos vivos. |
| Puntos por enemigo | ✅ | `colisiones.py:30-34`, `configuracion.py:18-20`. |
| Puntos extra por limpiar oleada | ✅ | `puntuacion.py:19-25` (`BONO_OLEADA * nivel`), `juego.py:526-550`. |
| Velocidad `1 seg/N`, con **N iniciando en 12** | ❌ | `juego.py:542-550` usa `max(0.25, 0.8 - (nivel-1)*0.08)`; N=12 no aparece en ningún sitio. |
| Vida extra cada cierto número de niveles | ❌ | No hay código: `jugador.py:12` fija 3 vidas e `iniciar_siguiente_nivel()` solo da bonus y velocidad. |
| Derrota con mensaje y puntaje total; cualquier tecla vuelve al menú | ✅ | `juego.py:208-237` (solo en el *working tree*). |
| Una clase por archivo y atributos/métodos encapsulados | ✅ | 16 clases; atributos privados y `@property` en `nave.py:8-24`. |
| Al menos dos clases abstractas (`Nave`, `Proyectil`) | ✅ | Hay tres: `Nave`, `Enemigo` y `Proyectil`. |
| Polimorfismo y colecciones de primera clase | ✅ | `prueba_entidades.py` ejerce `mover()`/`dibujar()` por subclase; listas de enemigos, misiles, bombas y escudos. |
| Al menos dos funciones `lambda` en la ejecución | ✅ | `juego.py:293-299`, tabla `movimientos`. |
| ZIP `equipoN.zip` con código fuente, sin ejecutables | ❌ | No generado. |
| Archivo de texto con los módulos externos | ⚠️ | `modulos.txt` omite `ctypes`, usado en `invasores.py:3,18-31`. |
| Diagrama UML en **JPG** | ❌ | Solo existe la fuente `diagrama.puml` y el bloque PlantUML embebido en la documentación. |
| `invasores.py` ejecutable con `py equipoN/invasores.py` | ✅ | `invasores.py:50-60`. |

---

## 4. Incidencias críticas

### 4.1. Bomba del jugador no operativa — Crítica, requisito directo

- **Síntoma:** el marco anuncia `B: BOMBA` (`pantalla.py:214-216`), pero al pulsar `B` no ocurre nada.
- **Causa:** `juego.py:318-319` es `elif accion == "BOMBA": pass`. Están implementados y sin usar `Jugador.lanzar_bomba()` (`jugador.py:51-56`), `tiempo_ultima_bomba` / `intervalo_bomba = 3.0` (`juego.py:99-100`) y `Colisiones.detectar_bombas()` (`colisiones.py:63-96`), que hoy solo gestiona las bombas enemigas.
- **Impacto:** incumple una de las cuatro acciones exigidas al nave en el enunciado; es visible en cuanto el docente pulse `B`.
- **Corrección sugerida:** replicar el bloque de `DISPARAR` (`juego.py:306-316`) con `self.tiempo_ultima_bomba` y `self.intervalo_bomba`, añadir la bomba a una lista del jugador y definir su objetivo. `Bomba` nace debajo de la nave (`jugador.py:51-56`), así que conviene aclarar en la defensa si el efecto es ofensivo (contra enemigos) o táctico (destruir escudos), y cablear la detección de colisiones correspondiente.

### 4.2. Vida extra por nivel — Crítica, requisito directo

- **Síntoma:** no se otorga nunca una vida adicional al superar oleadas.
- **Causa:** `Jugador.__init__()` fija 3 vidas (`jugador.py:12`); `iniciar_siguiente_nivel()` (`juego.py:526-550`) solo calcula el bono y los intervalos. No existe ningún contador de vidas ganadas.
- **Impacto:** incumple el requisito explícito «vida extra cada cierto número de niveles».
- **Corrección sugerida:** definir `NIVEL_POR_VIDA` en `configuracion.py` (p. ej. 3), contar oleadas completadas y, al alcanzar el múltiplo, incrementar las vidas del jugador con un tope. Mostrar el aviso en `Juego.dibujar_mensaje_nivel()` (`juego.py:584-599`) y actualizar `prueba_entidades.py`.

### 4.3. *Softlock* de la horda descendida — Crítica, bloqueo de partida

- **Síntoma:** tras varios rebotes en los bordes, la formación baja a filas desde las que ningún misil puede alcanzarla; el nivel nunca termina y la partida se queda trabada.
- **Causa:** combinación de tres decisiones:
  1. `Enemigo.mover()` limita Y a `alto - 1` (`enemigo.py:29-32`), es decir hasta 17 en una terminal de 25 filas (`area_alto = 18`).
  2. El jugador se ancla en `area_alto - 4 = 14` (`juego.py:63-66`, `juego.py:278-287`) y el misil nace en `jugador.y - 1 = 13` (`jugador.py:44-49`), subiendo hacia filas menores.
  3. `Colisiones.detectar_misiles()` exige igualdad exacta de fila (`colisiones.py:22-28`) y `Pantalla.dibujar_sprite()` descarta las filas con `posicion_y >= alto - 3` (`pantalla.py:252-258`).
  Resultado: un enemigo en `y >= 14` está por debajo del origen de los misiles y además su sprite queda recortado; no puede ser destruido, y `Juego.ejecutar()` solo avanza de nivel cuando `self.enemigos` está vacío (`juego.py:499-502`).
- **Impacto:** bloqueo definitivo de la partida, incluso en la resolución mínima exigida (70×25).
- **Corrección sugerida:** impedir que la horda descienda por debajo del jugador (p. ej. `min(nueva_y, alto - 6)` en `Enemigo.mover()`, o un límite en `actualizar_enemigos()`), y al llegar al fondo aplicar daño al jugador o reiniciar la formación. Comprobar también que las filas superiores visibles sigan siendo alcanzables.
- **Resuelto en el *working tree*:** `Enemigo.mover()` usa `alto - MARGEN_DESCENSO_ENEMIGOS` (`configuracion.py:44`, `enemigo.py:31-36`). En 70×25 el tope es `12`, la fila más baja alcanzable por un misil; `prueba_entidades.py` verifica 30 descensos consecutivos sin perder alcance.

### 4.4. Jefe inalcanzable en 70×25 — Crítica, bloqueo de partida

- **Síntoma:** a partir del nivel 2 aparece el jefe, pero no se ve completo y jamás recibe daño: el nivel 2 es imposible de limpiar.
- **Causa:** `FabricaEnemigos.crear_formacion()` lo crea en `inicio_y + 15 = 17` (`fabrica_enemigos.py:51-59`) sin tener en cuenta `alto`. Con `area_alto = 18`, su sprite de 4 filas (`enemigo_jefe.py:10-16`) se dibuja en `posicion_y = 4 + 17 + fila` y `dibujar_sprite()` descarta todo lo que supere `alto - 3 = 22` (`pantalla.py:257`): solo se ve 1 de las 4 filas. Además, al estar en `y=17`, por debajo del misil que nace en `y=13` y sube, las colisiones de `colisiones.py:24` nunca se producen. `Enemigo.mover()` ya lo deja en el tope (`alto - 1 = 17`), así que no podrá bajar ni moverse hacia una zona alcanzable.
- **Impacto:** el nivel 2 se vuelve inviable y la demo puede trabarse delante del docente.
- **Corrección sugerida:** calcular la posición del jefe en función de `alto` (p. ej. `min(inicio_y + 15, alto - 8)`) y verificar que `y + len(sprite)` quede dentro del área de juego y por encima del jugador. Añadir un `assert` en `prueba_entidades.py` que compruebe este caso en 70×25.
- **Resuelto en el *working tree*:** `FabricaEnemigos.crear_formacion(ancho, nivel, alto)` calcula `y_jefe = min(17, alto - MARGEN_DESCENSO_ENEMIGOS)` (`fabrica_enemigos.py:64-77`). En 70×25 nace en `y=12`, con las 4 filas visibles; `prueba_entidades.py` comprueba que 3 misiles lo eliminan y suman 50 puntos.

### 4.5. Velocidad `1 seg/N` con N=12 — Alta

- **Causa:** `juego.py:542-550` define su propia progresión (`max(0.25, 0.8 - (nivel-1)*0.08)` y `max(0.45, 1.5 - (nivel-1)*0.12)`), sin relación con el parámetro N=12 que pide el enunciado.
- **Impacto:** incumplimiento literal del requisito; además, la justificación en la defensa queda débil porque no hay una constante que citar.
- **Corrección sugerida:** aclarar la interpretación de «1 seg/N» con el docente y reflejarla explícitamente en `configuracion.py` (p. ej. `VELOCIDAD_INICIAL = 12`) y en el cálculo del intervalo, en lugar de un número mágico `0.8`.

### 4.6. Temporizadores inicializados a 0 — Alta

- **Causa:** `tiempo_movimiento_enemigos`, `tiempo_disparo_enemigo`, `tiempo_ultimo_misil` y `tiempo_ultima_bomba` se ponen a `0` (`juego.py:90-100`), pero las comparaciones usan `time.monotonic()` (`juego.py:605-607`, `juego.py:654-656`). `ahora - 0` es enorme, así que la horda se mueve y dispara en el primer frame, sin gracia ni tiempo de reacción.
- **Corrección sugerida:** inicializar todos los temporizadores con `time.monotonic()` en `reiniciar_partida()` y en `preparar_nuevo_nivel()`.
- **Resuelto en el *working tree*:** `reiniciar_partida()` usa una sola marca `time.monotonic()` para los cuatro temporizadores (`juego.py:77-108`); `preparar_nuevo_nivel()` ya reanclaba movimiento y disparo. `prueba_entidades.py` verifica que todos son `> 0` tras reiniciar.

### 4.7. Temporizador de transición avanza durante la pausa por *resize* — Alta

- **Causa:** `tiempo_inicio_nivel` se fija con `time.monotonic()` (`juego.py:539`) y se consulta en `juego.py:472-477`, después de la rama que detecta una terminal más pequeña que 70×25 (`juego.py:126-135`). Si la terminal se reduce durante el mensaje de cambio de nivel, el reloj sigue corriendo mientras la partida está pausada; al restaurar el tamaño el mensaje puede haberse saltado.
- **Corrección sugerida:** pausar y reanclar `tiempo_inicio_nivel` al entrar y salir del estado de tamaño inválido, igual que se hace con el resto del bucle.

---

## 5. Calidad, POO y mantenimiento

- **Constantes sin uso y valores duplicados.** `VIDAS_INICIALES`, `PUNTOS_ENEMIGO_*`, `VELOCIDAD_ENEMIGOS`, `VELOCIDAD_PROYECTILES`, `FILAS_ENEMIGOS` y `COLUMNAS_ENEMIGOS` (`configuracion.py:17-31`) no se leen; los mismos valores aparecen hardcodeados en `jugador.py:12`, `fabrica_enemigos.py:14-15` (`columnas = 6`, `separacion_x = 9`) y `juego.py:91-100`. Unificar antes de la defensa: es una pregunta fácil del tribunal.
- **Movimiento vertical muerto.** `Jugador.mover()` calcula y limita `dy` (`jugador.py:28-36`), pero `_reanclar_jugador()` (`juego.py:278-287`) fuerza la posición a `area_alto - 4` en cada frame y la tabla de movimientos solo pasa `dy=0` (`juego.py:293-299`). No es requisito del PDF, pero conviene documentarlo como decisión de diseño o eliminar el código muerto.
- **Escudos entre niveles.** `preparar_nuevo_nivel()` (`juego.py:552-558`) recrea enemigos pero no los escudos. El PDF no exige regenerarlos; aclarar en la presentación que es intencionado para no perder dificultad.
- **`modulos.txt`.** Falta `ctypes` (`invasores.py:3,18-31`). Actualizar la lista antes de empaquetar.
- **Controles visibles.** `Q` aparece en el menú pero no en la línea de controles del marco (`pantalla.py:214-216`). Añadir `Q: SALIR` si cabe en 70 columnas.
- **Posible *tunneling*.** La colisión exige igualdad exacta de fila (`colisiones.py:24-28`) y los proyectiles avanzan por saltos cada frame; con intervalos bajos un misil puede atravesar un sprite. Revisar el paso por fotograma o comprobar el rango `[y_nueva, y_actual]`.
- **Extras opcionales.** Sin récord persistente y sin sonido; no son requisitos, solo mejoras de `§15`.
- **Ruido en el ZIP.** `debug.log` es output de Crashpad de Chrome, no del juego; `.venv/` y `__pycache__` tampoco deben incluirse en `equipoN.zip`.

---

## 6. Plan de prioridades antes del 01/12

### P0 — Imprescindible para la entrega

1. Generar `equipoN.zip` con fuentes, `modulos.txt`, `invasores.py` y **diagrama en JPG** (exportar `diagrama.puml`), sin ejecutables ni dependencias.
2. Implementar la **bomba del jugador** (`B`).
3. Implementar la **vida extra** cada N niveles.
4. Ajustar la **velocidad** a `1 seg/N` con N=12 (tras aclarar la interpretación).
5. ~~Corregir el **softlock** de la horda y la posición del **jefe**, para que la demo no se trabe en nivel 2.~~ Resuelto en el *working tree* antes de tocar la velocidad.

### P1 — Correcciones de jugabilidad y robustez

6. ~~Inicializar los **temporizadores** con `time.monotonic()`.~~ Resuelto en el *working tree*.
7. Pausar el **temporizador de transición** durante el *resize*.
8. Actualizar `modulos.txt` y la documentación (`§15`, `diagrama.puml`) con todos los cambios anteriores.

### P2 — Pulido (si sobra tiempo)

9. Unificar constantes y quitar valores duplicados.
10. Mostrar `Q: SALIR` en el marco.
11. Evitar el *tunneling* de proyectiles.
12. Reconstruir escudos entre niveles y/o persistir el récord.

---

## 7. Verificación y cierre

- Ejecutar `.venv\Scripts\python.exe prueba_entidades.py`; la suite actual pasa, pero conviene ampliarla con `assert` para: bomba del jugador, concesión de vida extra, colisión en las filas más bajas y posición del jefe en 70×25.
- Probar en una TTY interactiva de al menos 70×25: menú → iniciar → pulsar `B` → llegar al nivel 2 y confirmar que el jefe es visible y alcanzable → dejar que la horda descienda y comprobar que nunca queda por debajo del jugador → perder las vidas y verificar que cualquier tecla devuelve al menú → reducir y restaurar el tamaño de la terminal a mitad de una transición.
- `SpaceInvaders_Explicacion.md` debe quedar sincronizada con el código; ante conflicto mandan el PDF y el ejecutable.
- **Git:** `.gitignore` ignora `*.md`, así que este archivo hay que añadirlo con `git add -f SEGUNDO_FEEDBACK.md` si se quiere versionar.
