from entidades.jugador import Jugador
from entidades.enemigo_bajo import EnemigoBajo
from entidades.enemigo_medio import EnemigoMedio
from entidades.enemigo_jefe import EnemigoJefe
from entidades.misil import Misil
from entidades.bomba import Bomba
from entidades.escudo import Escudo
from sistema.puntuacion import Puntuacion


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

print("\nTODAS LAS PRUEBAS FINALIZARON.")