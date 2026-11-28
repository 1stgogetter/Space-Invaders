
from entidades.enemigo_bajo import EnemigoBajo
from entidades.enemigo_medio import EnemigoMedio
from entidades.enemigo_jefe import EnemigoJefe

from recursos.configuracion import (
    COLUMNAS_ENEMIGOS,
    SEPARACION_ENEMIGOS_X,
    SEPARACION_FILAS_ENEMIGOS,
    MARGEN_DESCENSO_ENEMIGOS
)


class FabricaEnemigos:

    @staticmethod
    def crear_formacion(ancho, nivel, alto):

        enemigos = []

        columnas = COLUMNAS_ENEMIGOS
        separacion_x = SEPARACION_ENEMIGOS_X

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
                EnemigoMedio(
                    x,
                    inicio_y + SEPARACION_FILAS_ENEMIGOS
                )
            )

        # Tercera fila: enemigos medios
        for columna in range(columnas):

            x = inicio_x + columna * separacion_x

            enemigos.append(
                EnemigoMedio(
                    x,
                    inicio_y + 2 * SEPARACION_FILAS_ENEMIGOS
                )
            )

        # Jefe que aparece a partir del nivel 2
        if nivel >= 2:

            y_jefe = min(
                inicio_y + 3 * SEPARACION_FILAS_ENEMIGOS,
                alto - MARGEN_DESCENSO_ENEMIGOS
            )

            enemigos.append(
                EnemigoJefe(
                    ancho // 2 - 4,
                    y_jefe
                )
            )

        return enemigos
