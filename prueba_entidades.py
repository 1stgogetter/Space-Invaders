from entidades.jugador import Jugador
from entidades.enemigo_bajo import EnemigoBajo
from entidades.enemigo_medio import EnemigoMedio
from entidades.enemigo_jefe import EnemigoJefe
from entidades.fabrica_enemigos import FabricaEnemigos
from entidades.misil import Misil
from entidades.bomba import Bomba
from entidades.escudo import Escudo
from sistema.colisiones import Colisiones
from sistema.controlador import Controlador
from sistema.puntuacion import Puntuacion

from recursos.configuracion import (
    ANCHO_MINIMO,
    ALTO_MINIMO,
    VIDAS_INICIALES,
    N_INICIAL,
    INCREMENTO_N,
    N_MAXIMO,
    INTERVALO_FRAMES,
    INTERVALO_MISIL_JUGADOR,
    INTERVALO_DISPARO_ENEMIGO,
    REDUCCION_INTERVALO_DISPARO,
    MARGEN_DESCENSO_ENEMIGOS
)


def aproximado(valor, esperado, tolerancia=1e-9):

    return abs(valor - esperado) < tolerancia


def imprimir_sprite(sprite):

    # Las consolas de Windows pueden usar cp1252 y no mostrar "█".
    for linea in sprite:
        print(linea.replace("█", "#"))


print("=== PRUEBA DE SPACE INVADERS ===\n")


# Crear jugador
jugador = Jugador(20, 25)

print("JUGADOR:")
print("Posicion:", jugador.x, jugador.y)
print("Vidas:", jugador.vidas)

imprimir_sprite(jugador.dibujar())

assert jugador.vidas == 3


# Crear enemigos
enemigos = [
    EnemigoBajo(5, 5),
    EnemigoMedio(15, 5),
    EnemigoJefe(25, 5)
]

print("\nENEMIGOS:")

for enemigo in enemigos:

    print(
        type(enemigo).__name__,
        "- Vidas:", enemigo.vidas,
        "- Puntos:", enemigo.puntos
    )

    imprimir_sprite(enemigo.dibujar())


# Probar polimorfismo
print("\nPRUEBA DE POLIMORFISMO:")

for enemigo in enemigos:

    x_original = enemigo.x
    y_original = enemigo.y

    enemigo.mover(2, 1, 80, 30)

    print(
        type(enemigo).__name__,
        "Nueva posicion:",
        enemigo.x,
        enemigo.y
    )

    assert enemigo.x == x_original + 2
    assert enemigo.y == y_original + 1


# Probar proyectiles
print("\nPROYECTILES:")

misil = Misil(20, 20)
bomba = Bomba(25, 10)

misil.mover()
bomba.mover()

print("Misil:", misil.dibujar(), misil.y)
print("Bomba:", bomba.dibujar(), bomba.y)

assert misil.y == 19
assert bomba.y == 11


# Probar daño
print("\nPRUEBA DE VIDAS:")

enemigos[0].recibir_danio()

print("Vidas restantes:", enemigos[0].vidas)
print("Sigue vivo:", enemigos[0].esta_viva())

assert enemigos[0].vidas == 0
assert not enemigos[0].esta_viva()


# Probar escudos
print("\nPRUEBA DE ESCUDOS:")

escudo = Escudo(10, 10)

print("\nEscudo original:")

imprimir_sprite(escudo.dibujar())


# Simular un impacto
print("\nImpacto recibido:")

assert escudo.recibir_danio(11, 12)
assert escudo.dibujar()[2][1] == " "

imprimir_sprite(escudo.dibujar())


# Comprobar si sigue existiendo
print("\nEscudo destruido:", escudo.esta_destruido())

assert not escudo.esta_destruido()

# Destruir las celdas restantes y comprobar el estado final
for fila, linea in enumerate(escudo.dibujar()):

    for columna, caracter in enumerate(linea):

        if caracter != " ":
            escudo.recibir_danio(
                escudo.x + columna,
                escudo.y + fila
            )

assert escudo.esta_destruido()


# Probar puntuacion
print("\nPRUEBA DE PUNTUACION:")

puntuacion = Puntuacion()

assert puntuacion.puntos == 0

puntuacion.sumar(10)
puntuacion.sumar(20)

print("Puntos acumulados:", puntuacion.puntos)

assert puntuacion.puntos == 30

puntuacion.reiniciar()

print("Puntos tras reiniciar:", puntuacion.puntos)

assert puntuacion.puntos == 0

bono = puntuacion.sumar_oleada(1)

print("Bono por oleada 1:", bono)

assert bono == 100
assert puntuacion.puntos == 100

bono = puntuacion.sumar_oleada(2)

print("Bono por oleada 2:", bono)

assert bono == 200
assert puntuacion.puntos == 300

# Verificar geometria, alcance y reinicio sin curses
print("\nGEOMETRIA Y REINICIO:")

ancho = ANCHO_MINIMO - 4
alto = ALTO_MINIMO - 7
fila_impacto = (alto - 4) - 2

formacion = FabricaEnemigos.crear_formacion(ancho, 2, alto)
x_jefe = formacion[-1].x

assert len(formacion) == 19
assert formacion[-1].y == fila_impacto
assert formacion[-1].y + len(formacion[-1].dibujar()) - 1 <= alto - 1

for _ in range(30):

    for enemigo in formacion:

        assert any(
            enemigo.y + fila <= fila_impacto
            and any(caracter != " " for caracter in linea)
            for fila, linea in enumerate(enemigo.dibujar())
        )

        enemigo.mover(0, 1, ancho, alto)

assert max(e.y for e in formacion) == alto - MARGEN_DESCENSO_ENEMIGOS

print("Horda alcanzable hasta y:", max(e.y for e in formacion))

jefe = formacion[-1]
jugador_prueba = Jugador(x_jefe, alto - 4)
puntos_jefe = 0

for _ in range(3):

    misil_jefe = jugador_prueba.disparar()
    misil_jefe.mover()

    _, vivos, puntos = Colisiones.detectar_misiles(
        [misil_jefe], [jefe], []
    )

    puntos_jefe += puntos

assert not jefe.esta_viva()
assert puntos_jefe == 50

jefe_fuera = EnemigoJefe(x_jefe, fila_impacto + 1)
misil_fuera = jugador_prueba.disparar()
misil_fuera.mover()

_, vivos, puntos = Colisiones.detectar_misiles(
    [misil_fuera], [jefe_fuera], []
)

assert vivos
assert puntos == 0

print("Jefe alcanzable con 3 misiles; fuera de rango, intacto")

import sistema.juego as modulo_juego


class PantallaFalsa:

    def __init__(self, ventana):
        self.area_ancho = ancho
        self.area_alto = alto


class ControladorFalso:

    def __init__(self, ventana):
        pass

    def leer_tecla_cruda(self):
        return -1

    def vaciar_teclas(self):
        pass


modulo_juego.Pantalla = PantallaFalsa
modulo_juego.Controlador = ControladorFalso

partida = modulo_juego.Juego(None)

assert partida.estado == modulo_juego.MENU
assert partida.nivel == 1
assert partida.jugador.vidas == VIDAS_INICIALES
assert partida.puntuacion.puntos == 0
assert partida.tiempo_inicio_nivel > 0
assert partida.tiempo_movimiento_enemigos > 0
assert partida.tiempo_disparo_enemigo > 0
assert aproximado(partida.intervalo_enemigos, 1 / N_INICIAL)

partida.nivel = 4
partida.puntuacion.sumar(999)
partida.intervalo_enemigos = 0.1
partida.reiniciar_partida()

assert partida.nivel == 1
assert partida.puntuacion.puntos == 0
assert aproximado(partida.intervalo_enemigos, 1 / N_INICIAL)
assert partida.tiempo_movimiento_enemigos > 0

y_enemigos = [enemigo.y for enemigo in partida.enemigos]

partida.pantalla.area_ancho = ancho + 10
partida.pantalla.area_alto = alto + 12
partida.ancho = partida.pantalla.area_ancho
partida.alto = partida.pantalla.area_alto
partida.adaptar_redimension(ancho)

assert [enemigo.y for enemigo in partida.enemigos] == y_enemigos
assert partida.jugador.y == partida.alto - 4

print("Reinicio y redimension sin curses: OK")


# Velocidad del zigzag segun el enunciado (1 seg/N)
print("\nVELOCIDAD 1 SEG/N:")

assert aproximado(
    partida._calcular_intervalo_enemigos(1),
    1 / N_INICIAL
)
assert aproximado(
    partida._calcular_intervalo_enemigos(2),
    1 / (N_INICIAL + INCREMENTO_N)
)
assert aproximado(
    partida._calcular_intervalo_enemigos(50),
    1 / N_MAXIMO
)

partida_siguiente = modulo_juego.Juego(None)
partida_siguiente.nivel = 1
partida_siguiente.iniciar_siguiente_nivel()

assert aproximado(
    partida_siguiente.intervalo_enemigos,
    1 / (N_INICIAL + INCREMENTO_N)
)
assert aproximado(
    partida_siguiente.intervalo_disparo_enemigo,
    INTERVALO_DISPARO_ENEMIGO - REDUCCION_INTERVALO_DISPARO
)


class RelojFalso:

    def __init__(self):
        self.actual = 0.0

    def monotonic(self):
        return self.actual

    def sleep(self, segundos):
        self.actual += segundos


reloj_original = modulo_juego.time
reloj = RelojFalso()
modulo_juego.time = reloj

partida_reloj = modulo_juego.Juego(None)
partida_reloj.intervalo_enemigos = 1 / N_INICIAL

pasos = 0

for _ in range(20):

    antes = [(enemigo.x, enemigo.y) for enemigo in partida_reloj.enemigos]

    reloj.actual += INTERVALO_FRAMES
    partida_reloj.actualizar_enemigos()

    despues = [(enemigo.x, enemigo.y) for enemigo in partida_reloj.enemigos]

    if antes != despues:
        pasos += 1

# 20 frames de 0.05 s = 1 s => N_INICIAL movimientos, no los 10 del frame
assert pasos == N_INICIAL

partida_reloj.intervalo_disparo_enemigo = INTERVALO_DISPARO_ENEMIGO
partida_reloj.tiempo_disparo_enemigo = reloj.actual
bombas_antes = len(partida_reloj.bombas_enemigas)

for _ in range(61):

    reloj.actual += INTERVALO_FRAMES
    partida_reloj.disparar_enemigos()

assert len(partida_reloj.bombas_enemigas) - bombas_antes == 1

modulo_juego.time = reloj_original

print("1 segundo =", pasos, "movimientos; disparo enemigo acumulado: OK")


# Movimiento del jugador y cadencia de disparo
print("\nCONTROL DEL JUGADOR:")


class ControladorMovimiento:

    def __init__(self, ventana):
        self.acciones = []

    def leer_tecla(self):
        if self.acciones:
            return self.acciones.pop(0)
        return None

    def leer_tecla_cruda(self):
        return -1

    def vaciar_teclas(self):
        pass


controlador_original = modulo_juego.Controlador
modulo_juego.Controlador = ControladorMovimiento

partida_movimiento = modulo_juego.Juego(None)
x_inicial = partida_movimiento.jugador.x

partida_movimiento.controlador.acciones = ["DERECHA"]
partida_movimiento.procesar_teclas()
assert partida_movimiento.jugador.x == x_inicial + 3

partida_movimiento.controlador.acciones = ["IZQUIERDA"]
partida_movimiento.procesar_teclas()
assert partida_movimiento.jugador.x == x_inicial

partida_movimiento.controlador.acciones = [None]
partida_movimiento.procesar_teclas()
assert partida_movimiento.jugador.x == x_inicial

partida_movimiento.controlador.acciones = ["IZQUIERDA"] * 30

for _ in range(30):
    partida_movimiento.procesar_teclas()

assert partida_movimiento.jugador.x == 0

partida_movimiento.controlador.acciones = ["DERECHA"] * 30

for _ in range(30):
    partida_movimiento.procesar_teclas()

assert partida_movimiento.jugador.x == ancho - Jugador.ANCHO


reloj_cadencia = RelojFalso()
modulo_juego.time = reloj_cadencia

partida_cadencia = modulo_juego.Juego(None)
partida_cadencia.controlador.acciones = ["DISPARAR"] * 21
misiles_antes = len(partida_cadencia.misiles)

for _ in range(21):

    reloj_cadencia.actual += INTERVALO_FRAMES
    partida_cadencia.procesar_teclas()

disparos = len(partida_cadencia.misiles) - misiles_antes

assert disparos == 4
assert aproximado(
    partida_cadencia.intervalo_misil,
    INTERVALO_MISIL_JUGADOR
)

modulo_juego.time = reloj_original
modulo_juego.Controlador = controlador_original

print("Paso ±3 y", disparos, "disparos en 1 segundo: OK")


# La cola de repeticiones no debe sobrevivir al frame
print("\nCOLAS DE TECLAS:")


class VentanaTeclas:

    def __init__(self, teclas):
        self.teclas = list(teclas)
        self.lecturas = 0

    def nodelay(self, valor):
        pass

    def keypad(self, valor):
        pass

    def getch(self):
        self.lecturas += 1

        if self.teclas:
            return self.teclas.pop(0)

        return -1


ventana_teclas = VentanaTeclas([
    ord("d"), ord("d"), ord("d"), ord(" ")
])
controlador_teclas = Controlador(ventana_teclas)

# Gana la ultima accion reconocible y no queda nada pendiente
assert controlador_teclas.leer_tecla() == "DISPARAR"
assert ventana_teclas.teclas == []
assert ventana_teclas.lecturas == 5
assert controlador_teclas.leer_tecla() is None

ventana_teclas = VentanaTeclas([
    ord(" "), ord("d"), ord("d")
])
controlador_teclas = Controlador(ventana_teclas)
assert controlador_teclas.leer_tecla() == "DERECHA"

print("Cola drenada sin movimiento extra: OK")


# Ritmo jugable con la velocidad nueva (autoplayer determinista)
print("\nRITMO CON 1 SEG/N:")

import random


def simular_oleada(intervalo, fuego, semilla, nivel=1):

    formacion = FabricaEnemigos.crear_formacion(ancho, nivel, alto)
    jugador_sim = Jugador(ancho // 2 - 2, alto - 4)

    ancho_escudo = max(len(linea) for linea in Escudo(0, 0).estructura)

    escudos_sim = [
        Escudo(
            max(
                0,
                min(
                    (ancho // 4) * (i + 1) - ancho_escudo // 2,
                    ancho - ancho_escudo
                )
            ),
            max(0, alto - 12)
        )
        for i in range(3)
    ]

    misiles_sim = []
    bombas_sim = []
    azar = random.Random(semilla)

    t = 0.0
    deadline_mov = 0.0
    deadline_fuego = 0.0
    ultimo_misil = 0.0
    direccion = 1

    while t < 60.0 and formacion and jugador_sim.vidas > 0:

        t += INTERVALO_FRAMES
        ahora = round(t, 6)

        objetivo = min(
            formacion,
            key=lambda e: (-e.y, abs(e.x - jugador_sim.x))
        )

        jugador_sim.mover(
            max(-3, min(3, objetivo.x - jugador_sim.x)),
            0,
            ancho,
            alto
        )

        if ahora - ultimo_misil >= INTERVALO_MISIL_JUGADOR:
            misiles_sim.append(jugador_sim.disparar())
            ultimo_misil = ahora

        movimientos = 0

        while (
            ahora - deadline_mov >= intervalo - 1e-12
            and movimientos < 4
        ):

            deadline_mov += intervalo
            movimientos += 1

            cambiar = any(
                (
                    direccion > 0
                    and e.x + max(len(l) for l in e.dibujar())
                    >= ancho - 1
                )
                or (direccion < 0 and e.x <= 0)
                for e in formacion
            )

            if cambiar:
                direccion *= -1
                for enemigo in formacion:
                    enemigo.mover(0, 1, ancho, alto)
            else:
                for enemigo in formacion:
                    enemigo.mover(direccion, 0, ancho, alto)

        while ahora - deadline_fuego >= fuego - 1e-12:

            deadline_fuego += fuego

            if formacion:
                bombas_sim.append(azar.choice(formacion).disparar())

        for misil in misiles_sim:
            misil.mover()

        misiles_sim = [
            misil for misil in misiles_sim
            if misil.esta_en_pantalla(alto) and 0 <= misil.x < ancho
        ]

        for bomba in bombas_sim:
            bomba.mover()

        bombas_sim = [
            bomba for bomba in bombas_sim
            if bomba.esta_en_pantalla(alto) and 0 <= bomba.x < ancho
        ]

        misiles_sim, formacion, _ = Colisiones.detectar_misiles(
            misiles_sim, formacion, escudos_sim
        )

        bombas_sim = Colisiones.detectar_bombas(
            bombas_sim, jugador_sim, escudos_sim
        )

    return t, not formacion, VIDAS_INICIALES - jugador_sim.vidas


tiempos = []

for semilla in (1, 2, 3):

    tiempo, victoria, vidas_perdidas = simular_oleada(
        1 / N_INICIAL,
        INTERVALO_DISPARO_ENEMIGO,
        semilla
    )

    assert victoria
    assert 5.0 <= tiempo <= 30.0
    assert vidas_perdidas <= 2

    tiempos.append(round(tiempo, 1))

print("Oleada 1 con 1/12 s:", tiempos, "segundos")


tiempos_nivel_2 = []

for semilla in (1, 2, 3):

    tiempo, victoria, vidas_perdidas = simular_oleada(
        1 / (N_INICIAL + INCREMENTO_N),
        INTERVALO_DISPARO_ENEMIGO - REDUCCION_INTERVALO_DISPARO,
        semilla,
        nivel=2
    )

    assert victoria
    assert tiempo <= 20.0
    assert vidas_perdidas <= 2

    tiempos_nivel_2.append(round(tiempo, 1))

print("Oleada 2 con 1/13 s:", tiempos_nivel_2, "segundos")

print("\nTODAS LAS PRUEBAS FINALIZARON.")