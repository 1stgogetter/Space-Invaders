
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

        accion = None

        # Drenar todas las teclas pendientes del frame. El sistema opera
        # mas rapido que los 20 fps del juego: si solo se leyera una tecla,
        # la cola de repeticiones seguiria moviendo al jugador tras soltarla.
        while True:

            tecla = self.leer_tecla_cruda()

            if tecla == -1:
                break

            if tecla in (ord("w"), ord("W"), curses.KEY_UP):
                accion = "ARRIBA"

            elif tecla in (ord("s"), ord("S"), curses.KEY_DOWN):
                accion = "ABAJO"

            elif tecla in (ord("a"), ord("A"), curses.KEY_LEFT):
                accion = "IZQUIERDA"

            elif tecla in (ord("d"), ord("D"), curses.KEY_RIGHT):
                accion = "DERECHA"

            elif tecla == ord(" "):
                accion = "DISPARAR"

            elif tecla in (curses.KEY_ENTER, 10, 13):
                accion = "CONFIRMAR"

            elif tecla in (ord("b"), ord("B")):
                accion = "BOMBA"

            elif tecla in (ord("q"), ord("Q")):
                accion = "SALIR"

        return accion
