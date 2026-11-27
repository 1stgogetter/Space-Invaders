
import curses


class Controlador:

    def __init__(self, ventana):
        self.ventana = ventana

        # No esperar a que el jugador presione una tecla
        self.ventana.nodelay(True)

        # Habilitar las flechas
        self.ventana.keypad(True)

    def leer_tecla(self):
        tecla = self.ventana.getch()

        if tecla in (ord("a"), ord("A"), curses.KEY_LEFT):
            return "IZQUIERDA"

        elif tecla in (ord("d"), ord("D"), curses.KEY_RIGHT):
            return "DERECHA"

        elif tecla == ord(" "):
            return "DISPARAR"

        elif tecla in (ord("b"), ord("B")):
            return "BOMBA"

        elif tecla in (ord("q"), ord("Q")):
            return "SALIR"

        return None
