
import time

from sistema.pantalla import Pantalla
from sistema.controlador import Controlador
from sistema.colisiones import Colisiones
from sistema.puntuacion import Puntuacion
from entidades.bomba import Bomba

from entidades.jugador import Jugador

from recursos.configuracion import (
    COLOR_JUGADOR,
    COLOR_MISIL,
    COLOR_BOMBA,
    COLOR_TEXTO,
    COLOR_ENEMIGO_BAJO,
    COLOR_ENEMIGO_MEDIO,
    COLOR_ENEMIGO_JEFE,
    COLOR_ESCUDO,
    N_INICIAL,
    INCREMENTO_N,
    N_MAXIMO,
    INTERVALO_DISPARO_ENEMIGO,
    INTERVALO_MISIL_JUGADOR,
    INTERVALO_FRAMES,
    INTERVALO_DISPARO_ENEMIGO_MINIMO,
    REDUCCION_INTERVALO_DISPARO
)

import random

from entidades.fabrica_enemigos import FabricaEnemigos

from entidades.enemigo_bajo import EnemigoBajo
from entidades.enemigo_medio import EnemigoMedio
from entidades.escudo import Escudo


MENU = "MENU"
JUGANDO = "JUGANDO"
DERROTA = "DERROTA"


class Juego:

    def __init__(self, ventana):

        self.ventana = ventana

        self.pantalla = Pantalla(ventana)
        self.controlador = Controlador(ventana)

        self.duracion_mensaje_nivel = 2.0

        self.puntuacion = Puntuacion()

        self.estado = MENU
        self.opcion_menu = 0
        self.puntos_finales = 0

        self.reiniciar_partida()

    def reiniciar_partida(self):

        self.ancho = self.pantalla.area_ancho
        self.alto = self.pantalla.area_alto

        self.jugador = Jugador(
            self.ancho // 2 - 2,
            self.alto - 4
        )

        self.puntuacion.reiniciar()
        self.nivel = 1
        self.ultimo_bono = 0
        self.bombas_disponibles = 2

        # Control del cambio de nivel
        ahora = time.monotonic()
        self.cambiando_nivel = False
        self.tiempo_inicio_nivel = ahora

        self.enemigos = FabricaEnemigos.crear_formacion(
            self.ancho,
            self.nivel,
            self.alto
        )

        # Crear los tres escudos y colocarlos en el area
        self.escudos = [
            Escudo(0, 0) for _ in range(3)
        ]

        self._reposicionar_escudos()

        self.direccion_enemigos = 1

        self.tiempo_movimiento_enemigos = ahora
        self.intervalo_enemigos = self._calcular_intervalo_enemigos(
            self.nivel
        )

        self.tiempo_disparo_enemigo = ahora
        self.intervalo_disparo_enemigo = INTERVALO_DISPARO_ENEMIGO

        self.tiempo_ultimo_misil = ahora
        self.intervalo_misil = INTERVALO_MISIL_JUGADOR

        # TODO(PDF): la bomba de la tecla B aún no está implementada
        self.tiempo_ultima_bomba = ahora
        self.intervalo_bomba = 3.0


        self.misiles = []
        self.bombas_enemigas = []
        self.bombas_jugador = []

        self.ejecutando = True

    def _calcular_intervalo_enemigos(self, nivel):

        # El enunciado exige zigzag a 1 seg/N, con N = 12 en el nivel 1
        n = min(
            N_MAXIMO,
            N_INICIAL + (nivel - 1) * INCREMENTO_N
        )

        return 1.0 / n

    def _reanclar_tiempos(self):

        ahora = time.monotonic()

        self.tiempo_movimiento_enemigos = ahora
        self.tiempo_disparo_enemigo = ahora
        self.tiempo_ultimo_misil = ahora
        self.tiempo_ultima_bomba = ahora

    def _mostrar_mensaje_tamano(self):

        self.pantalla.limpiar()

        self.pantalla.dibujar_texto(
            2,
            2,
            "Terminal demasiado pequeña."
        )

        self.pantalla.dibujar_texto(
            3,
            2,
            "Se necesitan al menos 70x25."
        )

        self.pantalla.actualizar()

    def _procesar_tamano_invalido(self):

        self._mostrar_mensaje_tamano()

        tecla = self.controlador.leer_tecla_cruda()

        if tecla in (ord("q"), ord("Q")):
            self.ejecutando = False

        time.sleep(INTERVALO_FRAMES)

    def _dibujar_opcion(self, fila, texto, seleccionada):

        prefijo = "> " if seleccionada else "  "

        color = COLOR_JUGADOR if seleccionada else COLOR_TEXTO

        self.pantalla.dibujar_texto_centrado(
            fila,
            prefijo + texto,
            color
        )

    def dibujar_menu(self):

        self.pantalla.limpiar()

        self.pantalla.dibujar_texto_centrado(
            4,
            "SPACE INVADERS",
            COLOR_JUGADOR
        )

        self.pantalla.dibujar_texto_centrado(
            7,
            "MENU PRINCIPAL"
        )

        self._dibujar_opcion(
            10,
            "Iniciar partida",
            self.opcion_menu == 0
        )

        self._dibujar_opcion(
            11,
            "Salir",
            self.opcion_menu == 1
        )

        self.pantalla.dibujar_texto_centrado(
            14,
            "W/S o FLECHAS: SELECCIONAR   ENTER: CONFIRMAR   Q: SALIR"
        )

        self.pantalla.actualizar()

    def procesar_menu(self):

        accion = self.controlador.leer_tecla()

        if accion == "ARRIBA":

            self.opcion_menu = 0

        elif accion == "ABAJO":

            self.opcion_menu = 1

        elif accion == "CONFIRMAR" or accion == "DISPARAR":

            if self.opcion_menu == 0:
                self.reiniciar_partida()
                self.controlador.vaciar_teclas()
                self.estado = JUGANDO

            else:
                self.ejecutando = False

        elif accion == "SALIR":
            self.ejecutando = False

    def dibujar_derrota(self):

        self.pantalla.limpiar()

        self.pantalla.dibujar_texto_centrado(
            6,
            "DERROTA",
            COLOR_ENEMIGO_JEFE
        )

        self.pantalla.dibujar_texto_centrado(
            9,
            f"PUNTAJE TOTAL: {self.puntos_finales:06d}",
            COLOR_JUGADOR
        )

        self.pantalla.dibujar_texto_centrado(
            12,
            "Presiona cualquier tecla para volver al menu"
        )

        self.pantalla.actualizar()

    def procesar_derrota(self):

        if self.controlador.leer_tecla_cruda() != -1:

            self.opcion_menu = 0
            self.controlador.vaciar_teclas()
            self.estado = MENU

    def adaptar_redimension(self, ancho_anterior):

        # Recentrar la formacion conservando la fila de cada enemigo
        desplazamiento_x = (
            self.ancho - ancho_anterior
        ) // 2

        for enemigo in self.enemigos:
            enemigo.mover(
                desplazamiento_x,
                0,
                self.ancho,
                self.alto
            )

        self._reposicionar_escudos()
        self._reanclar_jugador()

    def _reposicionar_escudos(self):

        separacion = self.ancho // 4

        for i, escudo in enumerate(self.escudos):

            ancho_escudo = max(
                len(linea) for linea in escudo.estructura
            )

            posicion_x = (
                separacion * (i + 1) - ancho_escudo // 2
            )

            escudo.x = max(
                0,
                min(posicion_x, self.ancho - ancho_escudo)
            )

            escudo.y = max(0, self.alto - 12)

    def _reanclar_jugador(self):

        posicion_inferior = max(0, self.alto - 4)

        self.jugador.mover(
            0,
            posicion_inferior - self.jugador.y,
            self.ancho,
            self.alto
        )

    def procesar_teclas(self):

        accion = self.controlador.leer_tecla()

        movimientos = {
            "IZQUIERDA": lambda: self.jugador.mover(
                -3, 0, self.ancho, self.alto
            ),
            "DERECHA": lambda: self.jugador.mover(
                3, 0, self.ancho, self.alto
            ),
        }

        if accion in movimientos:
            movimientos[accion]()
            return

        elif accion == "DISPARAR":

            ahora = time.monotonic()

            if ahora - self.tiempo_ultimo_misil >= self.intervalo_misil:

                self.misiles.append(
                    self.jugador.disparar()
                )

                self.tiempo_ultimo_misil = ahora

        elif accion == "BOMBA":
            ahora = time.monotonic()

            if self.bombas_disponibles > 0:
                if ahora - self.tiempo_ultima_bomba >= self.intervalo_bomba:

                    self.bombas_jugador.append(
                        self.jugador.lanzar_bomba()
                    )

                    self.bombas_disponibles -= 1
                    self.tiempo_ultima_bomba = ahora

        elif accion == "SALIR":

            self.ejecutando = False

    def actualizar_proyectiles(self):

        # Mover misiles hacia arriba
        for misil in self.misiles:
            misil.mover()

        # Eliminar misiles fuera de pantalla
        self.misiles = [
            misil for misil in self.misiles
            if misil.esta_en_pantalla(self.alto)
            and 0 <= misil.x < self.ancho
        ]

        # Mover bombas hacia abajo
        for bomba in self.bombas_enemigas:
            bomba.mover()

        self.bombas_enemigas = [
            bomba for bomba in self.bombas_enemigas
            if bomba.esta_en_pantalla(self.alto)
            and 0 <= bomba.x < self.ancho
        ]

        # Mover bombas del jugador
        for bomba in self.bombas_jugador:
            bomba.mover()

        # Eliminar bombas fuera de pantalla
        self.bombas_jugador = [
            bomba for bomba in self.bombas_jugador
            if bomba.esta_en_pantalla(self.alto)
            and 0 <= bomba.x < self.ancho
        ]

    def dibujar(self):

        self.pantalla.limpiar()

        self.pantalla.dibujar_marco(
            self.puntuacion.puntos,
            self.nivel,
            self.jugador.vidas
        )


        for enemigo in self.enemigos:

            if isinstance(enemigo, EnemigoBajo):
                color = COLOR_ENEMIGO_BAJO

            elif isinstance(enemigo, EnemigoMedio):
                color = COLOR_ENEMIGO_MEDIO

            else:
                color = COLOR_ENEMIGO_JEFE

            self.pantalla.dibujar_sprite(
                enemigo.x,
                enemigo.y,
                enemigo.dibujar(),
                color
            )

        # Dibujar escudos
        for escudo in self.escudos:

            if not escudo.esta_destruido():

                self.pantalla.dibujar_sprite(
                    escudo.x,
                    escudo.y,
                    escudo.dibujar(),
                    COLOR_ESCUDO
                )

        # Dibujar jugador
        self.pantalla.dibujar_sprite(
            self.jugador.x,
            self.jugador.y,
            self.jugador.dibujar(),
            COLOR_JUGADOR
        )

        # Dibujar misiles
        for misil in self.misiles:

            self.pantalla.dibujar_sprite(
                misil.x,
                misil.y,
                [misil.dibujar()],
                COLOR_MISIL
            )

        # Dibujar bombas
        for bomba in self.bombas_enemigas:

            self.pantalla.dibujar_sprite(
                bomba.x,
                bomba.y,
                [bomba.dibujar()],
                COLOR_BOMBA
            )

        # Dibujar bombas del jugador
        for bomba in self.bombas_jugador:

            self.pantalla.dibujar_sprite(
                bomba.x,
                bomba.y,
                [bomba.dibujar()],
                COLOR_BOMBA
            )

        self.pantalla.actualizar()

    def ejecutar(self):

        # Esperar a que la terminal tenga un tamano valido
        while not self.pantalla.pantalla_valida():

            self.pantalla.actualizar_dimensiones()
            self._procesar_tamano_invalido()

            if not self.ejecutando:
                return

        while self.ejecutando:

            inicio = time.monotonic()

            # Actualizar dimensiones de la terminal
            self.pantalla.actualizar_dimensiones()

            # Pausar la partida si la terminal dejo de ser valida
            if not self.pantalla.pantalla_valida():

                self._procesar_tamano_invalido()
                self._reanclar_tiempos()
                continue

            # Actualizar dimensiones del area de juego
            ancho_anterior = self.ancho
            alto_anterior = self.alto

            self.ancho = self.pantalla.area_ancho
            self.alto = self.pantalla.area_alto

            if self.estado == MENU:

                self.procesar_menu()

                if self.estado == MENU:
                    self.dibujar_menu()

            elif self.estado == DERROTA:

                self.procesar_derrota()

                if self.estado == DERROTA:
                    self.dibujar_derrota()

            else:

                if (
                    self.ancho != ancho_anterior
                    or self.alto != alto_anterior
                ):
                    self.adaptar_redimension(ancho_anterior)

                if self.cambiando_nivel:

                    ahora = time.monotonic()

                    # Comprobar si termino el mensaje
                    if ahora - self.tiempo_inicio_nivel >= self.duracion_mensaje_nivel:

                        self.preparar_nuevo_nivel()

                        self.cambiando_nivel = False

                    else:

                        self.dibujar_mensaje_nivel()

                else:

                    self.procesar_teclas()

                    self.actualizar_enemigos()

                    self.disparar_enemigos()

                    self.actualizar_proyectiles()

                    self.detectar_colisiones()

                    # Comprobar si todos los enemigos fueron derrotados
                    if not self.enemigos:

                        self.iniciar_siguiente_nivel()

                        self.dibujar_mensaje_nivel()

                    else:

                        self.dibujar()

                if self.jugador.vidas <= 0:

                    self.puntos_finales = self.puntuacion.puntos
                    self.estado = DERROTA
                    self.controlador.vaciar_teclas()

            transcurrido = time.monotonic() - inicio

            espera = max(
                0,
                INTERVALO_FRAMES - transcurrido
            )

            time.sleep(espera)


    def iniciar_siguiente_nivel(self):

        # Bonificacion por la oleada que se acaba de completar
        nivel_completado = self.nivel
        self.ultimo_bono = self.puntuacion.sumar_oleada(
            nivel_completado
        )

        # Aumentar el nivel
        self.nivel += 1

        # Activar la pantalla de transicion
        self.cambiando_nivel = True
        self.tiempo_inicio_nivel = time.monotonic()

        # El zigzag acelera segun 1 seg/N (N crece con el nivel)
        self.intervalo_enemigos = self._calcular_intervalo_enemigos(
            self.nivel
        )

        self.intervalo_disparo_enemigo = max(
            INTERVALO_DISPARO_ENEMIGO_MINIMO,
            INTERVALO_DISPARO_ENEMIGO
            - (self.nivel - 1) * REDUCCION_INTERVALO_DISPARO
        )

    def preparar_nuevo_nivel(self):

        # Crear una nueva formacion de enemigos
        self.enemigos = FabricaEnemigos.crear_formacion(
            self.ancho,
            self.nivel,
            self.alto
        )

        # Reiniciar direccion del movimiento
        self.direccion_enemigos = 1

        # Eliminar proyectiles de la oleada anterior
        self.misiles.clear()
        self.bombas_enemigas.clear()
        self.bombas_jugador.clear()

        # Reiniciar tiempos de movimiento y disparo
        ahora = time.monotonic()

        self.tiempo_movimiento_enemigos = ahora
        self.tiempo_disparo_enemigo = ahora

        # Reiniciar bombas disponibles
        self.bombas_disponibles = 2

    def dibujar_mensaje_nivel(self):

        self.pantalla.limpiar()

        self.pantalla.dibujar_marco(
            self.puntuacion.puntos,
            self.nivel,
            self.jugador.vidas
        )

        posicion_y = (
            self.pantalla.area_y + self.alto // 2
        )

        self.pantalla.dibujar_texto_centrado(
            posicion_y,
            f"¡NIVEL {self.nivel}!",
            COLOR_JUGADOR
        )

        self.pantalla.dibujar_texto_centrado(
            posicion_y + 2,
            f"BONO POR OLEADA: +{self.ultimo_bono}",
            COLOR_ESCUDO
        )

        self.pantalla.actualizar()


    
    def actualizar_enemigos(self):

        ahora = time.monotonic()
        pasos = 0

        # Acumular el tiempo para respetar 1 seg/N aunque el frame sea mayor
        while (
            ahora - self.tiempo_movimiento_enemigos
            >= self.intervalo_enemigos
            and pasos < 4
        ):

            self.tiempo_movimiento_enemigos += self.intervalo_enemigos
            pasos += 1

            # Comprobar si algún enemigo alcanzó un extremo
            cambiar_direccion = False

            for enemigo in self.enemigos:

                ancho_sprite = max(
                    len(linea) for linea in enemigo.dibujar()
                )

                if self.direccion_enemigos > 0:
                    if enemigo.x + ancho_sprite >= self.ancho - 1:
                        cambiar_direccion = True

                else:
                    if enemigo.x <= 0:
                        cambiar_direccion = True

            # Cambiar dirección y bajar una posición
            if cambiar_direccion:

                self.direccion_enemigos *= -1

                for enemigo in self.enemigos:
                    enemigo.mover(
                        0, 1,
                        self.ancho,
                        self.alto
                    )

            else:

                for enemigo in self.enemigos:
                    enemigo.mover(
                        self.direccion_enemigos,
                        0,
                        self.ancho,
                        self.alto
                    )


    def disparar_enemigos(self):

        ahora = time.monotonic()
        disparos = 0

        while (
            ahora - self.tiempo_disparo_enemigo
            >= self.intervalo_disparo_enemigo
            and disparos < 2
        ):

            self.tiempo_disparo_enemigo += self.intervalo_disparo_enemigo
            disparos += 1

            if not self.enemigos:
                return

            # Seleccionar un enemigo aleatorio
            enemigo = random.choice(self.enemigos)

            self.bombas_enemigas.append(
                enemigo.disparar()
            )

    
    def detectar_colisiones(self):

        # Detectar impactos de misiles
        (
            self.misiles,
            self.enemigos,
            puntos_obtenidos
        ) = Colisiones.detectar_misiles(
            self.misiles,
            self.enemigos,
            self.escudos
        )

        # Actualizar puntuacion
        self.puntuacion.sumar(puntos_obtenidos)

        # Detectar impactos de las bombas del jugador
        (
            self.bombas_jugador,
            self.enemigos,
            puntos_bomba
        ) = Colisiones.detectar_bombas_jugador(
            self.bombas_jugador,
            self.enemigos,
            self.escudos
        )

        # Sumar puntos obtenidos
        self.puntuacion.sumar(puntos_bomba)

        # Detectar impactos de bombas enemigas
        self.bombas_enemigas = Colisiones.detectar_bombas(
            self.bombas_enemigas,
            self.jugador,
            self.escudos
        )

        