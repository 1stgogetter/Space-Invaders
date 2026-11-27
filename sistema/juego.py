
import time

from sistema.pantalla import Pantalla
from sistema.controlador import Controlador
from sistema.colisiones import Colisiones
from sistema.puntuacion import Puntuacion

from entidades.jugador import Jugador

from recursos.configuracion import (
    COLOR_JUGADOR,
    COLOR_MISIL,
    COLOR_BOMBA
)

import random

from entidades.fabrica_enemigos import FabricaEnemigos

from recursos.configuracion import (
    COLOR_ENEMIGO_BAJO,
    COLOR_ENEMIGO_MEDIO,
    COLOR_ENEMIGO_JEFE,
    COLOR_ESCUDO
)

from entidades.enemigo_bajo import EnemigoBajo
from entidades.enemigo_medio import EnemigoMedio
from entidades.escudo import Escudo

class Juego:

    def __init__(self, ventana):

        self.ventana = ventana

        self.pantalla = Pantalla(ventana)
        self.controlador = Controlador(ventana)

        self.ancho = self.pantalla.area_ancho
        self.alto = self.pantalla.area_alto

        self.jugador = Jugador(
            self.ancho // 2 - 2,
            self.alto - 4
        )

        self.puntuacion = Puntuacion()
        self.nivel = 1
        self.ultimo_bono = 0

        # Control del cambio de nivel
        self.cambiando_nivel = False
        self.tiempo_inicio_nivel = 0
        self.duracion_mensaje_nivel = 2.0

        self.enemigos = FabricaEnemigos.crear_formacion(
            self.ancho,
            self.nivel
        )

        # Crear los tres escudos
        self.escudos = []

        ancho_escudo = 8

        separacion = self.ancho // 4

        posicion_y_escudos = self.alto - 12

        for i in range(3):

            posicion_x = (
                separacion * (i + 1)
                - ancho_escudo // 2
            )

            self.escudos.append(
                Escudo(
                    posicion_x,
                    posicion_y_escudos
                )
            )

        self.direccion_enemigos = 1

        self.tiempo_movimiento_enemigos = 0
        self.intervalo_enemigos = 0.8

        self.tiempo_disparo_enemigo = 0
        self.intervalo_disparo_enemigo = 1.5

        self.tiempo_ultimo_misil = 0
        self.intervalo_misil = 0.35

        self.tiempo_ultima_bomba = 0
        self.intervalo_bomba = 3.0


        self.misiles = []
        self.bombas_enemigas = []

        self.ejecutando = True

    def procesar_teclas(self):

        accion = self.controlador.leer_tecla()

        movimientos = {
            "IZQUIERDA": lambda: self.jugador.mover(
                -2, 0, self.ancho, self.alto
            ),
            "DERECHA": lambda: self.jugador.mover(
                2, 0, self.ancho, self.alto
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
            pass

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
        ]

        # Mover bombas hacia abajo
        for bomba in self.bombas_enemigas:
            bomba.mover()

        self.bombas_enemigas = [
            bomba for bomba in self.bombas_enemigas
            if bomba.esta_en_pantalla(self.alto)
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

        self.pantalla.actualizar()

    def ejecutar(self):

        if not self.pantalla.pantalla_valida():

            self.pantalla.limpiar()

            self.pantalla.dibujar_texto(
                2,
                2,
                "Terminal demasiado pequena."
            )

            self.pantalla.dibujar_texto(
                4,
                2,
                "Se necesitan al menos 70x25."
            )

            self.pantalla.actualizar()
            self.ventana.getch()

            return

        while self.ejecutando:

            inicio = time.monotonic()


            # Actualizar dimensiones de la terminal
            self.pantalla.actualizar_dimensiones()

            # Actualizar dimensiones del area de juego
            self.ancho = self.pantalla.area_ancho
            self.alto = self.pantalla.area_alto

            # Calcular la posicion ideal del jugador
            posicion_inferior = self.alto - 4

            # Ajustar la posicion del jugador
            self.jugador.mover(
                0,
                posicion_inferior - self.jugador.y,
                self.ancho,
                self.alto
            )

            # Adaptar la posicion de los escudos
            separacion = self.ancho // 4

            for i, escudo in enumerate(self.escudos):

                escudo.x = (
                    separacion * (i + 1) - 4
                )

                escudo.y = self.alto - 12


            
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
                self.ejecutando = False

            transcurrido = time.monotonic() - inicio

            espera = max(
                0,
                0.05 - transcurrido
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

        # Aumentar progresivamente la dificultad
        self.intervalo_enemigos = max(
            0.25,
            0.8 - (self.nivel - 1) * 0.08
        )

        self.intervalo_disparo_enemigo = max(
            0.45,
            1.5 - (self.nivel - 1) * 0.12
        )

    def preparar_nuevo_nivel(self):

        # Crear una nueva formacion de enemigos
        self.enemigos = FabricaEnemigos.crear_formacion(
            self.ancho,
            self.nivel
        )

        # Reiniciar direccion del movimiento
        self.direccion_enemigos = 1

        # Eliminar proyectiles de la oleada anterior
        self.misiles.clear()
        self.bombas_enemigas.clear()

        # Reiniciar tiempos de movimiento y disparo
        ahora = time.monotonic()

        self.tiempo_movimiento_enemigos = ahora
        self.tiempo_disparo_enemigo = ahora

    def dibujar_mensaje_nivel(self):

        self.pantalla.limpiar()

        self.pantalla.dibujar_marco(
            self.puntuacion.puntos,
            self.nivel,
            self.jugador.vidas
        )

        mensaje = f"¡NIVEL {self.nivel}!"

        posicion_x = (
            self.pantalla.ancho - len(mensaje)
        ) // 2

        posicion_y = (
            self.pantalla.area_y + self.alto // 2
        )

        self.pantalla.dibujar_texto(
            posicion_y,
            posicion_x,
            mensaje,
            COLOR_JUGADOR
        )

        mensaje_bono = f"BONO POR OLEADA: +{self.ultimo_bono}"

        posicion_bono_x = (
            self.pantalla.ancho - len(mensaje_bono)
        ) // 2

        self.pantalla.dibujar_texto(
            posicion_y + 2,
            posicion_bono_x,
            mensaje_bono,
            COLOR_ESCUDO
        )

        self.pantalla.actualizar()


    
    def actualizar_enemigos(self):

        ahora = time.monotonic()

        if ahora - self.tiempo_movimiento_enemigos < self.intervalo_enemigos:
            return

        self.tiempo_movimiento_enemigos = ahora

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

        if ahora - self.tiempo_disparo_enemigo < self.intervalo_disparo_enemigo:
            return

        self.tiempo_disparo_enemigo = ahora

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

        # Detectar impactos de bombas enemigas
        self.bombas_enemigas = Colisiones.detectar_bombas(
            self.bombas_enemigas,
            self.jugador,
            self.escudos
        )