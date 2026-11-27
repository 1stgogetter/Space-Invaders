
import curses

from sistema.pantalla import Pantalla

from entidades.jugador import Jugador
from entidades.enemigo_bajo import EnemigoBajo
from entidades.enemigo_medio import EnemigoMedio
from entidades.enemigo_jefe import EnemigoJefe
from entidades.misil import Misil
from entidades.bomba import Bomba

from recursos.configuracion import (
    COLOR_JUGADOR,
    COLOR_ENEMIGO_BAJO,
    COLOR_ENEMIGO_MEDIO,
    COLOR_ENEMIGO_JEFE,
    COLOR_MISIL,
    COLOR_BOMBA,
    COLOR_ESCUDO
)


def ejecutar(ventana):

    try:
        curses.curs_set(0)
    except curses.error:
        pass
    ventana.keypad(True)

    pantalla = Pantalla(ventana)

    if not pantalla.pantalla_valida():

        pantalla.limpiar()

        pantalla.dibujar_texto(
            2,
            2,
            "La terminal es demasiado pequena."
        )

        pantalla.dibujar_texto(
            4,
            2,
            "Utiliza al menos 70 columnas y 25 filas."
        )

        pantalla.actualizar()
        ventana.getch()
        return

    # Crear jugador
    jugador = Jugador(
        pantalla.area_ancho // 2 - 2,
        pantalla.area_alto - 4
    )

    # Crear enemigos
    #enemigos = [
       # EnemigoBajo(5, 3),
       # EnemigoBajo(15, 3),
      #  EnemigoBajo(25, 3),

     #   EnemigoMedio(10, 9),
    #    EnemigoMedio(25, 9),

    #    EnemigoJefe(40, 3)
    #]

    centro = pantalla.area_ancho // 2

    enemigos = [
        # Primera fila
        EnemigoBajo(centro - 18, 3),
        EnemigoBajo(centro - 9, 3),
        EnemigoBajo(centro, 3),
        EnemigoBajo(centro + 9, 3),

        # Segunda fila
        EnemigoMedio(centro - 12, 8),
        EnemigoMedio(centro, 8),
        EnemigoMedio(centro + 12, 8),

        # Tercera fila
        EnemigoJefe(centro - 4, 14)
    ]

    # Crear proyectiles de prueba
    misil = Misil(35, 17)
    bomba = Bomba(45, 10)

    while True:

        pantalla.limpiar()

        # Dibujar marco y estadisticas
        pantalla.dibujar_marco(
            puntos=1250,
            nivel=2,
            vidas=jugador.vidas
        )

        # Dibujar enemigos
        for enemigo in enemigos:

            if isinstance(enemigo, EnemigoBajo):
                color = COLOR_ENEMIGO_BAJO

            elif isinstance(enemigo, EnemigoMedio):
                color = COLOR_ENEMIGO_MEDIO

            else:
                color = COLOR_ENEMIGO_JEFE

            pantalla.dibujar_sprite(
                enemigo.x,
                enemigo.y,
                enemigo.dibujar(),
                color
            )

        # Dibujar escudos de prueba

        centro = pantalla.area_ancho // 2

        pantalla.dibujar_sprite(
            centro - 18,
            pantalla.area_alto - 9,
            ["██████", "██████"],
            COLOR_ESCUDO
        )

        pantalla.dibujar_sprite(
            centro + 12,
            pantalla.area_alto - 9,
            ["██████", "██████"],
            COLOR_ESCUDO
        )

        # Dibujar proyectiles
        pantalla.dibujar_sprite(
            misil.x,
            misil.y,
            [misil.dibujar()],
            COLOR_MISIL
        )

        pantalla.dibujar_sprite(
            bomba.x,
            bomba.y,
            [bomba.dibujar()],
            COLOR_BOMBA
        )

        # Dibujar jugador
        pantalla.dibujar_sprite(
            jugador.x,
            jugador.y,
            jugador.dibujar(),
            COLOR_JUGADOR
        )

        pantalla.actualizar()

        # Esperar una tecla
        tecla = ventana.getch()

        if tecla == ord("q") or tecla == ord("Q"):
            break


if __name__ == "__main__":
    curses.wrapper(ejecutar)
