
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
