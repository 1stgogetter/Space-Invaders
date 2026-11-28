
from entidades.proyectil import Proyectil


class Bomba(Proyectil):

    RADIO_EXPLOSION = 5
    DANIO_EXPLOSION = 2

    def __init__(self, x, y, velocidad=1 ):
        super().__init__(x, y, velocidad)

    def mover(self):
        self._y += self._velocidad

    def dibujar(self):
        return "*"
