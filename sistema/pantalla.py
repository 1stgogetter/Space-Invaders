
import curses

from recursos.configuracion import (
    ANCHO_MINIMO,
    ALTO_MINIMO,
    COLOR_JUGADOR,
    COLOR_ENEMIGO_BAJO,
    COLOR_ENEMIGO_MEDIO,
    COLOR_ENEMIGO_JEFE,
    COLOR_MISIL,
    COLOR_BOMBA,
    COLOR_TEXTO,
    COLOR_ESCUDO
)


class Pantalla:

    def __init__(self, ventana):
        self.ventana = ventana

        self.alto, self.ancho = ventana.getmaxyx()

        self.area_x = 2
        self.area_y = 4

        self.area_ancho = max(0, self.ancho - 4)
        self.area_alto = max(0, self.alto - 7)

        self.configurar_colores()


    
    def actualizar_dimensiones(self):

        # Actualizar informacion de dimensiones de curses
        curses.update_lines_cols()

        # Consultar el nuevo tamaño de la ventana
        nuevo_alto, nuevo_ancho = self.ventana.getmaxyx()

        # Actualizar solamente si hubo cambios
        if nuevo_alto != self.alto or nuevo_ancho != self.ancho:

            self.alto = nuevo_alto
            self.ancho = nuevo_ancho

            self.area_ancho = max(0, self.ancho - 4)
            self.area_alto = max(0, self.alto - 7)


    def configurar_colores(self):

        curses.start_color()

        curses.init_pair(
            COLOR_JUGADOR,
            curses.COLOR_GREEN,
            curses.COLOR_BLACK
        )

        curses.init_pair(
            COLOR_ENEMIGO_BAJO,
            curses.COLOR_CYAN,
            curses.COLOR_BLACK
        )

        curses.init_pair(
            COLOR_ENEMIGO_MEDIO,
            curses.COLOR_YELLOW,
            curses.COLOR_BLACK
        )

        curses.init_pair(
            COLOR_ENEMIGO_JEFE,
            curses.COLOR_RED,
            curses.COLOR_BLACK
        )

        curses.init_pair(
            COLOR_MISIL,
            curses.COLOR_WHITE,
            curses.COLOR_BLACK
        )

        curses.init_pair(
            COLOR_BOMBA,
            curses.COLOR_MAGENTA,
            curses.COLOR_BLACK
        )

        curses.init_pair(
            COLOR_TEXTO,
            curses.COLOR_WHITE,
            curses.COLOR_BLACK
        )

        curses.init_pair(
            COLOR_ESCUDO,
            curses.COLOR_GREEN,
            curses.COLOR_BLACK
        )

    def pantalla_valida(self):
        return (
            self.ancho >= ANCHO_MINIMO
            and self.alto >= ALTO_MINIMO
        )

    def limpiar(self):
        self.ventana.erase()

    def dibujar_texto(self, y, x, texto, color=COLOR_TEXTO):

        if 0 <= y < self.alto and 0 <= x < self.ancho:

            texto = str(texto)

            disponible = self.ancho - x - 1

            if disponible > 0:
                texto = texto[:disponible]

                self.ventana.addstr(
                    y,
                    x,
                    texto,
                    curses.color_pair(color)
                )

    def dibujar_texto_centrado(self, fila, texto, color=COLOR_TEXTO):

        texto = str(texto)

        posicion_x = max(
            0,
            (self.ancho - len(texto)) // 2
        )

        self.dibujar_texto(
            fila,
            posicion_x,
            texto,
            color
        )

    def dibujar_marco(self, puntos, nivel, vidas):

        if not self.pantalla_valida():
            return

        # Borde superior
        self.ventana.addstr(
            0, 0,
            "+" + "-" * (self.ancho - 2) + "+"
        )

        # Titulo
        titulo = " SPACE INVADERS "

        self.dibujar_texto(
            1,
            (self.ancho - len(titulo)) // 2,
            titulo,
            COLOR_JUGADOR
        )

        # Estadisticas
        estadisticas = (
            f"PUNTOS: {puntos:06d}     "
            f"NIVEL: {nivel:02d}     "
            f"VIDAS: {vidas}"
        )


        #self.dibujar_texto(
        #    2,
        #    3,
        #    estadisticas
        #)
        
        posicion_estadisticas = max(
            1,
            (self.ancho - len(estadisticas)) // 2
        )

        self.dibujar_texto(
            2,
            posicion_estadisticas,
            estadisticas
        )

        # Separador superior
        self.ventana.addstr(
            3, 0,
            "+" + "-" * (self.ancho - 2) + "+"
        )

        # Bordes laterales
        for y in range(4, self.alto - 3):

            self.ventana.addch(y, 0, "|")
            self.ventana.addch(y, self.ancho - 1, "|")

        # Separador inferior
        self.ventana.addstr(
            self.alto - 3,
            0,
            "+" + "-" * (self.ancho - 2) + "+"
        )

        # Controles
        controles = (
            "A/D: MOVER   ESPACIO: DISPARAR   B: BOMBA"
        )

        self.dibujar_texto(
            self.alto - 2,
            3,
            controles
        )

        # Borde final
        self.ventana.addstr(
            self.alto - 1,
            0,
            "+" + "-" * (self.ancho - 2)
        )

    def dibujar_sprite(
        self,
        x,
        y,
        sprite,
        color=COLOR_TEXTO
    ):

        for fila, linea in enumerate(sprite):

            posicion_y = self.area_y + y + fila
            posicion_x = self.area_x + x

            if not (0 <= posicion_y < self.alto - 3):
                continue

            if posicion_x < self.area_x:
                continue

            disponible = (
                self.area_x + self.area_ancho - posicion_x
            )

            if disponible <= 0:
                continue

            linea = linea[:disponible]

            if linea:
                self.ventana.addstr(
                    posicion_y,
                    posicion_x,
                    linea,
                    curses.color_pair(color)
                )

    def actualizar(self):
        self.ventana.refresh()
