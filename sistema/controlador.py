
import curses


class Controlador:

    def __init__(self, ventana):
        self.ventana = ventana

        # No esperar a que el jugador presione una tecla
        self.ventana.nodelay(True)

        # Habilitar las flechas
        self.ventana.keypad(True)

    def leer_tecla_cruda(self):
        return self.ventana.getch()

    def vaciar_teclas(self):

        # Descartar teclas pendientes sin bloquear (nodelay esta activo)
        for _ in range(32):
            if self.leer_tecla_cruda() == -1:
                break

    def leer_tecla(self):
        tecla = self.leer_tecla_cruda()

        if tecla in (ord("w"), ord("W"), curses.KEY_UP):
            return "ARRIBA"

        elif tecla in (ord("s"), ord("S"), curses.KEY_DOWN):
            return "ABAJO"

        elif tecla in (ord("a"), ord("A"), curses.KEY_LEFT):
            return "IZQUIERDA"

        elif tecla in (ord("d"), ord("D"), curses.KEY_RIGHT):
            return "DERECHA"

        elif tecla == ord(" "):
            return "DISPARAR"

        elif tecla in (curses.KEY_ENTER, 10, 13):
            return "CONFIRMAR"

        elif tecla in (ord("b"), ord("B")):
            return "BOMBA"

        elif tecla in (ord("q"), ord("Q")):
            return "SALIR"

        return None
