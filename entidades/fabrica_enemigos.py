
from entidades.enemigo_bajo import EnemigoBajo
from entidades.enemigo_medio import EnemigoMedio
from entidades.enemigo_jefe import EnemigoJefe


class FabricaEnemigos:

    @staticmethod
    def crear_formacion(ancho, nivel):

        enemigos = []

        columnas = 6
        separacion_x = 9

        inicio_x = max(
            1,
            (ancho - (columnas * separacion_x)) // 2
        )

        inicio_y = 2

        # Primera fila: enemigos bajos
        for columna in range(columnas):

            x = inicio_x + columna * separacion_x

            enemigos.append(
                EnemigoBajo(x, inicio_y)
            )

        # Segunda fila: enemigos medios
        for columna in range(columnas):

            x = inicio_x + columna * separacion_x

            enemigos.append(
                EnemigoMedio(x, inicio_y + 5)
            )

        # Tercera fila: enemigos medios
        for columna in range(columnas):

            x = inicio_x + columna * separacion_x

            enemigos.append(
                EnemigoMedio(x, inicio_y + 10)
            )

        # Jefe que aparece a partir del nivel 2
        if nivel >= 2:

            enemigos.append(
                EnemigoJefe(
                    ancho // 2 - 4,
                    inicio_y + 15
                )
            )

        return enemigos
