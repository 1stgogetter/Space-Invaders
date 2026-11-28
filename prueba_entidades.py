from entidades.jugador import Jugador
from entidades.enemigo_bajo import EnemigoBajo
from entidades.enemigo_medio import EnemigoMedio
from entidades.enemigo_jefe import EnemigoJefe
from entidades.fabrica_enemigos import FabricaEnemigos
from entidades.misil import Misil
from entidades.bomba import Bomba
from entidades.escudo import Escudo
from sistema.colisiones import Colisiones
from sistema.puntuacion import Puntuacion

from recursos.configuracion import (
    ANCHO_MINIMO,
    ALTO_MINIMO,
    VIDAS_INICIALES,
    VELOCIDAD_ENEMIGOS,
    MARGEN_DESCENSO_ENEMIGOS
)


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
assert partida.intervalo_enemigos == VELOCIDAD_ENEMIGOS

partida.nivel = 4
partida.puntuacion.sumar(999)
partida.intervalo_enemigos = 0.1
partida.reiniciar_partida()

assert partida.nivel == 1
assert partida.puntuacion.puntos == 0
assert partida.intervalo_enemigos == VELOCIDAD_ENEMIGOS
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

print("\nTODAS LAS PRUEBAS FINALIZARON.")