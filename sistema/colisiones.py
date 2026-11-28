from entidades.bomba import Bomba
class Colisiones:

    @staticmethod
    def detectar_misiles(misiles, enemigos, escudos):

        misiles_restantes = []
        puntos_obtenidos = 0

        for misil in misiles:

            impacto = False

            # Comprobar colisiones contra enemigos
            for enemigo in enemigos:

                if not enemigo.esta_viva():
                    continue

                sprite = enemigo.dibujar()

                for fila, linea in enumerate(sprite):

                    if enemigo.y + fila == misil.y:

                        if enemigo.x <= misil.x < enemigo.x + len(linea):

                            if linea[misil.x - enemigo.x] != " ":

                                enemigo.recibir_danio()
                                impacto = True

                                if not enemigo.esta_viva():
                                    puntos_obtenidos += enemigo.puntos

                                break

                if impacto:
                    break

            # Si no golpeó a un enemigo, comprobar escudos
            if not impacto:

                for escudo in escudos:

                    if escudo.recibir_danio(misil.x, misil.y):
                        impacto = True
                        break

            # Conservar únicamente misiles que no impactaron
            if not impacto:
                misiles_restantes.append(misil)

        # Conservar únicamente enemigos vivos
        enemigos_vivos = [
            enemigo for enemigo in enemigos
            if enemigo.esta_viva()
        ]

        return misiles_restantes, enemigos_vivos, puntos_obtenidos

    @staticmethod
    def detectar_bombas(bombas, jugador, escudos):

        bombas_restantes = []

        for bomba in bombas:

            impacto = False

            # Comprobar colisiones contra escudos
            for escudo in escudos:

                if escudo.recibir_danio(bomba.x, bomba.y):
                    impacto = True
                    break

            # Si no golpeó un escudo, comprobar al jugador
            if not impacto:

                for fila, linea in enumerate(jugador.dibujar()):

                    if jugador.y + fila == bomba.y:

                        if jugador.x <= bomba.x < jugador.x + len(linea):

                            if linea[bomba.x - jugador.x] != " ":

                                jugador.recibir_danio()
                                impacto = True
                                break

            if not impacto:
                bombas_restantes.append(bomba)

        return bombas_restantes

    @staticmethod
    def detectar_bombas_jugador(bombas, enemigos, escudos):

        bombas_restantes = []
        puntos_obtenidos = 0

        for bomba in bombas:

            impacto = False

            # Comprobar colisiones contra enemigos
            for enemigo in enemigos:

                if not enemigo.esta_viva():
                    continue

                sprite = enemigo.dibujar()

                for fila, linea in enumerate(sprite):

                    if enemigo.y + fila == bomba.y:

                        if enemigo.x <= bomba.x < enemigo.x + len(linea):

                            if linea[bomba.x - enemigo.x] != " ":

                                enemigo.recibir_danio()
                                impacto = True

                                if not enemigo.esta_viva():
                                    puntos_obtenidos += enemigo.puntos

                                break

                    if impacto:
                        break

                if impacto:
                    break

            # Comprobar colisiones contra escudos
            if not impacto:

                for escudo in escudos:

                    if escudo.recibir_danio(bomba.x, bomba.y):
                        impacto = True
                        break

            if not impacto:
                bombas_restantes.append(bomba)

        enemigos_vivos = [
            enemigo for enemigo in enemigos
            if enemigo.esta_viva()
        ]

        return bombas_restantes, enemigos_vivos, puntos_obtenidos


    @staticmethod
    def detectar_bombas_jugador(bombas, enemigos, escudos):

        bombas_restantes = []
        puntos_obtenidos = 0

        for bomba in bombas:

            impacto = False

            # Comprobar impacto directo contra enemigos
            for enemigo in enemigos:

                if not enemigo.esta_viva():
                    continue

                sprite = enemigo.dibujar()

                for fila, linea in enumerate(sprite):
                    for columna, caracter in enumerate(linea):

                        if caracter == " ":
                            continue

                        if (enemigo.x + columna == bomba.x and
                            enemigo.y + fila == bomba.y):

                            impacto = True
                            break

                    if impacto:
                        break

                if impacto:
                    break

            # Comprobar impacto contra escudos
            if not impacto:
                for escudo in escudos:

                    if escudo.recibir_danio(bomba.x, bomba.y):
                        impacto = True
                        break

            if impacto:

                # ¡EXPLOSIÓN!
                for enemigo in enemigos:

                    if not enemigo.esta_viva():
                        continue

                    sprite = enemigo.dibujar()
                    enemigo_alcanzado = False

                    # Comprobar si alguna parte del enemigo
                    # está dentro del radio de explosión
                    for fila, linea in enumerate(sprite):

                        for columna, caracter in enumerate(linea):

                            if caracter == " ":
                                continue

                            distancia_x = (enemigo.x + columna) - bomba.x
                            distancia_y = (enemigo.y + fila) - bomba.y

                            distancia = (distancia_x ** 2 + distancia_y ** 2) ** 0.5

                            if distancia <= Bomba.RADIO_EXPLOSION:
                                enemigo_alcanzado = True
                                break

                        if enemigo_alcanzado:
                            break

                    # Aplicar daño una sola vez por enemigo
                    if enemigo_alcanzado:

                        enemigo.recibir_danio(
                            Bomba.DANIO_EXPLOSION
                        )

                        if not enemigo.esta_viva():
                            puntos_obtenidos += enemigo.puntos

            else:
                # Si no impactó, continúa viajando
                bombas_restantes.append(bomba)

        enemigos_vivos = [
            enemigo for enemigo in enemigos
            if enemigo.esta_viva()
        ]

        return bombas_restantes, enemigos_vivos, puntos_obtenidos