
from abc import abstractmethod
from entidades.nave import Nave
from entidades.bomba import Bomba

from recursos.configuracion import MARGEN_DESCENSO_ENEMIGOS


class Enemigo(Nave):

    def __init__(self, x, y, vidas, puntos):
        super().__init__(x, y, vidas)

        self.__puntos = puntos

    @property
    def puntos(self):
        return self.__puntos

    def mover(self, dx, dy, ancho, alto):

        ancho_sprite = max(
            len(linea) for linea in self.dibujar()
        )

        nueva_x = max(
            0,
            min(self.x + dx, ancho - ancho_sprite)
        )

        nueva_y = max(
            0,
            min(
                self.y + dy,
                alto - MARGEN_DESCENSO_ENEMIGOS
            )
        )

        self._establecer_posicion(
            nueva_x,
            nueva_y
        )

    def disparar(self):

        return Bomba(
            self.x + 1,
            self.y + len(self.dibujar())
        )

    @abstractmethod
    def dibujar(self):
        pass
