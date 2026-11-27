
import curses
import ctypes
import os

from sistema.juego import Juego


def maximizar_terminal():

    if os.name == "nt":

        try:

            if os.environ.get("WT_SESSION"):

                # Obtener la ventana activa de Windows Terminal
                ventana = ctypes.windll.user32.GetForegroundWindow()

            else:

                # Obtener la ventana de la consola clasica
                ventana = ctypes.windll.kernel32.GetConsoleWindow()

            if ventana:

                # Intentar maximizar la ventana
                ctypes.windll.user32.ShowWindow(
                    ventana,
                    3
                )

        except Exception:
            pass


def ejecutar(ventana):

    # Configurar terminal
    curses.curs_set(0)
    curses.noecho()
    curses.cbreak()
    ventana.keypad(True)

    # Crear y ejecutar partida
    juego = Juego(ventana)
    juego.ejecutar()


if __name__ == "__main__":

    try:

        # Intentar maximizar antes de iniciar curses
        maximizar_terminal()

        curses.wrapper(ejecutar)

    except KeyboardInterrupt:
        print("Juego interrumpido.")
