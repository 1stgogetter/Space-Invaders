
from entidades.enemigo import Enemigo

from recursos.configuracion import PUNTOS_ENEMIGO_JEFE


class EnemigoJefe(Enemigo):

    def __init__(self, x, y):
        super().__init__(x, y, 3, PUNTOS_ENEMIGO_JEFE)

    def dibujar(self):
        return [
            " /MMM\\ ",
            "| O O |",
            "|  V  |",
            " \\___/ "
        ]
