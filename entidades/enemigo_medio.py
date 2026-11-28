
from entidades.enemigo import Enemigo

from recursos.configuracion import PUNTOS_ENEMIGO_MEDIO


class EnemigoMedio(Enemigo):

    def __init__(self, x, y):
        super().__init__(x, y, 2, PUNTOS_ENEMIGO_MEDIO)

    def dibujar(self):
        return [
            ".-^-.",
            "|o o|",
            "\\___/"
        ]
