
from abc import ABC, abstractmethod


class Nave(ABC):

    def __init__(self, x, y, vidas):
        # Atributos privados
        self.__x = x
        self.__y = y
        self.__vidas = vidas

    # Propiedades para consultar los atributos
    @property
    def x(self):
        return self.__x

    @property
    def y(self):
        return self.__y

    @property
    def vidas(self):
        return self.__vidas

    # Modificar posicion desde las clases hijas
    def _establecer_posicion(self, x, y):
        self.__x = x
        self.__y = y

    # Recibir daño
    def recibir_danio(self, cantidad=1):
        self.__vidas = max(0, self.__vidas - cantidad)

    # Comprobar si sigue viva
    def esta_viva(self):
        return self.__vidas > 0

    # Metodo abstracto de movimiento
    @abstractmethod
    def mover(self, dx, dy, ancho, alto):
        pass

    # Metodo abstracto para dibujar
    @abstractmethod
    def dibujar(self):
        pass
