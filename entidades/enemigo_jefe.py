
from entidades.enemigo import Enemigo


class EnemigoJefe(Enemigo):

    def __init__(self, x, y):
        super().__init__(x, y, 3, 50)

    def dibujar(self):
        return [
            " /MMM\\ ",
            "| O O |",
            "|  V  |",
            " \\___/ "
        ]
