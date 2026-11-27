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
    ├── juego.py                  # Juego: bucle principal y reglas (526 líneas)
    ├── pantalla.py               # Pantalla: marco, colores y sprites en curses
    ├── controlador.py            # Controlador: traducción de teclas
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

`modulos.txt` declara los módulos utilizados: `abc`, `curses`, `time`, `random`, `os`, `ctypes` (este último usado en `invasores.py`, aunque no aparece en la lista). Insiste en que **no se usan librerías especializadas en videojuegos** (nada de pygame/SDL/raylib).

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

Si la terminal es más pequeña de 70×25, el juego muestra *"Terminal demasiado pequena. Se necesitan al menos 70x25."*, espera una tecla y termina (`sistema/juego.py:234-253`).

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

31 líneas con todas las constantes globales:

| Constante | Valor | Uso real |
|---|---|---|
| `ANCHO_MINIMO`, `ALTO_MINIMO` | `70`, `25` | Validación en `Pantalla.pantalla_valida()` |
| `COLOR_JUGADOR` … `COLOR_ESCUDO` | `1` … `8` | IDs de los pares de colores de `curses` |
| `VIDAS_INICIALES` | `3` | **No se usa**: `Jugador.__init__` pone `3` directamente |
| `PUNTOS_ENEMIGO_BAJO/MEDIO/JEFE` | `10/20/50` | **No se usan**: cada enemigo lleva sus puntos en `self.__puntos` |
| `BONO_OLEADA` | `100` | `Puntuacion.sumar_oleada()`: bono por oleada completada |
| `VELOCIDAD_ENEMIGOS` | `0.8` | **No se usa** directamente (la velocidad real es `intervalo_enemigos` en `Juego`) |
| `VELOCIDAD_PROYECTILES` | `0.08` | **No se usa**: `Misil` y `Bomba` usan velocidad `1` fija |
| `FILAS_ENEMIGOS`, `COLUMNAS_ENEMIGOS` | `3`, `6` | **No se usan**: `FabricaEnemigos` los escribe a mano |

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

Clase base abstracta (47 líneas) que define el contrato común:

- **Atributos privados** con *name mangling*: `self.__x`, `self.__y`, `self.__vidas`.
- **Solo getters** públicos mediante `@property`: `x`, `y`, `vidas`. No hay setters públicos.
- `_establecer_posicion(x, y)` es un método **protegido** para que las subclases puedan mover la nave sin exponer los atributos.
- `recibir_danio(cantidad=1)` → `self.__vidas = max(0, self.__vidas - cantidad)` (nunca baja de 0).
- `esta_viva()` → `self.__vidas > 0`.
- Métodos abstractos: `mover(dx, dy, ancho, alto)` y `dibujar()`.

### 7.3 `Jugador` — `entidades/jugador.py`

- `ANCHO = 5` (usado para limitar el movimiento horizontal).
- `super().__init__(x, y, 3)` → **3 vidas**.
- Tiene `__tiempo_disparo` y `__tiempo_bomba` inicializados a 0 pero **nunca usados** (el *cooldown* real está en `Juego`).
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

Un único `@staticmethod crear_formacion(ancho, nivel)`:

- `columnas = 6`, `separacion_x = 9`.
- `inicio_x = max(1, (ancho - 6*9) // 2)` → formación centrada.
- `inicio_y = 2`.
- Fila 1: 6 × `EnemigoBajo` en `y=2`.
- Fila 2: 6 × `EnemigoMedio` en `y=7`.
- Fila 3: 6 × `EnemigoMedio` en `y=12`.
- Si `nivel >= 2`: añade un `EnemigoJefe` en `x = ancho//2 - 4`, `y = 17`.

Devuelve una lista de 18 enemigos (nivel 1) o 19 (nivel ≥ 2). Las constantes `FILAS_ENEMIGOS`/`COLUMNAS_ENEMIGOS` del módulo de configuración no se usan aquí.

---

## 8. Capa del sistema (`sistema/`)

### 8.1 `Controlador` — `sistema/controlador.py` (34 líneas)

```python
self.ventana.nodelay(True)    # getch() no bloquea
self.ventana.keypad(True)     # flechas como códigos KEY_LEFT/KEY_RIGHT
```

`leer_tecla()` devuelve **una** acción por llamada (una tecla por frame):

| Tecla | Acción devuelta |
|---|---|
| `a`, `A`, `curses.KEY_LEFT` | `"IZQUIERDA"` |
| `d`, `D`, `curses.KEY_RIGHT` | `"DERECHA"` |
| `Espacio` | `"DISPARAR"` |
| `b`, `B` | `"BOMBA"` |
| `q`, `Q` | `"SALIR"` |
| Cualquier otra / ninguna | `None` |

### 8.2 `Pantalla` — `sistema/pantalla.py` (259 líneas)

**Geometría** (`__init__`, líneas 20-31):

```python
self.alto, self.ancho = ventana.getmaxyx()
self.area_x = 2
self.area_y = 4
self.area_ancho = self.ancho - 4
self.area_alto  = self.alto - 7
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
| `dibujar_marco(puntos, nivel, vidas)` | Dibuja borde superior, título centrado `" SPACE INVADERS "`, estadísticas centradas, separadores, bordes laterales, línea de controles y borde final. |
| `limpiar_area()` | Borra solo el área de juego con espacios. **No se usa** en el juego. |
| `dibujar_sprite(x, y, sprite, color)` | Para cada fila: `posicion_y = area_y + y + fila`, `posicion_x = area_x + x`; descarta filas fuera de `0..alto-3` y recorta la línea al ancho disponible. |
| `actualizar()` | `ventana.refresh()`. |

**Estadísticas del marco** (líneas 150-173):

```python
estadisticas = (
    f"PUNTOS: {puntos:06d}     "
    f"NIVEL: {nivel:02d}     "
    f"VIDAS: {vidas}"
)
```

Hay una versión alternativa comentada (líneas 158-162) que las alineaba a la izquierda en `x=3`; la activa las centra.

**Controles mostrados** (líneas 194-203): `"A/D: MOVER   ESPACIO: DISPARAR   B: BOMBA"`. La tecla `Q` para salir **no se menciona** en pantalla, aunque el controlador la reconoce.

### 8.3 `Colisiones` — `sistema/colisiones.py` (96 líneas)

Dos `@staticmethod` sin estado. El principio clave: **colisión por carácter**, no por rectángulo. Se comprueba que el carácter del sprite en la posición del proyectil no sea un espacio.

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

Consecuencias de este orden:

- Los **escudos protegen tanto al jugador como a los enemigos**: misiles propios y bombas ajenas los erosionan.
- Las bombas **nunca** dañan a otros enemigos.
- Los misiles **nunca** dañan al jugador.
- Un solo impacto por proyectil por fotograma.

### 8.4 `sistema/puntuacion.py`

Define `Puntuacion`, que encapsula el marcador (`__puntos` privado con getter `puntos`, `sumar()`, `sumar_oleada()` y `reiniciar()`). `Juego` crea una instancia en `__init__`, le suma en `detectar_colisiones()` el valor devuelto por `Colisiones.detectar_misiles()` y lee `puntos` para dibujar el marco. `sumar_oleada(nivel)` calcula `BONO_OLEADA * nivel`, lo acumula con `sumar()` y devuelve el bono para mostrarlo. `Colisiones` sigue devolviendo un entero y no conoce la clase `Puntuacion`.

---

## 9. Bucle principal y ciclo de vida

### 9.1 Inicialización — `Juego.__init__()` (`sistema/juego.py:34-104`)

| Estado | Valor inicial |
|---|---|
| `pantalla`, `controlador` | Instancias creadas a partir de la ventana de `curses` |
| `ancho`, `alto` | `pantalla.area_ancho`, `pantalla.area_alto` |
| `jugador` | `Jugador(ancho // 2 - 2, alto - 4)` |
| `puntuacion`, `nivel` | `Puntuacion()` (marcador en 0), `1` |
| `ultimo_bono` | `0` (se actualiza al limpiar una oleada) |
| `cambiando_nivel`, `tiempo_inicio_nivel`, `duracion_mensaje_nivel` | `False`, `0`, `2.0` s |
| `enemigos` | `FabricaEnemigos.crear_formacion(ancho, 1)` |
| `escudos` | 3 escudos: `separacion = ancho // 4`, `y = alto - 12`, `x = separacion*(i+1) - 4` |
| `direccion_enemigos` | `1` (derecha) |
| `tiempo_movimiento_enemigos` / `intervalo_enemigos` | `0` / `0.8` s |
| `tiempo_disparo_enemigo` / `intervalo_disparo_enemigo` | `0` / `1.5` s |
| `tiempo_ultimo_misil` / `intervalo_misil` | `0` / `0.35` s (*cooldown* del jugador) |
| `tiempo_ultima_bomba` / `intervalo_bomba` | `0` / `3.0` s (**sin uso**) |
| `misiles`, `bombas_enemigas` | Listas vacías |
| `ejecutando` | `True` |

### 9.2 `ejecutar()` (`sistema/juego.py:234-342`)

```
validar terminal ──no──▶ mensaje de error + getch() + return
        │ sí
        ▼
┌────────────────────── while ejecutando ──────────────────────┐
│ inicio = time.monotonic()                                   │
│ pantalla.actualizar_dimensiones()                           │
│ ancho/alto = área actual                                    │
│ reposicionar jugador en (alto - 4) y los 3 escudos          │
│                                                             │
│ si cambiando_nivel:                                         │
│    ¿pasaron 2 s? ──sí──▶ preparar_nuevo_nivel(); flag=False │
│                  ──no──▶ dibujar_mensaje_nivel()            │
│ si no:                                                      │
│    procesar_teclas()                                        │
│    actualizar_enemigos()                                    │
│    disparar_enemigos()                                      │
│    actualizar_proyectiles()                                 │
│    detectar_colisiones()                                    │
│    si no quedan enemigos: iniciar_siguiente_nivel()         │
│                           dibujar_mensaje_nivel()           │
│    si no: dibujar()                                         │
│                                                             │
│ si jugador.vidas <= 0: ejecutando = False                   │
│ time.sleep(max(0, 0.05 - (monotonic() - inicio)))           │
└─────────────────────────────────────────────────────────────┘
```

Puntos clave:

- El bucle usa `time.monotonic()` para **calcular el tiempo transcurrido y dormir solo lo necesario**, manteniendo ~20 FPS incluso si el trabajo de la iteración tarda.
- Cada frame **reposiciona al jugador y a los escudos** según el tamaño actual del área de juego (ver §12).
- Cuando `cambiando_nivel` es `True`, se **congela la simulación**: no se leen teclas ni se mueven entidades; solo se muestra el mensaje.
- Al morir el jugador, el bucle termina **sin pantalla de "GAME OVER" ni menú de reinicio**.

### 9.3 `procesar_teclas()` (líneas 106-140)

- `IZQUIERDA` → `jugador.mover(-2, 0, ancho, alto)`.
- `DERECHA` → `jugador.mover(2, 0, ancho, alto)`.
- `DISPARAR` → si `time.monotonic() - tiempo_ultimo_misil >= 0.35`, añade `jugador.disparar()` y actualiza el temporizador.
- `BOMBA` → **`pass`** (pendiente).
- `SALIR` → `ejecutando = False`.

### 9.4 `actualizar_proyectiles()` (líneas 142-161)

Mueve todos los misiles y todas las bombas, y filtra los que ya no están en pantalla con `esta_en_pantalla(self.alto)`.

### 9.5 `actualizar_enemigos()` (líneas 436-483)

Se ejecuta como muy pronto cada `intervalo_enemigos` segundos:

1. Si no ha pasado el intervalo, `return`.
2. Detecta si **algún** enemigo tocó un borde:
   - Si `direccion_enemigos > 0`: `enemigo.x + ancho_sprite >= ancho - 1`.
   - Si `< 0`: `enemigo.x <= 0`.
3. Si hay borde: invierte la dirección (`*= -1`) y mueve **todos** los enemigos `(0, 1)` (bajan una fila).
4. Si no: mueve todos `(direccion_enemigos, 0)`.

La formación se desplaza en bloque como en el Space Invaders clásico.

### 9.6 `disparar_enemigos()` (líneas 485-502)

Cada `intervalo_disparo_enemigo` segundos elige `random.choice(self.enemigos)` y añade `enemigo.disparar()` a `bombas_enemigas`.

### 9.7 `dibujar()` (líneas 163-232)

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
    - `intervalo_enemigos = max(0.25, 0.8 - (nivel - 1) * 0.08)`.
    - `intervalo_disparo_enemigo = max(0.45, 1.5 - (nivel - 1) * 0.12)`.
- Durante 2 segundos se llama a `dibujar_mensaje_nivel()`, que dibuja el marco, `¡NIVEL X!` centrado en el área de juego con el color del jugador y, dos filas más abajo, `BONO POR OLEADA: +N` en verde.
- Pasado ese tiempo, `preparar_nuevo_nivel()`:
  - Crea una nueva formación con `FabricaEnemigos.crear_formacion(ancho, nivel)`.
  - `direccion_enemigos = 1`.
  - Limpia `misiles` y `bombas_enemigas`.
  - Reinicia `tiempo_movimiento_enemigos` y `tiempo_disparo_enemigo` a `now`.

### Progresión

| Nivel | Intervalo movimiento | Intervalo disparo | Jefe |
|---:|---:|---:|---|
| 1 | 0.80 s | 1.50 s | No |
| 2 | 0.72 s | 1.38 s | Sí |
| 3 | 0.64 s | 1.26 s | Sí |
| 4 | 0.56 s | 1.14 s | Sí |
| 5 | 0.48 s | 1.02 s | Sí |
| … | … | … | Sí |
| ≥ 8 | 0.25 s (mínimo) | 0.45 s (mínimo) | Sí |

El *cooldown* del jugador (`0.35 s`) y la velocidad de los proyectiles (1 celda/frame) son constantes.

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

Cada frame:

```python
self.pantalla.actualizar_dimensiones()
self.ancho = self.pantalla.area_ancho
self.alto = self.pantalla.area_alto

posicion_inferior = self.alto - 4
self.jugador.mover(0, posicion_inferior - self.jugador.y, self.ancho, self.alto)

separacion = self.ancho // 4
for i, escudo in enumerate(self.escudos):
    escudo.x = separacion * (i + 1) - 4
    escudo.y = self.alto - 12
```

Esto mantiene al jugador y a los escudos anclados al fondo aunque la ventana cambie de tamaño. **Efecto colateral:** el `dy` de `Jugador.mover()` nunca tiene efecto en la partida real, porque este reposicionamiento lo sobrescribe cada frame (el jugador Solo se mueve horizontalmente en la práctica). Tampoco se reposicionan los enemigos al redimensionar.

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

- `Juego.procesar_teclas()` (`sistema/juego.py:109-116`) define un diccionario `movimientos` con dos `lambda`: una para `"IZQUIERDA"` y otra para `"DERECHA"`. Se crean y ejecutan dentro del bucle del juego, capturan `self.ancho`/`self.alto` en el instante de la pulsación (resisten el redimensionado) y sustituyen la cadena `if/elif` para esas dos teclas.
- `DISPARAR`, `BOMBA` y `SALIR` permanecen como ramas normales: `DISPARAR` tiene un cooldown de dos pasos y no conviene comprimirlo en una lambda.

### Patrones

- **Factory Method / Static Factory**: `FabricaEnemigos.crear_formacion(ancho, nivel)` centraliza la creación de la formación y decide cuándo incluir al jefe.
- **Métodos estáticos de servicio**: `Colisiones.detectar_misiles()` y `detectar_bombas()` agrupan lógica sin estado.
- **Separación de responsabilidades**: `Juego` (reglas), `Pantalla` (render), `Controlador` (input), `Colisiones` (física), `Entidades` (modelo).

### Estilo

- Llamadas con **un argumento por línea**, con sangrías amplias.
- Comentarios en español, frecuentemente **sin tildes** (`Metodo abstracto`, `posicion`, `pequena`) — probablemente para evitar problemas de codificación en la consola de Windows.
- Nombres en español (`Juego`, `Pantalla`, `EnemigoBajo`, `recibir_danio`, `esta_viva`).

---

## 14. Scripts de prueba

### `prueba_entidades.py` (174 líneas)

Script lineal sin `curses` que imprime por consola y usa `assert` para fallar si una comprobación no se cumple. Un helper `imprimir_sprite()` sustituye `█` por `#` para evitar el `UnicodeEncodeError` que provocaban los bloques del escudo en consolas Windows con codificación `cp1252`:

1. Crea un `Jugador(20, 25)`: posición, vidas y sprite.
2. Crea un `EnemigoBajo`, un `EnemigoMedio` y un `EnemigoJefe`; imprime `type(enemigo).__name__`, vidas, puntos y sprite.
3. **Prueba de polimorfismo**: mueve los tres con `enemigo.mover(2, 1, 80, 30)` e imprime la nueva posición.
4. Prueba `Misil` y `Bomba` (mueve e imprime `dibujar()` e `y`).
5. Aplica `recibir_danio()` a un enemigo y comprueba `vidas` / `esta_viva()`.
6. Crea un `Escudo(10, 10)`, simula `recibir_danio(11, 12)`, comprueba la celda eliminada, que sigue existiendo y que se destruye al eliminar todas sus celdas.
7. Crea una `Puntuacion`, comprueba el valor inicial, la suma acumulada, `reiniciar()` y el bono de `sumar_oleada()` para los niveles 1 y 2.
8. Termina con `"TODAS LAS PRUEBAS FINALIZARON."` solo si todas las aserciones pasaron.

Ejecución: `.venv\Scripts\python prueba_entidades.py`.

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

1. **Bomba del jugador**: `Controlador` devuelve `"BOMBA"` y el marco anuncia `B: BOMBA`, pero `Juego.procesar_teclas()` hace `pass` (`sistema/juego.py:135-136`). `Jugador.lanzar_bomba()` y el par `tiempo_ultima_bomba`/`intervalo_bomba = 3.0` están definidos pero nunca se usan.
2. **Sin *game over*, menú ni reinicio**: al llegar a 0 vidas, `ejecutando = False` y el programa sale de `curses.wrapper` sin mostrar nada.
3. **Tecla `Q` no documentada en pantalla**: funciona, pero la línea de controles del marco no la muestra.

### Constantes declaradas pero sin uso

- `VIDAS_INICIALES`, `PUNTOS_ENEMIGO_*`, `VELOCIDAD_ENEMIGOS`, `VELOCIDAD_PROYECTILES`, `FILAS_ENEMIGOS`, `COLUMNAS_ENEMIGOS`.
- `Jugador.__tiempo_disparo`, `Jugador.__tiempo_bomba`.
- `Pantalla.limpiar_area()`.
- `Juego.tiempo_ultima_bomba`, `Juego.intervalo_bomba`.

Los valores están **duplicados o hardcodeados** en las clases correspondientes (vidas `3` en `Jugador`, puntos `10/20/50` en cada enemigo, columnas `6` y separación `9` en la fábrica, velocidad `1` en los proyectiles). Un posible trabajo de refactorización sería usar las constantes de `configuracion.py` como única fuente de verdad.

### Otros detalles

- El movimiento vertical del jugador es técnicamente posible en `Jugador.mover()`, pero el reposicionamiento automático de cada frame lo anula.
- Los escudos no se regeneran al subir de nivel.
- Los enemigos no se reposicionan cuando cambia el tamaño de la terminal (sí lo hacen jugador y escudos).
- `Pantalla.dibujar_marco()` dibuja el borde final como `"+" + "-" * (ancho - 2)` (`sistema/pantalla.py:206-210`): longitud total `ancho - 1` y sin el `+` de cierre. Es un detalle estético y, además, escribir `ancho - 1` guiones provocaría un `curses.error` en la última columna.
- El juego **no tiene sonido**, aunque la tecla `B` sugiere una "bomba" que podría haber tenido efecto especial.
- `modulos.txt` no menciona `ctypes`, que sí se importa en `invasores.py`.
- `__init__.py` de `entidades/` y `sistema/` permiten importar los paquetes; están vacíos.
- No hay gestión de persistencia (puntuación máxima, guardado de partida).

### Contraste con `ProgII_ProyectoFinal.pdf`

Además de lo anterior, el enunciado pide elementos aún no implementados: menú principal (*Iniciar partida / Salir*), una vida extra cada cierto número de niveles, mensaje de derrota con el puntaje total y retorno al menú con cualquier tecla. Los requisitos de al menos dos funciones `lambda` (ver §13) y de puntos extra por limpiar una oleada (ver §11) **ya están cubiertos**. Tampoco hay diagrama UML en JPG ni ZIP de entrega (la fuente PlantUML sí está en `diagrama.puml`, ver §17), y la velocidad de las oleadas (`sistema/juego.py:361-368`) no sigue la fórmula `1 seg/N` con `N = 12`.

### Incidencias detectadas en la revisión

- Una horda que desciende hasta `alto - 1` deja de ser alcanzable: el jugador está en `alto - 4` (`sistema/juego.py:269-278`), sus misiles salen en `y - 1` y suben (`entidades/jugador.py:44-49`), y la colisión exige igualdad exacta de fila (`sistema/colisiones.py:24-28`). Como el nivel solo termina al vaciar `self.enemigos`, la partida puede bloquearse.
- En una terminal de 70×25 el jefe se crea en `y = 17` (`entidades/fabrica_enemigos.py:51-59`) y queda fuera del área dibujable (`sistema/pantalla.py:235-236`).
- Los temporizadores inicializados a `0` junto con `time.monotonic()` (`sistema/juego.py:86-93`) hacen que los enemigos se muevan y disparen en el primer frame.

### Posibles mejoras sugeridas

| Prioridad | Mejora |
|---|---|
| Alta | Implementar la bomba del jugador (usar `lanzar_bomba()` y `intervalo_bomba`, con su propia colisión). |
| Alta | Añadir pantalla de fin de partida con puntaje final y opción de reiniciar. |
| Media | Unificar constantes: usar `VIDAS_INICIALES`, `PUNTOS_*`, `FILAS/COLUMNAS_ENEMIGOS` y velocidades desde `configuracion.py`. |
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
| `recursos/configuracion.py` | 31 | Todas las constantes globales, incluido `BONO_OLEADA`. |
| `entidades/nave.py` | 47 | `Nave(ABC)`, atributos privados y `recibir_danio()`. |
| `entidades/jugador.py` | 64 | `Jugador`, sprites, `disparar()` y `lanzar_bomba()`. |
| `entidades/enemigo.py` | 48 | `Enemigo(Nave)`, puntos, movimiento y `disparar()`. |
| `entidades/enemigo_bajo.py` | 14 | 1 vida / 10 puntos. |
| `entidades/enemigo_medio.py` | 15 | 2 vidas / 20 puntos. |
| `entidades/enemigo_jefe.py` | 16 | 3 vidas / 50 puntos. |
| `entidades/proyectil.py` | 29 | `Proyectil(ABC)` y `esta_en_pantalla()`. |
| `entidades/misil.py` | 14 | Sube, carácter `\|`. |
| `entidades/bomba.py` | 14 | Baja, carácter `*`. |
| `entidades/escudo.py` | 51 | Matriz destructible celda a celda. |
| `entidades/fabrica_enemigos.py` | 61 | Formación de 18/19 enemigos y jefe desde nivel 2. |
| `sistema/controlador.py` | 34 | Mapa de teclas → acciones. |
| `sistema/pantalla.py` | 259 | Colores, marco, estadísticas y `dibujar_sprite()`. |
| `sistema/colisiones.py` | 96 | Impactos por carácter y filtrado de listas. |
| `sistema/puntuacion.py` | 29 | `Puntuacion`: marcador privado, `sumar()`, `sumar_oleada()` y `reiniciar()`. |
| `sistema/juego.py` | 526 | Bucle principal, reglas, niveles y temporizadores. |
| `prueba_entidades.py` | 174 | Prueba de POO, entidades y puntuación por consola, con `assert`. |
| `prueba_pantalla.py` | 175 | Prueba visual de render con `curses`. |
| `requirements.txt` | 1 | `windows-curses`. |
| `modulos.txt` | 13 | Documentación de dependencias. |

---

## 17. Diagrama de clases

El diagrama se generó a partir del **código ejecutable**, no de esta documentación, y se mantiene como fuente PlantUML en **`diagrama.puml`** (raíz del repositorio). Incluye las **16 clases de producción**; `prueba_entidades.py` y `prueba_pantalla.py` no definen clases. Los tipos que aparecen son inferidos: el proyecto no usa anotaciones de tipo.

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
  -int __tiempo_disparo
  -int __tiempo_bomba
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
  +{static} List~Enemigo~ crear_formacion(int ancho, int nivel)
}

class Colisiones {
  +{static} tuple detectar_misiles(List~Misil~ misiles, List~Enemigo~ enemigos, List~Escudo~ escudos)
  +{static} List~Bomba~ detectar_bombas(List~Bomba~ bombas, Jugador jugador, List~Escudo~ escudos)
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
  +void dibujar_marco(int puntos, int nivel, int vidas)
  +void limpiar_area()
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
  -bool ejecutando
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
Jugador ..> Bomba : lanzar_bomba() (sin uso)
Enemigo ..> Bomba : disparar()
FabricaEnemigos ..> EnemigoBajo : crear_formacion()
FabricaEnemigos ..> EnemigoMedio : crear_formacion()
FabricaEnemigos ..> EnemigoJefe : crear_formacion()
Juego ..> FabricaEnemigos : crear_formacion()
Juego ..> Colisiones : detectar_misiles() / detectar_bombas()
Colisiones ..> Escudo : recibir_danio()
Colisiones ..> Jugador : recibir_danio()
Colisiones ..> Misil : x, y
Colisiones ..> Bomba : x, y

' ---------- Notas ----------
note right of Nave
  __x, __y y __vidas usan name mangling.
  Solo se mutan mediante _establecer_posicion().
end note

note right of Enemigo
  Sigue siendo abstracta: redeclara dibujar()
  como @abstractmethod.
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

Dos detalles del estado actual quedan reflejados explícitamente: `Jugador.lanzar_bomba()` existe pero no se usa en la partida (`BOMBA` es `pass` en `procesar_teclas()`), y `sistema/puntuacion.py` define `Puntuacion`, que encapsula el marcador que antes vivía en `Juego.puntos` y aplica el bono por oleada con `sumar_oleada()`.
