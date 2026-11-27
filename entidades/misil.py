
from entidades.proyectil import Proyectil


class Misil(Proyectil):

    def __init__(self, x, y):
        super().__init__(x, y, 1)

    def mover(self):
        self._y -= self._velocidad

    def dibujar(self):
        return "|"
