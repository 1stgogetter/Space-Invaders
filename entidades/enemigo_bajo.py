
from entidades.enemigo import Enemigo

from recursos.configuracion import PUNTOS_ENEMIGO_BAJO


class EnemigoBajo(Enemigo):

    def __init__(self, x, y):
        super().__init__(x, y, 1, PUNTOS_ENEMIGO_BAJO)

    def dibujar(self):
        return [
            "\\_/",
            "/_\\"
        ]
