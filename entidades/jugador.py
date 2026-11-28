
from entidades.nave import Nave
from entidades.misil import Misil
from entidades.bomba import Bomba

from recursos.configuracion import VIDAS_INICIALES


class Jugador(Nave):

    ANCHO = 5

    def __init__(self, x, y):
        super().__init__(x, y, VIDAS_INICIALES)

    
    def mover(self, dx, dy, ancho, alto):

        # Calcular nueva posicion horizontal
        nueva_x = self.x + dx

        nueva_x = max(
            0,
            min(nueva_x, ancho - self.ANCHO)
        )

        # Calcular nueva posicion vertical
        nueva_y = self.y + dy

        alto_sprite = len(self.dibujar())

        nueva_y = max(
            0,
            min(nueva_y, alto - alto_sprite)
        )

        # Actualizar ambas posiciones
        self._establecer_posicion(
            nueva_x,
            nueva_y
        )

    def disparar(self):
        # El misil aparece encima de la nave
        return Misil(
            self.x + 2,
            self.y - 1
        )

    def lanzar_bomba(self):
        # La bomba aparece debajo de la nave
        return Bomba(
            self.x + 2,
            self.y + 2,
            -1
        )

    def dibujar(self):
        return [
            "  A  ",
            " /|\\ ",
            "/___\\"
        ]

