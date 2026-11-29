# Space Invaders — Documentación completa del proyecto

> Proyecto de la asignatura **Programación II** (3er Semestre). Juego tipo *Space Invaders* implementado en **Python** y ejecutado **dentro de la terminal** mediante `curses`. No hay librerías gráficas ni assets externos: los sprites son texto ASCII coloreado.

---

## Índice

1. [Visión general](#1-visión-general)
2. [Estructura de archivos](#2-estructura-de-archivos)
3. [Requisitos e instalación](#3-requisitos-e-instalación)
4. [Arquitectura general](#4-arquitectura-general)
5. [Punto de entrada: `invasores.py`](#5-punto-de-entrada-invasorespy)
6. [Configuración: `recursos/configuracion.py`](#6-configuración-recursosconfiguracionpy)
7. [Capa de entidades (`entidades/`)](#7-capa-de-entidades-entidades)
8. [Capa del sistema (`sistema/`)](#8-capa-del-sistema-sistema)
9. [Bucle principal y ciclo de vida](#9-bucle-principal-y-ciclo-de-vida)
10. [Sistema de colisiones detallado](#10-sistema-de-colisiones-detallado)
11. [Niveles y dificultad progresiva](#11-niveles-y-dificultad-progresiva)
12. [Coordenadas y render](#12-coordenadas-y-render)
13. [POO y patrones de diseño](#13-poo-y-patrones-de-diseño)
14. [Scripts de prueba](#14-scripts-de-prueba)
15. [Estado actual, pendientes y detalles curiosos](#15-estado-actual-pendientes-y-detalles-curiosos)
16. [Referencia rápida de archivos](#16-referencia-rápida-de-archivos)
17. [Diagrama de clases](#17-diagrama-de-clases)

---

## 1. Visión general

| Aspecto | Detalle |
|---|---|
| Lenguaje | Python (se han ejecutado versiones 3.12 y 3.14, según `__pycache__`) |
| Interfaz | Terminal con `curses` (texto ASCII + colores ANSI) |
| Dependencias | Solo `windows-curses` en Windows; en Linux/macOS `curses` viene en la stdlib |
| Build | No existe (no hay Makefile, CMake ni scripts de compilación) |
| Repositorio Git | Sí: repositorio local en la rama `main` (commit inicial) |
| Controles | `A/D` o flechas = mover, `Espacio` = disparar, `B` = bomba (sin implementar), `Q` = salir |
| Requisito de terminal | Mínimo **70 columnas × 25 filas** |
| FPS | ~20 (bucle con `time.sleep()` para completar 0.05 s por iteración) |

La finalidad didáctica del proyecto es demostrar **herencia, clases abstractas, encapsulación, polimorfismo y el patrón Factory**, además de conceptos de motor de juego (bucle de actualización/dibujo, temporizadores, colisiones y estados de transición).

---

## 2. Estructura de archivos

```
SpaceInvaders/
│
├── invasores.py                  # Punto de entrada: maximiza terminal y lanza curses.wrapper
├── prueba_entidades.py           # Test por consola (sin curses) de las clases del dominio
├── prueba_pantalla.py            # Test visual de la capa de render con curses
├── requirements.txt              # windows-curses
├── modulos.txt                   # Documentación de dependencias y módulos usados
├── diagrama.puml                 # Diagrama de clases en PlantUML (§17)
│
├── recursos/
│   ├── __init__.py
│   └── configuracion.py          # Constantes globales: tamaños, colores, vidas, puntos, velocidades
│
├── entidades/                    # Modelo del dominio (POO)
│   ├── __init__.py
│   ├── nave.py                   # Nave(ABC): base abstracta con x/y/vidas
│   ├── jugador.py                # Jugador(Nave)
│   ├── enemigo.py                # Enemigo(Nave): base abstracta con puntos
│   ├── enemigo_bajo.py           # 1 vida, 10 puntos
│   ├── enemigo_medio.py          # 2 vidas, 20 puntos
│   ├── enemigo_jefe.py           # 3 vidas, 50 puntos
│   ├── proyectil.py              # Proyectil(ABC): base abstracta
│   ├── misil.py                  # Misil(Proyectil): sube
│   ├── bomba.py                  # Bomba(Proyectil): baja
│   ├── escudo.py                 # Escudo destructible celda a celda
│   └── fabrica_enemigos.py       # FabricaEnemigos: patrón Factory de formaciones
│
└── sistema/                      # Motor / orquestación
    ├── __init__.py
    ├── juego.py                  # Juego: estados, bucle y reglas (789 líneas)
    ├── pantalla.py               # Pantalla: marco, texto centrado y sprites (268 líneas)
    ├── controlador.py            # Controlador: traducción de teclas (64 líneas)
    ├── colisiones.py             # Colisiones: lógica estática de impactos
    └── puntuacion.py             # Puntuacion: marcador del jugador
```

No hay carpeta de recursos gráficos: los sprites viven dentro de los métodos `dibujar()` de cada entidad.

---

## 3. Requisitos e instalación

`requirements.txt` contiene una única línea:

```
windows-curses
```

`modulos.txt` declara `windows-curses` como única dependencia externa y lista los módulos de la biblioteca estándar usados: `abc`, `ctypes`, `curses`, `os`, `random`, `time`. Insiste en que **no se usan librerías especializadas en videojuegos** (nada de pygame/SDL/raylib).

### Ejecución desde PowerShell

```powershell
# 1. Crear el entorno virtual (ya existe una carpeta .venv en el proyecto)
python -m venv .venv

# 2. Instalar dependencias
.venv\Scripts\pip install -r requirements.txt

# 3. Ejecutar el juego
.venv\Scripts\python invasores.py

# 4. Scripts de prueba (opcionales)
.venv\Scripts\python prueba_entidades.py
.venv\Scripts\python prueba_pantalla.py
```

En Linux/macOS basta `python invasores.py`, porque `curses` forma parte de la biblioteca estándar.

Si la terminal es más pequeña de 70×25, el juego muestra el aviso *"Terminal demasiado pequena. Se necesitan al menos 70x25."* y espera a que se redimensione (o a `Q`) antes de mostrar el menú (`sistema/juego.py:140-168`).

---

## 4. Arquitectura general

El proyecto sigue una separación en capas sencilla:

```
                    invasores.py
                         │
                  curses.wrapper(ejecutar)
                         │
                  ┌──────▼──────┐
                  │    Juego    │  (sistema/juego.py)
                  │  orquesta   │
                  └──┬───┬───┬──┘
       ┌─────────────┘   │   └──────────────┐
       ▼                 ▼                  ▼
  ┌─────────┐      ┌────────────┐     ┌────────────┐
  │Pantalla │      │Controlador │     │ Colisiones │
  │(curses) │      │  (teclas)  │     │ (estáticas)│
  └─────────┘      └────────────┘     └─────┬──────┘
                                            │ opera sobre
                    ┌───────────────────────┼───────────────────┐
                    ▼                       ▼                   ▼
             ┌─────────────┐         ┌────────────┐      ┌──────────┐
             │FabricaEnemigos│──────▶│  Entidades │      │  Escudos │
             └─────────────┘  crea   │ Jugador /  │      │ (matriz) │
                                     │ Enemigos / │      └──────────┘
                                     │ Proyectiles│
                                     └────────────┘
```

- **`Juego`** es la clase central: posee el estado de la partida (marcador, nivel, vidas del jugador, listas de entidades y temporizadores) y decide **qué se actualiza y qué se dibuja**.
- **`Pantalla`** encapsula todo lo relacionado con `curses` (colores, marco y dibujo de sprites). El resto del código no llama a `addstr()` directamente salvo el propio marco.
- **`Controlador`** convierte códigos de tecla en acciones semánticas (`"IZQUIERDA"`, `"DISPARAR"`, ...).
- **`Colisiones`** es una clase de métodos estáticos sin estado: recibe listas de entidades, las muta cuando hay impacto y devuelve las listas resultantes.
- **`Puntuacion`** encapsula el marcador: `Juego` le suma los puntos que devuelve `Colisiones` y lee su valor para el marco.
- **`FabricaEnemigos`** concentra la creación de la formación de enemigos.
- **`configuracion.py`** centralized constants de tamaño, colores y valores iniciales.

---

## 5. Punto de entrada: `invasores.py`

Dos funciones y el bloque `if __name__ == "__main__":`.

### `maximizar_terminal()` (líneas 9-34)

Usa `ctypes` para maximizar la consola **antes** de iniciar `curses`:

1. Solo actúa en Windows (`os.name == "nt"`).
2. Si existe la variable de entorno `WT_SESSION` → está en **Windows Terminal**: obtiene la ventana con `user32.GetForegroundWindow()`.
3. Si no → consola clásica: `kernel32.GetConsoleWindow()`.
4. Llama a `user32.ShowWindow(ventana, 3)`, donde `3` es `SW_MAXIMIZE`.
5. Todo envuelto en `try/except Exception: pass` para que un fallo no impida arrancar el juego.

### `ejecutar(ventana)` (líneas 37-47)

Configura la terminal:

```python
curses.curs_set(0)     # ocultar cursor
curses.noecho()        # no mostrar teclas escritas
curses.cbreak()        # lectura inmediata, sin esperar Enter
ventana.keypad(True)   # habilitar teclas especiales (flechas)

juego = Juego(ventana)
juego.ejecutar()
```

### Bloque principal (líneas 50-60)

```python
try:
    maximizar_terminal()
    curses.wrapper(ejecutar)
except KeyboardInterrupt:
    print("Juego interrumpido.")
```

`curses.wrapper` inicializa y **restaura automáticamente** la terminal incluso si se lanza una excepción; por eso la configuración manual se hace dentro de `ejecutar`.

---

## 6. Configuración: `recursos/configuracion.py`

45 líneas con todas las constantes globales:

| Constante | Valor | Uso real |
|---|---|---|
| `ANCHO_MINIMO`, `ALTO_MINIMO` | `70`, `25` | Validación en `Pantalla.pantalla_valida()` |
| `COLOR_JUGADOR` … `COLOR_ESCUDO` | `1` … `8` | IDs de los pares de colores de `curses` |
| `VIDAS_INICIALES` | `3` | `Jugador.__init__` |
| `PUNTOS_ENEMIGO_BAJO/MEDIO/JEFE` | `10/20/50` | `EnemigoBajo`/`EnemigoMedio`/`EnemigoJefe` |
| `BONO_OLEADA` | `100` | `Puntuacion.sumar_oleada()`: bono por oleada completada |
| `N_INICIAL`, `INCREMENTO_N`, `N_MAXIMO` | `12`, `1`, `30` | Fórmula `1 seg/N` del enunciado: N crece por nivel y se topa en 30 |
| `INTERVALO_DISPARO_ENEMIGO` | `3.0` | Intervalo inicial del disparo enemigo |
| `INTERVALO_MISIL_JUGADOR` | `0.25` | *Cooldown* del jugador (4 disparos/s) |
| `INTERVALO_FRAMES` | `0.05` | Duración del frame y del aviso de tamaño |
| `INTERVALO_DISPARO_ENEMIGO_MINIMO`, `REDUCCION_INTERVALO_DISPARO` | `1.2`, `0.12` | Progresión del disparo enemigo |
| `COLUMNAS_ENEMIGOS`, `SEPARACION_ENEMIGOS_X`, `SEPARACION_FILAS_ENEMIGOS` | `6`, `9`, `5` | Formación en `FabricaEnemigos` |
| `MARGEN_DESCENSO_ENEMIGOS` | `6` | Tope de descenso de la horda (`Enemigo.mover()`) y del jefe (`FabricaEnemigos`) |

Se eliminaron `VELOCIDAD_PROYECTILES` (`0.08`), `FILAS_ENEMIGOS` (`3`) y las antiguas constantes de velocidad de la horda (`VELOCIDAD_ENEMIGOS`, `INTERVALO_ENEMIGOS_MINIMO`, `REDUCCION_INTERVALO_ENEMIGOS`): las dos primeras no representaban valores reales y las últimas fueron sustituidas por la fórmula `1 seg/N` del enunciado.

Tabla de colores configurada en `Pantalla.configurar_colores()` (`sistema/pantalla.py:53-103`):

| ID | Entidad | Color `curses` |
|---|---|---|
| 1 | Jugador | Verde |
| 2 | Enemigo bajo | Cian |
| 3 | Enemigo medio | Amarillo |
| 4 | Enemigo jefe | Rojo |
| 5 | Misil | Blanco |
| 6 | Bomba | Magenta |
| 7 | Texto | Blanco |
| 8 | Escudo | Verde |

Todos con fondo negro (`curses.COLOR_BLACK`).

---

## 7. Capa de entidades (`entidades/`)

### 7.1 Jerarquía de clases

```
Nave (ABC)                         Proyectil (ABC)
├── Jugador                        ├── Misil
└── Enemigo (ABC)                  └── Bomba
    ├── EnemigoBajo
    ├── EnemigoMedio
    └── EnemigoJefe

Escudo  (clase independiente, no hereda de Nave)
FabricaEnemigos  (Factory estático)
```

### 7.2 `Nave` — `entidades/nave.py`

Clase base abstracta (29 líneas) que define el contrato común:

- **Atributos privados** con *name mangling*: `self.__x`, `self.__y`, `self.__vidas`.
- **Solo getters** públicos mediante `@property`: `x`, `y`, `vidas`. No hay setters públicos.
- `_establecer_posicion(x, y)` es un método **protegido** para que las subclases puedan mover la nave sin exponer los atributos.
- `recibir_danio(cantidad=1)` → `self.__vidas = max(0, self.__vidas - cantidad)` (nunca baja de 0).
- `esta_viva()` → `self.__vidas > 0`.
- Métodos abstractos: `mover(dx, dy, ancho, alto)` y `dibujar()`.

### 7.3 `Jugador` — `entidades/jugador.py`

- `ANCHO = 5` (usado para limitar el movimiento horizontal).
- `super().__init__(x, y, VIDAS_INICIALES)` → **3 vidas** desde `configuracion.py`.
- El *cooldown* real está en `Juego`; se eliminaron los atributos `__tiempo_disparo` y `__tiempo_bomba`, que nunca se usaban.
- `mover()` calcula `nueva_x` y `nueva_y` y las acota con `max(0, min(..., límite))`. El límite vertical usa `len(self.dibujar())` (3 filas) para no salirse del área.
- `disparar()` devuelve `Misil(self.x + 2, self.y - 1)` (encima de la nave).
- `lanzar_bomba()` devuelve `Bomba(self.x + 2, self.y + 2)` (debajo), pero **nunca se invoca**.
- Sprite:

```
  A  
 /|\ 
/___\\
```

### 7.4 `Enemigo` — `entidades/enemigo.py`

- Añade `__puntos` con getter `puntos`.
- `mover()` calcula el ancho del sprite con `max(len(linea) for linea in self.dibujar())` y acota `x` e `y`.
- `disparar()` devuelve `Bomba(self.x + 1, self.y + len(self.dibujar()))`, justo debajo del sprite.
- `dibujar()` sigue siendo abstracto: las subclases solo aportan sprite, vidas y puntos.

| Clase | Vidas | Puntos | Sprite |
|---|---:|---:|---|
| `EnemigoBajo` | 1 | 10 | `\__/`, `/_\` (2 filas) |
| `EnemigoMedio` | 2 | 20 | `.-^-.`, `\|o o\|`, `\___/` (3 filas) |
| `EnemigoJefe` | 3 | 50 | ` /MMM\ `, `\| O O \|`, `\|  V  \|`, ` \___/ ` (4 filas) |

### 7.5 `Proyectil` — `entidades/proyectil.py`

- Atributos **protegidos** `_x`, `_y`, `_velocidad` (distinto de `Nave`, que usa privados).
- Getters `x`, `y`.
- `esta_en_pantalla(alto)` → `0 <= self._y < alto`.
- Abstractos `mover()` y `dibujar()`.

| Clase | Velocidad | `mover()` | `dibujar()` |
|---|---:|---|---|
| `Misil` | 1 | `_y -= _velocidad` (sube) | `"\|"` |
| `Bomba` | 1 | `_y += _velocidad` (baja) | `"*"` |

### 7.6 `Escudo` — `entidades/escudo.py`

No hereda de `Nave`: su daño es **por celda**, no por puntos de vida.

```python
self.estructura = [
    "  ████  ",
    " ██████ ",
    "██    ██"
]
```

- `recibir_danio(x, y)`:
  1. `fila = y - self.y`, `columna = x - self.x`.
  2. Si la fila o la columna están fuera de la matriz → `False`.
  3. Si esa celda ya es un espacio → `False`.
  4. Si no, convierte la línea en lista, pone `" "` en la celda, vuelve a unir y devuelve `True`.
- `dibujar()` devuelve la matriz actual.
- `esta_destruido()` → `all(linea.strip() == "" for linea in self.estructura)`.

### 7.7 `FabricaEnemigos` — `entidades/fabrica_enemigos.py`

Un único `@staticmethod crear_formacion(ancho, nivel, alto)`:

- `columnas = 6`, `separacion_x = 9`.
- `inicio_x = max(1, (ancho - 6*9) // 2)` → formación centrada.
- `inicio_y = 2`.
- Fila 1: 6 × `EnemigoBajo` en `y=2`.
- Fila 2: 6 × `EnemigoMedio` en `y=7`.
- Fila 3: 6 × `EnemigoMedio` en `y=12`.
- Si `nivel >= 2`: añade un `EnemigoJefe` en `x = ancho//2 - 4`, `y = min(17, alto - MARGEN_DESCENSO_ENEMIGOS)`. En 70×25 queda en `y = 12` (fila más baja alcanzable por un misil).

Devuelve una lista de 18 enemigos (nivel 1) o 19 (nivel ≥ 2). Usa `COLUMNAS_ENEMIGOS`, `SEPARACION_ENEMIGOS_X`, `SEPARACION_FILAS_ENEMIGOS` y `MARGEN_DESCENSO_ENEMIGOS` de `configuracion.py`; el desplazamiento vertical es `+5`, `+2*5` y `+3*5`.

---

## 8. Capa del sistema (`sistema/`)

### 8.1 `Controlador` — `sistema/controlador.py` (64 líneas)

```python
self.ventana.nodelay(True)    # getch() no bloquea
self.ventana.keypad(True)     # flechas como códigos KEY_LEFT/KEY_RIGHT
```

`leer_tecla_cruda()` devuelve el entero de `getch()` (`-1` si no hay tecla, porque `nodelay` está activo); `leer_tecla()` drena **todas** las teclas pendientes del frame y devuelve la última acción reconocible (o `None` si no hubo ninguna). Así la repetición del teclado, más rápida que los 20 fps del juego, no deja una cola que siga moviendo al jugador después de soltar la tecla:

| Tecla | Acción devuelta |
|---|---|
| `w`, `W`, `curses.KEY_UP` | `"ARRIBA"` (menú) |
| `s`, `S`, `curses.KEY_DOWN` | `"ABAJO"` (menú) |
| `a`, `A`, `curses.KEY_LEFT` | `"IZQUIERDA"` |
| `d`, `D`, `curses.KEY_RIGHT` | `"DERECHA"` |
| `Espacio` | `"DISPARAR"` |
| `Enter` (`10`, `13`, `KEY_ENTER`) | `"CONFIRMAR"` |
| `b`, `B` | `"BOMBA"` |
| `q`, `Q` | `"SALIR"` |
| Cualquier otra / ninguna | `None` |

`vaciar_teclas()` descarta las teclas pendientes (máximo 32 lecturas) al entrar en cada pantalla para que una pulsación anterior no dispare una transición nueva. En derrota se usa `leer_tecla_cruda()` directamente: cualquier tecla devuelve al menú.

### 8.2 `Pantalla` — `sistema/pantalla.py` (268 líneas)

**Geometría** (`__init__`, líneas 20-31):

```python
self.alto, self.ancho = ventana.getmaxyx()
self.area_x = 2
self.area_y = 4
self.area_ancho = max(0, self.ancho - 4)
self.area_alto  = max(0, self.alto - 7)
```

Es decir, el área de juego está rodeada por un marco de 2 columnas a cada lado, 4 filas arriba y 3 abajo. Todas las entidades usan coordenadas **relativas al área**; `dibujar_sprite()` suma los offsets.

**Métodos principales:**

| Método | Comportamiento |
|---|---|
| `configurar_colores()` | Registra los 8 pares de colores (`curses.start_color()` + `init_pair`). |
| `actualizar_dimensiones()` | `curses.update_lines_cols()` + `getmaxyx()`; recalcula `area_ancho`/`area_alto` si cambió el tamaño. |
| `pantalla_valida()` | `ancho >= 70 and alto >= 25`. |
| `limpiar()` | `ventana.erase()`. |
| `dibujar_texto(y, x, texto, color=COLOR_TEXTO)` | Comprueba límites, trunca el texto a `ancho - x - 1` y aplica `curses.color_pair`. |
| `dibujar_texto_centrado(fila, texto, color=COLOR_TEXTO)` | Centrado horizontal con `max(0, (ancho - len(texto)) // 2)`; lo usan el menú, la derrota y el mensaje de nivel. |
| `dibujar_marco(puntos, nivel, vidas)` | Dibuja borde superior, título centrado `" SPACE INVADERS "`, estadísticas centradas, separadores, bordes laterales, línea de controles y borde final. Sale temprano si la terminal no es válida. |
| `dibujar_sprite(x, y, sprite, color)` | Para cada fila: `posicion_y = area_y + y + fila`, `posicion_x = area_x + x`; descarta filas fuera de `0..alto-3` y recorta la línea al ancho disponible. |
| `actualizar()` | `ventana.refresh()`. |

**Estadísticas del marco** (líneas 170-193):

```python
estadisticas = (
    f"PUNTOS: {puntos:06d}     "
    f"NIVEL: {nivel:02d}     "
    f"VIDAS: {vidas}"
)
```

Hay una versión alternativa comentada (líneas 178-182) que las alineaba a la izquierda en `x=3`; la activa las centra.

**Controles mostrados** (líneas 214-223): `"A/D: MOVER   ESPACIO: DISPARAR   B: BOMBA"`. La tecla `Q` para salir **no se menciona** en pantalla, aunque el controlador la reconoce.

### 8.3 `Colisiones` — `sistema/colisiones.py` (193 líneas)

Tres `@staticmethod` sin estado. El principio clave: **colisión por carácter**, no por rectángulo. Se comprueba que el carácter del sprite en la posición del proyectil no sea un espacio.

#### `detectar_misiles(misiles, enemigos, escudos)`

Por cada misil:

1. Recorre los enemigos **vivos**.
2. Para cada fila del sprite, si `enemigo.y + fila == misil.y` y `enemigo.x <= misil.x < enemigo.x + len(linea)` y `linea[misil.x - enemigo.x] != " "`:
   - `enemigo.recibir_danio()`.
   - Marca `impacto = True`.
   - Si el enemigo murió, suma `enemigo.puntos`.
   - `break` (un misil solo hiere a un enemigo por frame).
3. Si no impactó contra enemigos, prueba los escudos con `escudo.recibir_danio(misil.x, misil.y)`.
4. Si hubo impacto, el misil **no** se conserva; si no, se añade a `misiles_restantes`.
5. Al final filtra los enemigos muertos con `esta_viva()`.

Devuelve `(misiles_restantes, enemigos_vivos, puntos_obtenidos)`.

#### `detectar_bombas(bombas, jugador, escudos)`

Por cada bomba:

1. Primero prueba los escudos (`recibir_danio`) → si impacta, se descarta la bomba.
2. Si no, recorre el sprite del jugador con la misma comparación por carácter; si hay carácter no vacío, `jugador.recibir_danio()`.
3. Devuelve `bombas_restantes`.

#### `detectar_bombas_jugador(bombas, enemigos, escudos)`

Por cada bomba del jugador:

1. Comprueba el impacto directo por carácter contra enemigos vivos.
2. Si no hubo impacto directo, prueba los escudos con `recibir_danio()`.
3. Si impactó, aplica una explosión a todos los enemigos vivos que tengan algún carácter de su sprite a distancia `<= Bomba.RADIO_EXPLOSION` (`5`) de la bomba, con `Bomba.DANIO_EXPLOSION` (`2`) una sola vez por enemigo; suma `enemigo.puntos` si muere.
4. Devuelve `(bombas_restantes, enemigos_vivos, puntos_obtenidos)`.

Consecuencias de este orden:

- Los **escudos protegen tanto al jugador como a los enemigos**: misiles propios y bombas ajenas los erosionan; las bombas del jugador también pueden impactarlos y explotar.
- Las bombas del jugador **sí dañan a los enemigos** en área; las bombas enemigas nunca dañan a otros enemigos.
- Los misiles **nunca** dañan al jugador.
- Hay un solo impacto directo por proyectil por fotograma; la explosión de una bomba del jugador es la excepción y puede afectar a varios enemigos a la vez.

### 8.4 `sistema/puntuacion.py`

Define `Puntuacion`, que encapsula el marcador (`__puntos` privado con getter `puntos`, `sumar()`, `sumar_oleada()` y `reiniciar()`). `Juego` crea una instancia en `__init__`, le suma en `detectar_colisiones()` el valor devuelto por `Colisiones.detectar_misiles()` y lee `puntos` para dibujar el marco. `sumar_oleada(nivel)` calcula `BONO_OLEADA * nivel`, lo acumula con `sumar()` y devuelve el bono para mostrarlo. `Colisiones` sigue devolviendo un entero y no conoce la clase `Puntuacion`.

---

## 9. Bucle principal y ciclo de vida

### 9.1 Inicialización — `Juego.__init__()` (`sistema/juego.py:47-62`)

`__init__` crea `Pantalla`, `Controlador`, `Puntuacion`, fija `duracion_mensaje_nivel = 2.0` y delega el resto del estado a `reiniciar_partida()` (`sistema/juego.py:64-119`).

| Estado | Valor inicial |
|---|---|
| `pantalla`, `controlador` | Instancias creadas a partir de la ventana de `curses` |
| `estado` | `MENU` (constantes `MENU`, `JUGANDO`, `DERROTA` en `sistema/juego.py:40-42`) |
| `opcion_menu`, `puntos_finales` | `0` (Iniciar partida), `0` |
| `puntuacion`, `nivel` | `Puntuacion()` en `__init__`; `reiniciar_partida()` la pone a 0 y el nivel a `1` |
| `ultimo_bono` | `0` (se actualiza al limpiar una oleada) |
| `cambiando_nivel`, `tiempo_inicio_nivel`, `duracion_mensaje_nivel` | `False`, `time.monotonic()`, `2.0` s |
| `jugador` | `Jugador(ancho // 2 - 2, alto - 4)` (se **recrea** en cada partida) |
| `ancho`, `alto` | `pantalla.area_ancho`, `pantalla.area_alto` (se recalculan en cada partida) |
| `enemigos` | `FabricaEnemigos.crear_formacion(ancho, 1, alto)` |
| `escudos` | 3 escudos creados en `(0, 0)` y colocados por `_reposicionar_escudos()`: `separacion = ancho // 4`, `y = alto - 12`, `x = separacion*(i+1) - ancho_escudo//2` con clamp (se **recrean** en cada partida) |
| `direccion_enemigos` | `1` (derecha) |
| `tiempo_movimiento_enemigos` / `intervalo_enemigos` | `time.monotonic()` / `1/12` s en el nivel 1 (`Juego._calcular_intervalo_enemigos()`) |
| `tiempo_disparo_enemigo` / `intervalo_disparo_enemigo` | `time.monotonic()` / `3.0` s (desde `INTERVALO_DISPARO_ENEMIGO`) |
| `tiempo_ultimo_misil` / `intervalo_misil` | `time.monotonic()` / `0.25` s (*cooldown* del jugador, desde `INTERVALO_MISIL_JUGADOR`) |
| `tiempo_ultima_bomba` / `intervalo_bomba` | `time.monotonic()` / `3.0` s (bomba del jugador: 2 por nivel) |
| `misiles`, `bombas_enemigas` | Listas vacías |
| `ejecutando` | `True` |

`reiniciar_partida()` restaura **todos** los intervalos desde `configuracion.py`, no solo los temporizadores: sin ello, una segunda partida heredaría la velocidad reducida del último nivel alcanzado. La duración del frame (`INTERVALO_FRAMES = 0.05`) también sale de ahí. `actualizar_enemigos()` y `disparar_enemigos()` acumulan el tiempo con `tiempo += intervalo` (en lugar de reiniciarlo a `ahora`) para que un segundo produzca exactamente `N` movimientos aunque el frame dure `0.05` s.

### 9.2 `ejecutar()` (`sistema/juego.py:482-588`)

```
mientras terminal inválida ──▶ aviso + actualizar_dimensiones()
                              Q ──▶ return
        ▼
┌────────────────────── while ejecutando ──────────────────────┐
│ inicio = time.monotonic()                                   │
│ pantalla.actualizar_dimensiones()                           │
│ ¿terminal inválida? ──sí──▶ aviso; Q sale; sleep; continue  │
│ ancho/alto = área actual                                    │
│                                                             │
│ estado MENU ─────▶ procesar_menu(); dibujar_menu()          │
│ estado DERROTA ──▶ procesar_derrota(); dibujar_derrota()    │
│ estado JUGANDO ──▶ si cambiaron dims: adaptar_redimension() │
│    si cambiando_nivel:                                      │
│       ¿pasaron 2 s? ──sí──▶ preparar_nuevo_nivel(); flag=False
│                     ──no──▶ dibujar_mensaje_nivel()         │
│    si no:                                                   │
│       procesar_teclas(); actualizar_enemigos()              │
│       disparar_enemigos(); actualizar_proyectiles()         │
│       detectar_colisiones()                                 │
│       si no quedan enemigos: iniciar_siguiente_nivel()      │
│                              dibujar_mensaje_nivel()        │
│       si no: dibujar()                                      │
│    si vidas <= 0: puntos_finales = marcador; estado=DERROTA │
│                                                             │
│ time.sleep(max(0, 0.05 - (monotonic() - inicio)))           │
└─────────────────────────────────────────────────────────────┘
```

Puntos clave:

- El bucle usa `time.monotonic()` para **calcular el tiempo transcurrido y dormir solo lo necesario**, manteniendo ~20 FPS incluso si el trabajo de la iteración tarda.
- La validación de 70×25 se repite **cada frame** y también antes de entrar al bucle; ahora el aviso espera de verdad a que se redimensione o a que se pulse `Q`, porque usa `leer_tecla_cruda()` en vez de un `getch()` no bloqueante (ver §12).
- `ejecutar()` es un despachador de estados. En `MENU` y `DERROTA` no se mueven entidades ni se llama a `adaptar_redimension()`.
- Si una pantalla cambia de estado en la misma iteración, no se dibuja la anterior: se evita así un fotograma duplicado o con datos obsoletos.
- Al morir el jugador se guarda `puntos_finales` y se pasa a `DERROTA`; `ejecutando` ya solo significa «salir del programa».

### 9.3 Menú, derrota y reinicio (`sistema/juego.py:169-269`)

`dibujar_menu()` muestra «SPACE INVADERS / MENU PRINCIPAL» con dos opciones (`Iniciar partida`, `Salir`); la seleccionada se resalta con `COLOR_JUGADOR` y un prefijo `> `. `procesar_menu()` usa `ARRIBA` (W o ↑) para seleccionar «Iniciar partida» y `ABAJO` (S o ↓) para «Salir», `CONFIRMAR` (Enter) o `DISPARAR` (Espacio) para elegir y `SALIR` (Q) para terminar. A/D y las flechas izquierda/derecha **ya no navegan el menú**: siguen moviendo al jugador durante la partida. Al elegir «Iniciar partida» se llama a `reiniciar_partida()` y se vacían las teclas pendientes antes de pasar a `JUGANDO`.

`dibujar_derrota()` muestra «DERROTA», `PUNTAJE TOTAL: {puntos_finales:06d}` y la instrucción de volver al menú. `procesar_derrota()` usa `leer_tecla_cruda()`: **cualquier tecla** (`!= -1`) reinicia `opcion_menu` y vuelve a `MENU`.

### 9.4 `procesar_teclas()` (líneas 297-332)

- `IZQUIERDA` → `jugador.mover(-3, 0, ancho, alto)`.
- `DERECHA` → `jugador.mover(3, 0, ancho, alto)`.
- `DISPARAR` → si `time.monotonic() - tiempo_ultimo_misil >= 0.25`, añade `jugador.disparar()` y actualiza el temporizador.
- `BOMBA` → si quedan bombas y pasaron 3.0 s, añade `jugador.lanzar_bomba()` y descuenta una.
- `SALIR` → `ejecutando = False`.

### 9.5 `actualizar_proyectiles()` (líneas 334-355)

Mueve todos los misiles y todas las bombas, y filtra los que ya no están en pantalla con `esta_en_pantalla(self.alto)` y con `0 <= x < self.ancho` (así se descartan proyectiles que quedaron fuera al encoger la terminal).

### 9.6 `actualizar_enemigos()` (líneas 615-662)

Se ejecuta como muy pronto cada `intervalo_enemigos` segundos:

1. Si no ha pasado el intervalo, `return`.
2. Detecta si **algún** enemigo tocó un borde:
   - Si `direccion_enemigos > 0`: `enemigo.x + ancho_sprite >= ancho - 1`.
   - Si `< 0`: `enemigo.x <= 0`.
3. Si hay borde: invierte la dirección (`*= -1`) y mueve **todos** los enemigos `(0, 1)` (bajan una fila).
4. Si no: mueve todos `(direccion_enemigos, 0)`.

La formación se desplaza en bloque como en el Space Invaders clásico.

### 9.7 `disparar_enemigos()` (líneas 664-682)

Cada `intervalo_disparo_enemigo` segundos elige `random.choice(self.enemigos)` y añade `enemigo.disparar()` a `bombas_enemigas`.

### 9.8 `dibujar()` (líneas 357-426)

Orden de render (de fondo a primer plano):

1. `pantalla.limpiar()`.
2. Marco con puntos/nivel/vidas.
3. Enemigos, eligiendo color por `isinstance`: `EnemigoBajo` → cian, `EnemigoMedio` → amarillo, cualquier otro → rojo (el jefe).
4. Escudos no destruidos, en verde.
5. Jugador, en verde.
6. Misiles, en blanco.
7. Bombas, en magenta.
8. `pantalla.actualizar()` (`refresh`).

---

## 10. Sistema de colisiones detallado

La detección se hace comparando **la celda exacta del sprite**, no rectángulos envolventes. Esto permite que los huecos del sprite (por ejemplo, `"  ████  "` del escudo o los espacios entre las "patas" del enemigo bajo) dejen pasar los proyectiles.

Ejemplo para un misil en `(x=12, y=5)` contra un enemigo en `(x=10, y=4)` con sprite `["\_/", "/_\"]`:

- Fila 0 del sprite → `enemigo.y + 0 = 4` ≠ `5` → se descarta.
- Fila 1 → `enemigo.y + 1 = 5` == `misil.y` → se comprueba `10 <= 12 < 13` → true → se mira `linea[12-10] = linea[2]`.
- Si ese carácter no es espacio, el enemigo recibe daño y el misil desaparece.

**Limitaciones derivadas del diseño:**

- Cada proyectil avanza 1 celda por frame; con velocidades mayores podría "atravesar" un sprite sin detectarse (*tunneling*).
- Los escudos se degradan con impactos tanto de misiles como de bombas.
- Los proyectiles se comprueban primero contra escudos en el caso de las bombas, y primero contra enemigos en el caso de los misiles; un mismo proyectil no puede impactar dos objetivos en el mismo frame.

---

## 11. Niveles y dificultad progresiva

### Transición

- Al eliminar al último enemigo (`if not self.enemigos`), se llama a `iniciar_siguiente_nivel()`:
  - Guarda `nivel_completado = self.nivel` y llama a `self.puntuacion.sumar_oleada(nivel_completado)`; el bono devuelto se guarda en `ultimo_bono`.
  - `nivel += 1`.
  - `cambiando_nivel = True`, `tiempo_inicio_nivel = now`.
  - Recalcula intervalos:
    - `intervalo_enemigos = 1 / min(N_MAXIMO, N_INICIAL + (nivel - 1) * INCREMENTO_N)` (es decir, `1/12`, `1/13`, `1/14`, … hasta `1/30`).
    - `intervalo_disparo_enemigo = max(1.2, 3.0 - (nivel - 1) * 0.12)`. El disparo se espació respecto a la versión anterior (`1.5` s) para compensar que el zigzag pasó de 1.2 a 12 movimientos por segundo.
- Durante 2 segundos se llama a `dibujar_mensaje_nivel()`, que dibuja el marco, `¡NIVEL X!` centrado en el área de juego con el color del jugador y, dos filas más abajo, `BONO POR OLEADA: +N` en verde.
- Pasado ese tiempo, `preparar_nuevo_nivel()`:
  - Crea una nueva formación con `FabricaEnemigos.crear_formacion(ancho, nivel, alto)`.
  - `direccion_enemigos = 1`.
  - Limpia `misiles` y `bombas_enemigas`.
  - Reinicia `tiempo_movimiento_enemigos` y `tiempo_disparo_enemigo` a `now`.

### Progresión

| Nivel | Intervalo movimiento | Intervalo disparo | Jefe |
|---:|---:|---:|---|
| 1 | 0.083 s (1/12) | 3.00 s | No |
| 2 | 0.077 s (1/13) | 2.88 s | Sí |
| 3 | 0.071 s (1/14) | 2.76 s | Sí |
| 4 | 0.067 s (1/15) | 2.64 s | Sí |
| 5 | 0.063 s (1/16) | 2.52 s | Sí |
| … | … | … | Sí |
| ≥ 19 | 0.033 s (1/30, mínimo) | 1.20 s (mínimo desde nivel 16) | Sí |

El *cooldown* del jugador (`0.25 s`) y la velocidad de los proyectiles (1 celda/frame) son constantes. El paso lateral es de 3 columnas por tecla, para que el jugador pueda seguir el zigzag de 12-30 columnas/s sin depender solo de la repetición del teclado.

La bonificación por oleada completada sigue `BONO_OLEADA * nivel_completado` (`100 × nivel`): al limpiar el nivel 1 se suman `+100`, al limpiar el 2 se suman `+200`, y así sucesivamente. Se calcula con el nivel **completado**, antes de incrementar `self.nivel`.

**Detalle:** los escudos **no se reconstruyen** al cambiar de nivel; solo se reposicionan. Si quedaron muy erosionados, siguen así en la siguiente oleada.

---

## 12. Coordenadas y render

- El sistema usa dos espacios de coordenadas:
  - **Coordenadas de entidad** `(x, y)`: relativas al área de juego (0,0 = esquina superior izquierda del área).
  - **Coordenadas de pantalla**: `x_pantalla = area_x + x = 2 + x`, `y_pantalla = area_y + y + fila = 4 + y + fila`.
- `dibujar_sprite()` aplica esa transformación, comprueba `0 <= posicion_y < alto - 3` y recorta cada línea con `linea[:disponible]`, donde `disponible = area_x + area_ancho - posicion_x`.
- `dibujar_texto()` hace lo propio con `0 <= y < alto`, `0 <= x < ancho` y `texto[:ancho - x - 1]`.

### Adaptación al redimensionado

Antes del bucle y en cada frame, después de `pantalla.actualizar_dimensiones()`:

```python
while not self.pantalla.pantalla_valida():
    self.pantalla.actualizar_dimensiones()
    self._procesar_tamano_invalido()
    if not self.ejecutando:
        return

while self.ejecutando:
    self.pantalla.actualizar_dimensiones()
    if not self.pantalla.pantalla_valida():
        self._procesar_tamano_invalido()
        continue

    ancho_anterior = self.ancho
    alto_anterior = self.alto
    self.ancho = self.pantalla.area_ancho
    self.alto = self.pantalla.area_alto

    if self.estado == JUGANDO and (
        self.ancho != ancho_anterior
        or self.alto != alto_anterior
    ):
        self.adaptar_redimension(ancho_anterior)
```

- `_procesar_tamano_invalido()` reutiliza `_mostrar_mensaje_tamano()` y consulta `leer_tecla_cruda()` una vez: `Q` sale del programa. Al arrancar se espera en bucle hasta que la terminal se redimensione o se pulse `Q` (antes se usaba un `getch()` no bloqueante que cerraba al instante).
- Si la terminal baja de 70×25 **en cualquier estado**, el juego pausa con el aviso: no actualiza entidades ni dibuja menú/derrota/marco. Al volver a un tamaño válido se reanuda automáticamente.
- `adaptar_redimension()` solo se llama en `JUGANDO` y **cuando las dimensiones cambian de verdad**:
  - Recentra la formación con `enemigo.mover((ancho_nuevo - ancho_anterior) // 2, 0, ancho, alto)`. El `dy = 0` conserva la fila de cada enemigo (no cambia la dificultad); `mover()` clampea `x` e `y` al área nueva, incluido el jefe.
  - `_reposicionar_escudos()` calcula el ancho real desde `escudo.estructura` (8 columnas), coloca los tres escudos con `separacion = ancho // 4` y clampea `x` e `y`. Se usa en `reiniciar_partida()`; en un resize **no regenera el daño** acumulado.
  - `_reanclar_jugador()` lo devuelve a `alto - 4` con clamp.
  - `actualizar_proyectiles()` descarta además los proyectiles cuyo `x` quedó fuera del área (§9.5).
- `Pantalla.actualizar_dimensiones()` acota `area_ancho`/`area_alto` con `max(0, ...)`; `dibujar_marco()` sale temprano si la terminal no es válida, como red defensiva frente a `curses.error`.

**Efecto colateral:** el `dy` de `Jugador.mover()` no se usa en la partida: el reanclaje lo sobrescribe, así que el jugador solo se mueve horizontalmente en la práctica. En la pausa por tamaño inválido el temporizador de transición de nivel sigue corriendo, porque la simulación está detenida pero `tiempo_inicio_nivel` no se ajusta.

---

## 13. POO y patrones de diseño

### Herencia

- `Nave` → `Jugador`, `Enemigo` → (`EnemigoBajo`, `EnemigoMedio`, `EnemigoJefe`).
- `Proyectil` → `Misil`, `Bomba`.

### Clases abstractas

- `Nave(ABC)`: `mover()` y `dibujar()` abstractos.
- `Enemigo(Nave)`: reimplementa `mover()` pero deja `dibujar()` abstracto → las subclases concretas solo definen sprite/vidas/puntos.
- `Proyectil(ABC)`: `mover()` y `dibujar()` abstractos.

### Encapsulación

- `Nave` usa **name mangling** (`__x`, `__y`, `__vidas`) con `@property` de solo lectura y un método protegido `_establecer_posicion()` para mutar desde las hijas.
- `Enemigo.__puntos` y `Jugador.__tiempo_*` también privados.
- `Proyectil` usa convención protegida (`_x`, `_y`, `_velocidad`).

### Polimorfismo

- `prueba_entidades.py` tiene una sección explícita titulada `"PRUEBA DE POLIMORFISMO"` que itera una listaheterogénea de enemigos y llama `mover()` y `dibujar()` sin conocer el tipo concreto.
- `Juego.dibujar()` usa `isinstance()` para elegir el color según el subtipo.

### Funciones lambda

- `Juego.procesar_teclas()` (`sistema/juego.py:321-332`) define un diccionario `movimientos` con dos `lambda`: una para `"IZQUIERDA"` y otra para `"DERECHA"`. Se crean y ejecutan dentro del bucle del juego, capturan `self.ancho`/`self.alto` en el instante de la pulsación (resisten el redimensionado) y sustituyen la cadena `if/elif` para esas dos teclas.
- `DISPARAR`, `BOMBA` y `SALIR` permanecen como ramas normales: `DISPARAR` aplica un *cooldown* de `0.25` s (5 frames de `0.05` s) y `BOMBA` gestiona el líquido de 2 bombas por nivel; no conviene comprimirlos en una lambda.

### Patrones

- **Factory Method / Static Factory**: `FabricaEnemigos.crear_formacion(ancho, nivel, alto)` centraliza la creación de la formación y decide cuándo incluir al jefe.
- **Métodos estáticos de servicio**: `Colisiones.detectar_misiles()`, `detectar_bombas()` y `detectar_bombas_jugador()` agrupan lógica sin estado.
- **Separación de responsabilidades**: `Juego` (reglas), `Pantalla` (render), `Controlador` (input), `Colisiones` (física), `Entidades` (modelo).

### Estilo

- Llamadas con **un argumento por línea**, con sangrías amplias.
- Comentarios en español, frecuentemente **sin tildes** (`Metodo abstracto`, `posicion`, `pequena`) — probablemente para evitar problemas de codificación en la consola de Windows.
- Nombres en español (`Juego`, `Pantalla`, `EnemigoBajo`, `recibir_danio`, `esta_viva`).

---

## 14. Scripts de prueba

### `prueba_entidades.py` (682 líneas)

Script lineal sin `curses` que imprime por consola y usa `assert` para fallar si una comprobación no se cumple. Un helper `imprimir_sprite()` sustituye `█` por `#` para evitar el `UnicodeEncodeError` que provocaban los bloques del escudo en consolas Windows con codificación `cp1252`:

1. Crea un `Jugador(20, 25)`: posición, vidas y sprite.
2. Crea un `EnemigoBajo`, un `EnemigoMedio` y un `EnemigoJefe`; imprime `type(enemigo).__name__`, vidas, puntos y sprite.
3. **Prueba de polimorfismo**: mueve los tres con `enemigo.mover(2, 1, 80, 30)` e imprime la nueva posición.
4. Prueba `Misil` y `Bomba` (mueve e imprime `dibujar()` e `y`).
5. Aplica `recibir_danio()` a un enemigo y comprueba `vidas` / `esta_viva()`.
6. Crea un `Escudo(10, 10)`, simula `recibir_danio(11, 12)`, comprueba la celda eliminada, que sigue existiendo y que se destruye al eliminar todas sus celdas.
7. Crea una `Puntuacion`, comprueba el valor inicial, la suma acumulada, `reiniciar()` y el bono de `sumar_oleada()` para los niveles 1 y 2.
8. **Geometría y alcance**: crea una formación de nivel 2 en 66×18, comprueba 19 enemigos, jefe en `y=12`, sprite dentro del área y que 30 descensos no dejen ningún enemigo por encima del tope impactable (`alto - MARGEN_DESCENSO_ENEMIGOS`).
9. **Colisiones del jefe**: tres misiles desde `alto - 4` eliminan al jefe y suman 50 puntos; un jefe en `fila_impacto + 1` permanece intacto.
10. **Reinicio y resize sin curses**: sustituye `Pantalla`/`Controlador` por stubs, verifica `MENU`, temporizadores `> 0`, nivel/puntos/vidas iniciales, restaura el estado tras ensuciarlo y comprueba que `adaptar_redimension()` conserva las filas de los enemigos y reancla al jugador.
11. **Velocidad `1 seg/N`**: comprueba los intervalos `1/12`, `1/13` y `1/30`; con un `RelojFalso` verifica 12 movimientos en 1 segundo y la acumulación del disparo enemigo.
12. **Control del jugador**: con otro reloj falso comprueba el paso de 3 columnas por tecla y 4 disparos/s (`INTERVALO_MISIL_JUGADOR = 0.25`).
13. **Colas de teclas**: usa un `Controlador` real con una ventana falsa para verificar que `leer_tecla()` drena todas las pulsaciones pendientes y devuelve la última acción reconocible.
14. **Ritmo con `1 seg/N`**: un autoplayer determinista limpia la oleada 1 (`1/12` s) en unos 7.7 s y la 2 (`1/13` s) en unos 13.1 s.
15. Termina con `"TODAS LAS PRUEBAS FINALIZARON."` solo si todas las aserciones pasaron.

Ejecución: `.venv\Scripts\python -B prueba_entidades.py`.

### `prueba_pantalla.py` (175 líneas)

Usa `curses.wrapper(ejecutar)`:

- Valida el tamaño de terminal con el mismo mensaje que el juego.
- Crea un jugador, una formación estática de prueba (4 enemigos bajos, 3 medios y 1 jefe), un misil y una bomba.
- Dibuja en bucle el marco con datos **falsos** (`puntos=1250`, `nivel=2`) y todos los sprites, incluidos dos escudos de prueba dibujados directamente con `["██████", "██████"]`.
- Espera una tecla en cada iteración; `Q`/`q` rompe el bucle.
- Conserva un bloque de enemigos comentado (líneas 61-70) como versión alternativa de la formación.

Ejecución: `.venv\Scripts\python prueba_pantalla.py`.

---

## 15. Estado actual, pendientes y detalles curiosos

### Funcionalidad inconclusa

1. **Tecla `Q` no documentada en el marco**: funciona en menú, partida y aviso de tamaño, pero la línea de controles del marco no la muestra (el menú sí la indica).
2. **Vida extra por nivel**: el enunciado la pide cada cierto número de niveles; no hay implementación.
3. **Diagrama JPG y ZIP de entrega**: la fuente PlantUML está actualizada en `diagrama.puml` (§17), pero faltan el JPG exportado y el `equipoN.zip`.

### Constantes y hardcodeo (resuelto)

- Ya se usan `VIDAS_INICIALES`, `PUNTOS_ENEMIGO_*`, `N_INICIAL`/`INCREMENTO_N`/`N_MAXIMO`, `COLUMNAS_ENEMIGOS` y las nuevas constantes de intervalos/separaciones de `configuracion.py`.
- Se eliminaron `VELOCIDAD_PROYECTILES` y `FILAS_ENEMIGOS` por no representar valores reales, junto con el código muerto `Jugador.__tiempo_disparo`, `Jugador.__tiempo_bomba` y `Pantalla.limpiar_area()`.
- `Juego.tiempo_ultima_bomba`/`intervalo_bomba` gestionan ya la bomba del jugador: 2 por nivel, con `Jugador.lanzar_bomba()` (`sistema/juego.py:350-361`).
- Sigue hardcodeada la velocidad `1` celda/frame de `Misil` y `Bomba`: es la única forma coherente con sus coordenadas enteras (ver §6).

### Otros detalles

- El movimiento vertical del jugador es técnicamente posible en `Jugador.mover()`, pero `_reanclar_jugador()` lo anula.
- Los escudos no se regeneran al subir de nivel ni al redimensionar.
- Enemigos, escudos y jugador sí se adaptan al redimensionado (ver §12); en menú y derrota no se mueve ninguna entidad.
- `Pantalla.dibujar_marco()` dibuja el borde final como `"+" + "-" * (ancho - 2)` (`sistema/pantalla.py:225-229`): longitud total `ancho - 1` y sin el `+` de cierre. Es un detalle estético y, además, escribir `ancho - 1` guiones provocaría un `curses.error` en la última columna.
- El juego **no tiene sonido**, aunque la tecla `B` sugiere una "bomba" que podría haber tenido efecto especial.
- `__init__.py` de `entidades/` y `sistema/` permiten importar los paquetes; están vacíos.
- No hay gestión de persistencia (puntuación máxima, guardado de partida).

### Contraste con `ProgII_ProyectoFinal.pdf`

El menú principal (*Iniciar partida / Salir*), el mensaje de derrota con el puntaje total y el retorno al menú con cualquier tecla **ya están implementados** (§9.3), igual que los dos `lambda` (§13), los puntos extra por limpiar una oleada (§11) y la velocidad de las oleadas: `Juego._calcular_intervalo_enemigos()` aplica `1 seg/N` con `N = 12` en el primer nivel (§11), y la bomba del jugador (§8.3, §9.3). Siguen pendientes la vida extra por nivel, el diagrama UML en JPG y el ZIP de entrega (la fuente PlantUML sí está en `diagrama.puml`, ver §17).

### Incidencias detectadas en la revisión

Resueltas:

- **Bomba del jugador**: `Juego.procesar_teclas()` (`sistema/juego.py:350-361`) lanza `Jugador.lanzar_bomba()` si quedan bombas y pasaron 3.0 s; `bombas_disponibles = 2` se restaura en cada nivel. `Colisiones.detectar_bombas_jugador()` (`sistema/colisiones.py:99-193`) aplica una explosión de radio 5 y 2 puntos de daño a los enemigos cercanos.
- **Velocidad `1 seg/N`**: `Juego._calcular_intervalo_enemigos()` deriva el intervalo de `N_INICIAL`, `INCREMENTO_N` y `N_MAXIMO` (`1/12`, `1/13`, … hasta `1/30`). `actualizar_enemigos()` acumula el tiempo con `tiempo += intervalo`, de modo que un segundo de juego produce exactamente `N` movimientos aunque `INTERVALO_FRAMES` sea `0.05` s; con el esquema anterior los niveles 1 a 19 iban todos a 10 movimientos/s. El disparo enemigo pasó de `1.5` a `3.0` s de base para mantener un ritmo jugable. Después se ajustó el control del jugador a 3 columnas por tecla y *cooldown* de `0.25` s (4 disparos/s reales): la simulación con semillas fijas limpia la oleada 1 en unos 7.7 s y la 2 en unos 13.1 s, con 0-1 vidas perdidas. Se descartó subir el misil a 2 celdas/frame porque, con la colisión por igualdad exacta de fila, la horda en `y=12` y el jefe quedaban inalcanzables. La comprobación en consola real (`WriteConsoleInputW`) detectó que la cola de repeticiones movía 12 columnas después de soltar `D`; `Controlador.leer_tecla()` ahora drena el frame completo y el sobrepaso quedó en 3 columnas (un paso), con 4 disparos/s confirmados en TTY.
- **Softlock por descenso**: `Enemigo.mover()` limita Y a `alto - MARGEN_DESCENSO_ENEMIGOS` (`entidades/enemigo.py:31-36`). En 70×25 el tope es `18 - 6 = 12`, la fila más baja que alcanza un misil lanzado desde `alto - 4`. La horda sigue zigzagueando pero siempre conserva una celda impactable; las bombas enemigas vuelven a nacer dentro del área.
- **Jefe inalcanzable**: `FabricaEnemigos.crear_formacion(ancho, nivel, alto)` calcula `y_jefe = min(17, alto - MARGEN_DESCENSO_ENEMIGOS)` (`entidades/fabrica_enemigos.py:64-77`), por lo que en 70×25 nace en `y = 12`, con sus 4 filas visibles (`sistema/pantalla.py:244-245`) y 3 impactos en la misma columna lo eliminan.
- **Temporizadores a 0**: `reiniciar_partida()` usa una sola marca `time.monotonic()` para los cuatro temporizadores (`sistema/juego.py:64-119`), así que la primera partida no se mueve/dispara en el primer frame y la segunda hereda el mismo estado limpio.

Pendiente:

- Si la terminal se encoge por debajo de 70×25 durante una transición de nivel, `tiempo_inicio_nivel` sigue avanzando mientras el juego está pausado; al volver a un tamaño válido puede prepararse el nivel directamente sin mostrar el mensaje completo.

### Posibles mejoras sugeridas

| Prioridad | Mejora |
|---|---|
| Alta | Implementar la bomba del jugador (usar `lanzar_bomba()` y `intervalo_bomba`, con su propia colisión). |
| Media | Persistir un récord en archivo (opcional; el enunciado no lo pide). |
| Media | Reconstruir escudos al cambiar de nivel. |
| Baja | Mostrar `Q: SALIR` en los controles del marco. |
| Baja | Evitar el reposicionamiento vertical forzado del jugador o hacerlo condicional para permitir movimiento vertical real. |
| Baja | Prevenir *tunneling* de proyectiles si se aumenta su velocidad (interpolación de pasos). |

---

## 16. Referencia rápida de archivos

| Archivo | Líneas | Qué contiene |
|---|---:|---|
| `invasores.py` | 60 | Maximizar terminal, configuración inicial de `curses`, `wrapper`. |
| `recursos/configuracion.py` | 44 | Constantes globales: vidas, puntos, colores, intervalos, formación y margen de descenso. |
| `entidades/nave.py` | 47 | `Nave(ABC)`, atributos privados y `recibir_danio()`. |
| `entidades/jugador.py` | 63 | `Jugador` con `VIDAS_INICIALES`, sprites, `disparar()` y `lanzar_bomba()`. |
| `entidades/enemigo.py` | 53 | `Enemigo(Nave)`, puntos, movimiento con tope de descenso y `disparar()`. |
| `entidades/enemigo_bajo.py` | 16 | 1 vida / `PUNTOS_ENEMIGO_BAJO` (10). |
| `entidades/enemigo_medio.py` | 17 | 2 vidas / `PUNTOS_ENEMIGO_MEDIO` (20). |
| `entidades/enemigo_jefe.py` | 18 | 3 vidas / `PUNTOS_ENEMIGO_JEFE` (50). |
| `entidades/proyectil.py` | 29 | `Proyectil(ABC)` y `esta_en_pantalla()`. |
| `entidades/misil.py` | 14 | Sube, carácter `\|`. |
| `entidades/bomba.py` | 14 | Baja, carácter `*`. |
| `entidades/escudo.py` | 51 | Matriz destructible celda a celda. |
| `entidades/fabrica_enemigos.py` | 79 | Formación de 18/19 enemigos con constantes de columnas/separación y jefe clampado al tope alcanzable. |
| `sistema/controlador.py` | 53 | Mapa de teclas → acciones (incluye ARRIBA/ABAJO), lectura cruda y vaciado de teclas. |
| `sistema/pantalla.py` | 268 | Colores, marco, texto centrado, `dibujar_sprite()` y guardas de tamaño. |
| `sistema/colisiones.py` | 96 | Impactos por carácter y filtrado de listas. |
| `sistema/puntuacion.py` | 29 | `Puntuacion`: marcador privado, `sumar()`, `sumar_oleada()` y `reiniciar()`. |
| `sistema/juego.py` | 705 | Estados (menú/partida/derrota), bucle, reglas, niveles, temporizadores reanclados y resize. |
| `prueba_entidades.py` | 304 | Prueba de POO, entidades, puntuación, alcance del jefe y reinicio/resize sin curses, con `assert`. |
| `prueba_pantalla.py` | 175 | Prueba visual de render con `curses`. |
| `requirements.txt` | 1 | `windows-curses`. |
| `modulos.txt` | 15 | Dependencia externa y módulos de la biblioteca estándar. |

---

## 17. Diagrama de clases

El diagrama se generó a partir del **código ejecutable**, no de esta documentación, y se mantiene como fuente PlantUML en **`diagrama.puml`** (raíz del repositorio). Incluye las **16 clases de producción**; `prueba_pantalla.py` no define clases y `prueba_entidades.py` solo define las clases de apoyo `PantallaFalsa`, `ControladorFalso`, `RelojFalso`, `ControladorMovimiento` y `VentanaTeclas` para probar `Juego` sin curses (no se incluyen en el diagrama). Los tipos que aparecen son inferidos: el proyecto no usa anotaciones de tipo.

```plantuml
@startuml
' ============================================================
' Space Invaders — diagrama de clases (estado actual del código)
' Fuente de verdad: los archivos .py
' Ver también: SpaceInvaders_Explicacion.md, sección 17
' ============================================================
skinparam classAttributeIconSize 0
hide circle
title Diagrama de clases — Space Invaders (estado actual)

abstract class Nave {
  -int __x
  -int __y
  -int __vidas
  +int x
  +int y
  +int vidas
  +void _establecer_posicion(int x, int y)
  +void recibir_danio(int cantidad = 1)
  +bool esta_viva()
  +{abstract} void mover(int dx, int dy, int ancho, int alto)
  +{abstract} List~str~ dibujar()
}

class Jugador {
  +{static} int ANCHO = 5
  +void mover(int dx, int dy, int ancho, int alto)
  +Misil disparar()
  +Bomba lanzar_bomba()
  +List~str~ dibujar()
}

abstract class Enemigo {
  -int __puntos
  +int puntos
  +void mover(int dx, int dy, int ancho, int alto)
  +Bomba disparar()
  +{abstract} List~str~ dibujar()
}

class EnemigoBajo {
  ' super().__init__(x, y, 1, 10)
  +List~str~ dibujar()
}

class EnemigoMedio {
  ' super().__init__(x, y, 2, 20)
  +List~str~ dibujar()
}

class EnemigoJefe {
  ' super().__init__(x, y, 3, 50)
  +List~str~ dibujar()
}

abstract class Proyectil {
  -int _x
  -int _y
  -int _velocidad
  +int x
  +int y
  +bool esta_en_pantalla(int alto)
  +{abstract} void mover()
  +{abstract} str dibujar()
}

class Misil {
  ' super().__init__(x, y, 1) — sube, dibuja "|"
  +void mover()
  +str dibujar()
}

class Bomba {
  ' super().__init__(x, y, 1) — baja, dibuja "*"
  +{static} int RADIO_EXPLOSION = 5
  +{static} int DANIO_EXPLOSION = 2
  +void mover()
  +str dibujar()
}

class Escudo {
  +int x
  +int y
  +List~str~ estructura
  +bool recibir_danio(int x, int y)
  +List~str~ dibujar()
  +bool esta_destruido()
}

class FabricaEnemigos {
  +{static} List~Enemigo~ crear_formacion(int ancho, int nivel, int alto)
}

class Colisiones {
  +{static} tuple detectar_misiles(List~Misil~ misiles, List~Enemigo~ enemigos, List~Escudo~ escudos)
  +{static} List~Bomba~ detectar_bombas(List~Bomba~ bombas, Jugador jugador, List~Escudo~ escudos)
  +{static} tuple detectar_bombas_jugador(List~Bomba~ bombas, List~Enemigo~ enemigos, List~Escudo~ escudos)
}

class Puntuacion {
  -int __puntos
  +int puntos
  +void sumar(int cantidad)
  +int sumar_oleada(int nivel)
  +void reiniciar()
}

class Controlador {
  -ventana ventana
  +int leer_tecla_cruda()
  +void vaciar_teclas()
  +str leer_tecla()
}

class Pantalla {
  -ventana ventana
  -int alto
  -int ancho
  -int area_x = 2
  -int area_y = 4
  -int area_ancho
  -int area_alto
  +void actualizar_dimensiones()
  +void configurar_colores()
  +bool pantalla_valida()
  +void limpiar()
  +void dibujar_texto(int y, int x, str texto, int color = 7)
  +void dibujar_texto_centrado(int fila, str texto, int color = 7)
  +void dibujar_marco(int puntos, int nivel, int vidas)
  +void dibujar_sprite(int x, int y, List~str~ sprite, int color = 7)
  +void actualizar()
}

class Juego {
  -ventana ventana
  -Pantalla pantalla
  -Controlador controlador
  -int ancho
  -int alto
  -Jugador jugador
  -Puntuacion puntuacion
  -int nivel
  -int ultimo_bono
  -bool cambiando_nivel
  ' --- Temporizadores ---
  -float tiempo_inicio_nivel
  -float duracion_mensaje_nivel
  -float tiempo_movimiento_enemigos
  -float intervalo_enemigos
  -float tiempo_disparo_enemigo
  -float intervalo_disparo_enemigo
  -float tiempo_ultimo_misil
  -float intervalo_misil
  -float tiempo_ultima_bomba
  -float intervalo_bomba
  ' --- Estado del juego ---
  -List~Enemigo~ enemigos
  -List~Escudo~ escudos
  -int direccion_enemigos
  -List~Misil~ misiles
  -List~Bomba~ bombas_enemigas
  -List~Bomba~ bombas_jugador
  -int bombas_disponibles
  -bool ejecutando
  -str estado
  -int opcion_menu
  -int puntos_finales
  +void reiniciar_partida()
  +float _calcular_intervalo_enemigos(int nivel)
  +void _reanclar_tiempos()
  +void _mostrar_mensaje_tamano()
  +void _procesar_tamano_invalido()
  +void _dibujar_opcion(int fila, str texto, bool seleccionada)
  +void dibujar_menu()
  +void procesar_menu()
  +void dibujar_derrota()
  +void procesar_derrota()
  +void adaptar_redimension(int ancho_anterior)
  +void _reposicionar_escudos()
  +void _reanclar_jugador()
  +void procesar_teclas()
  +void actualizar_proyectiles()
  +void dibujar()
  +void ejecutar()
  +void iniciar_siguiente_nivel()
  +void preparar_nuevo_nivel()
  +void dibujar_mensaje_nivel()
  +void actualizar_enemigos()
  +void disparar_enemigos()
  +void detectar_colisiones()
}

' ---------- Herencia ----------
Nave <|-- Jugador
Nave <|-- Enemigo
Enemigo <|-- EnemigoBajo
Enemigo <|-- EnemigoMedio
Enemigo <|-- EnemigoJefe
Proyectil <|-- Misil
Proyectil <|-- Bomba

' ---------- Composición / agregación ----------
Juego "1" *-- "1" Pantalla
Juego "1" *-- "1" Controlador
Juego "1" *-- "1" Jugador
Juego "1" *-- "1" Puntuacion
Juego "1" o-- "0..*" Enemigo
Juego "1" o-- "3" Escudo
Juego "1" o-- "0..*" Misil
Juego "1" o-- "0..*" Bomba

' ---------- Creación y dependencias de uso ----------
Jugador ..> Misil : disparar()
Jugador ..> Bomba : lanzar_bomba()
Enemigo ..> Bomba : disparar()
FabricaEnemigos ..> EnemigoBajo : crear_formacion()
FabricaEnemigos ..> EnemigoMedio : crear_formacion()
FabricaEnemigos ..> EnemigoJefe : crear_formacion()
Juego ..> FabricaEnemigos : crear_formacion()
Juego ..> Colisiones : detectar_misiles() / detectar_bombas() / detectar_bombas_jugador()
Colisiones ..> Escudo : recibir_danio()
Colisiones ..> Jugador : recibir_danio()
Colisiones ..> Misil : x, y
Colisiones ..> Bomba : x, y, RADIO_EXPLOSION, DANIO_EXPLOSION

' ---------- Notas ----------
note right of Nave
  __x, __y y __vidas usan name mangling.
  Solo se mutan mediante _establecer_posicion().
end note

note right of Enemigo
  Sigue siendo abstracta: redeclara dibujar()
  como @abstractmethod.
end note

note right of Bomba
  La bomba del jugador explosiona:
  radio 5 y 2 puntos de daño.
end note

note right of Escudo
  x, y y estructura son públicos:
  Juego reasigna x/y en cada frame.
end note

note right of FabricaEnemigos
  6 Bajo + 12 Medio = 18 enemigos;
  se añade 1 Jefe desde el nivel 2.
end note

note right of Colisiones
  No importa las clases: usa duck typing
  sobre entidades, jugador, escudos y proyectiles.
end note

note right of Juego
  Orquesta estado, input, temporizadores,
  colisiones, niveles y render.
  2 bombas de jugador por nivel.
end note

legend right
  |= Símbolo |= Significado |
  | <\|-- | Herencia |
  | *-- | Composición (Juego crea y posee) |
  | o-- | Agregación (listas reemplazables) |
  | ..> | Dependencia / creación / uso |
  | {abstract} | Miembro abstracto |
  | {static} | Miembro estático |
end legend

@enduml
```

### Cómo leerlo

| Elemento | Significado en este proyecto |
|---|---|
| `Nave <|-- Jugador / Enemigo` | Base abstracta con posición, vidas y movimiento. `Enemigo` añade `puntos` y sigue siendo abstracta. |
| `Proyectil <|-- Misil / Bomba` | Misil sube (`-y`); bomba baja (`+y`). |
| `Juego *-- Pantalla / Controlador / Jugador / Puntuacion` | `Juego` los crea en `__init__`; comparte la ventana `curses` con los dos primeros y delega el marcador en `Puntuacion`. |
| `Juego o-- Enemigo / Escudo / Misil / Bomba` | Listas: los enemigos se reconstruyen por nivel, los escudos persisten y los proyectiles se filtran cada frame. |
| `FabricaEnemigos ..> Enemigo*` | Factory estático: 18 enemigos y, desde el nivel 2, un jefe. |
| `Colisiones ..> ...` | Servicio estático sin imports: accede a `x`/`y`, `dibujar()`, `recibir_danio()` por duck typing. |

Dos detalles del estado actual quedan reflejados explícitamente: `Jugador.lanzar_bomba()` se usa desde `Juego.procesar_teclas()` cuando se pulsa `B`, y `sistema/puntuacion.py` define `Puntuacion`, que encapsula el marcador que antes vivía en `Juego.puntos` y aplica el bono por oleada con `sumar_oleada()`.
