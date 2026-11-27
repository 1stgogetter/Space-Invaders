

class Escudo:

    def __init__(self, x, y):

        self.x = x
        self.y = y

        # Estructura inicial del escudo
        self.estructura = [
            "  ████  ",
            " ██████ ",
            "██    ██"
        ]

    def recibir_danio(self, x, y):

        # Calcular posicion dentro del escudo
        fila = y - self.y
        columna = x - self.x

        # Comprobar que el impacto esta dentro
        if not (0 <= fila < len(self.estructura)):
            return False

        if not (0 <= columna < len(self.estructura[fila])):
            return False

        # Comprobar si existe una parte del escudo
        if self.estructura[fila][columna] == " ":
            return False

        # Destruir la parte impactada
        linea = list(self.estructura[fila])
        linea[columna] = " "

        self.estructura[fila] = "".join(linea)

        return True

    def dibujar(self):

        return self.estructura

    def esta_destruido(self):

        return all(
            linea.strip() == ""
            for linea in self.estructura
        )
