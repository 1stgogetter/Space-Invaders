
from abc import ABC, abstractmethod


class Proyectil(ABC):

    def __init__(self, x, y, velocidad):
        self._x = x
        self._y = y
        self._velocidad = velocidad

    @property
    def x(self):
        return self._x

    @property
    def y(self):
        return self._y

    def esta_en_pantalla(self, alto):
        return 0 <= self._y < alto

    @abstractmethod
    def mover(self):
        pass

    @abstractmethod
    def dibujar(self):
        pass
