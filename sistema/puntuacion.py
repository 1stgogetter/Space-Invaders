

class Puntuacion:

    def __init__(self):

        self.__puntos = 0

    @property
    def puntos(self):
        return self.__puntos

    def sumar(self, cantidad):

        if cantidad > 0:
            self.__puntos += cantidad

    def reiniciar(self):

        self.__puntos = 0
