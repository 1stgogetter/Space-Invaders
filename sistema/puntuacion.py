from recursos.configuracion import BONO_OLEADA


class Puntuacion:

    def __init__(self):

        self.__puntos = 0

    @property
    def puntos(self):
        return self.__puntos

    def sumar(self, cantidad):

        if cantidad > 0:
            self.__puntos += cantidad

    def sumar_oleada(self, nivel):

        bono = BONO_OLEADA * nivel

        self.sumar(bono)

        return bono

    def reiniciar(self):

        self.__puntos = 0
