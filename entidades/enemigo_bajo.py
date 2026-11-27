
from entidades.enemigo import Enemigo


class EnemigoBajo(Enemigo):

    def __init__(self, x, y):
        super().__init__(x, y, 1, 10)

    def dibujar(self):
        return [
            "\\_/",
            "/_\\"
        ]
