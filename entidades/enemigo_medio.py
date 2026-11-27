
from entidades.enemigo import Enemigo


class EnemigoMedio(Enemigo):

    def __init__(self, x, y):
        super().__init__(x, y, 2, 20)

    def dibujar(self):
        return [
            ".-^-.",
            "|o o|",
            "\\___/"
        ]
