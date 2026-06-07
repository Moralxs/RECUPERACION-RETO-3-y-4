import pygame

#inicalizamos pygame con pygame.init
pygame.init()

#ponemos los pixeles de ancho y alto como constantes
#con las siguientes lineas aplicamos las constantes como parametro a la funcion set mode para que la pantalla aparezca con esos pixeles
ANCHO, ALTO = 1000, 650
pantalla = pygame.display.set_mode((ANCHO, ALTO))
pygame.display.set_caption("RoboTraining")

#con Clock hacemos que refresque la pantalla cuand nosotros queremos, lo ponemos en la variable reloj
reloj = pygame.time.Clock()
FPS = 60

#colores RGB prederteminados
BLANCO = (245, 245, 245)
NEGRO = (25, 25, 25)
AZUL = (60, 130, 255)
NARANJA = (255, 140, 40)
ROJO = (220, 60, 60)
VERDE = (60, 210, 100)
GRIS = (160, 160, 160)
GRIS_OSCURO = (90, 90, 90)
AMARILLO = (255, 210, 80)

#fuentes predeterminadas
fuente = pygame.font.SysFont("arial", 26)
fuente_grande = pygame.font.SysFont("arial", 46)

#variables prederteminadas para poder usarlas mãs adelante (pregunte a chatgpt y vi videos de youtube para poder implementar esto)
GRAVEDAD = 0.55
REBOTE = 0.72
FRICCION = 0.985

#hacemos el obejto del suelo con Rect para poder usarlo más adelante
suelo = pygame.Rect(0, ALTO - 50, ANCHO, 50)

#hacemos el objeto del jugador para usarlo más adelante
jugador = pygame.Rect(100, ALTO - 100, 55, 55)
vel_jugador_y = 0 
velocidad = 5
salto = -14 #ya que el eje cartesiano esta invertido en y, el salto es de 14 pixeles negativos (arriba)
en_suelo = False

#cargamos la imagen del robot y utilizamos convert alpha para que se ajuste al display y al refresco de este, lo escalamos con scale
try:
    imagen_jugador = pygame.image.load("jugador.png").convert_alpha()
    imagen_jugador = pygame.transform.scale(imagen_jugador, (jugador.width, jugador.height))
except:
    imagen_jugador = None

pelota_pos = None
pelota_vel = pygame.Vector2(0, 0)
radio_pelota = 12
pelota_activa = False

#constantes para su posterior uso
cargando = False
tiempo_carga = 0
carga_max = 100

puntuacion = 0
nivel_actual = 0
mensaje = ""

#diccionario con lo esencial para poder inicializar los niveles de forma ordenada y rapida
niveles = [
    {
        "nombre": "Nivel 1 - Tiro básico",
        "jugador": (100, ALTO - 100),
        "aro": pygame.Rect(750, 310, 85, 10),
        "tablero": pygame.Rect(835, 240, 12, 110),
        "obstaculos": []
    },
    {
        "nombre": "Nivel 2 - Pasillo estrecho",
        "jugador": (100, ALTO - 100),
        "aro": pygame.Rect(760, 260, 85, 10),
        "tablero": pygame.Rect(845, 190, 12, 110),
        "obstaculos": [
            pygame.Rect(400, 130, 25, 330),
            pygame.Rect(570, 260, 25, 330)
        ]
    },
    {
        "nombre": "Nivel 3 - Tiger Ball",
        "jugador": (80, ALTO - 100),
        "aro": pygame.Rect(780, 120, 85, 10),
        "tablero": pygame.Rect(865, 50, 12, 110),
        "obstaculos": [
            pygame.Rect(280, 500, 180, 20),
            pygame.Rect(470, 380, 25, 170),
            pygame.Rect(620, 250, 180, 20),
            pygame.Rect(300, 180, 160, 20)
        ]
    }
]


def cargar_nivel(indice):
    global pelota_pos, pelota_activa, pelota_vel
    global vel_jugador_y, tiempo_carga, cargando, mensaje

    nivel = niveles[indice]
    jugador.x, jugador.y = nivel["jugador"]

    pelota_pos = None
    pelota_vel = pygame.Vector2(0, 0)
    pelota_activa = False

    vel_jugador_y = 0
    tiempo_carga = 0
    cargando = False
    mensaje = nivel["nombre"]

#con esta funcion sacamos el centro de jugador para poder saber el origen del lanzamiento
def centro_jugador():
    return pygame.Vector2(jugador.centerx, jugador.centery)

#con mouse.get_pos() sabemos donde tenemos el puntero, con la funcion centro_jugador() sabemos el origen del lanzamiento por lo que la resta de los vectores es la direccion 
def direccion_disparo():
    raton = pygame.Vector2(pygame.mouse.get_pos())
    origen = centro_jugador()
    direccion = raton - origen

    if direccion.length() == 0:
        return pygame.Vector2(1, -1)

    return direccion.normalize()

#con esta funcion calculamos el la potencia y la devolvemos como pixeles
def potencia_disparo():
    porcentaje = min(tiempo_carga, carga_max) / carga_max
    return 11 + porcentaje * 19

#con la dirección y la potencia podemos calcular la velocidad del disparo 
def calcular_velocidad_disparo():
    return direccion_disparo() * potencia_disparo()

#para dibujar la parabola esperada he tenido que recurrir a la IA ya que mi intento no representaba bien la parabola real, se me iba muy por encima por lo que era imposible apuntar
#la gran diferencia frente a mi intento fue no añadir la graberdad al dibujar la parabola de manera adecuada
def dibujar_parabola():
    pos = centro_jugador()
    vel = calcular_velocidad_disparo()
    puntos = []

    for i in range(95):
        vel.y += GRAVEDAD
        vel.x *= FRICCION
        vel.y *= 0.999
        pos += vel

        if pos.y + radio_pelota >= suelo.top:
            break

        puntos.append((int(pos.x), int(pos.y)))

    for i, punto in enumerate(puntos):
        tamaño = max(2, int(6 - i * 0.04))
        pygame.draw.circle(pantalla, VERDE, punto, tamaño)

    if len(puntos) > 1:
        pygame.draw.lines(pantalla, VERDE, False, puntos, 2)

#tuve que ver un video para poder agregar el rebote, sabia que tenia que tener en cuenta el radio de la pelota 
def resolver_rebote_rect(rect):
    global pelota_pos, pelota_vel

    pelota_rect = pygame.Rect(
        pelota_pos.x - radio_pelota,
        pelota_pos.y - radio_pelota,
        radio_pelota * 2,
        radio_pelota * 2
    )

    if not pelota_rect.colliderect(rect):
        return
    #aqui miramos donde golpea la pelota con la resta entre las distancias de las posibles colisiones y sacamos el minimo para decidir
    dx_izq = abs(pelota_rect.right - rect.left)
    dx_der = abs(pelota_rect.left - rect.right)
    dy_arriba = abs(pelota_rect.bottom - rect.top)
    dy_abajo = abs(pelota_rect.top - rect.bottom)
    minimo = min(dx_izq, dx_der, dy_arriba, dy_abajo)
    #el rebote es negativo ya que la velocidad va a cambiar de direccion
    if minimo == dx_izq:
        pelota_pos.x = rect.left - radio_pelota
        pelota_vel.x *= -REBOTE
    elif minimo == dx_der:
        pelota_pos.x = rect.right + radio_pelota
        pelota_vel.x *= -REBOTE
    elif minimo == dy_arriba:
        pelota_pos.y = rect.top - radio_pelota
        pelota_vel.y *= -REBOTE
    else:
        pelota_pos.y = rect.bottom + radio_pelota
        pelota_vel.y *= -REBOTE

#con esta funcion calculamos el rebote por si sale de la pantalla y la puntuacion si toca el aro
def actualizar_pelota():
    global pelota_pos, pelota_vel, pelota_activa
    global puntuacion, nivel_actual, mensaje

    nivel = niveles[nivel_actual]

    pelota_vel.y += GRAVEDAD
    pelota_vel.x *= FRICCION
    pelota_vel.y *= 0.999
    pelota_pos += pelota_vel

    if pelota_pos.x - radio_pelota <= 0:
        pelota_pos.x = radio_pelota
        pelota_vel.x *= -REBOTE

    if pelota_pos.x + radio_pelota >= ANCHO:
        pelota_pos.x = ANCHO - radio_pelota
        pelota_vel.x *= -REBOTE

    if pelota_pos.y + radio_pelota >= suelo.top:
        pelota_pos.y = suelo.top - radio_pelota
        pelota_vel.y *= -REBOTE

        if abs(pelota_vel.y) < 2:
            pelota_vel.y = 0

    resolver_rebote_rect(nivel["tablero"])

    for obstaculo in nivel["obstaculos"]:
        resolver_rebote_rect(obstaculo)

    pelota_rect = pygame.Rect(
        pelota_pos.x - radio_pelota,
        pelota_pos.y - radio_pelota,
        radio_pelota * 2,
        radio_pelota * 2
    )

    aro = nivel["aro"]
    zona_punto = pygame.Rect(aro.x + 8, aro.y - 5, aro.width - 16, 20)

    if pelota_rect.colliderect(zona_punto) and pelota_vel.y > 0:
        puntuacion += 1
        mensaje = "¡Canasta! +1"

        nivel_actual = (nivel_actual + 1) % len(niveles)

        pelota_activa = False
        pelota_pos = None
        pelota_vel = pygame.Vector2(0, 0)

        jugador.x, jugador.y = niveles[nivel_actual]["jugador"]
        return

    if pelota_vel.length() < 0.25 and pelota_pos.y > ALTO - 90:
        pelota_activa = False

#esta funcion la utilizamos pra mover al personaje y para hacer las colisiones, no va del todo bien 
def mover_jugador_con_colisiones(vel_x):
    global vel_jugador_y, en_suelo

    nivel = niveles[nivel_actual]
    obstaculos = nivel["obstaculos"]

    jugador.x += vel_x

    for obstaculo in obstaculos:
        if jugador.colliderect(obstaculo):
            if vel_x > 0:
                jugador.right = obstaculo.left
            elif vel_x < 0:
                jugador.left = obstaculo.right

    jugador.left = max(jugador.left, 0)
    jugador.right = min(jugador.right, ANCHO)

    vel_jugador_y += GRAVEDAD
    jugador.y += vel_jugador_y
    en_suelo = False

    for obstaculo in obstaculos:
        if jugador.colliderect(obstaculo):
            if vel_jugador_y > 0:
                jugador.bottom = obstaculo.top
                vel_jugador_y = 0
                en_suelo = True
            elif vel_jugador_y < 0:
                jugador.top = obstaculo.bottom
                vel_jugador_y = 0

    if jugador.bottom >= suelo.top:
        jugador.bottom = suelo.top
        vel_jugador_y = 0
        en_suelo = True

#la canasta esta compuesta por un aro(puntuacion) y un tablero
def dibujar_canasta(nivel):
    aro = nivel["aro"]
    tablero = nivel["tablero"]

    pygame.draw.rect(pantalla, NEGRO, tablero)
    pygame.draw.rect(pantalla, ROJO, aro)

    for i in range(0, aro.width, 14):
        x = aro.x + i
        pygame.draw.line(
            pantalla,
            GRIS_OSCURO,
            (x, aro.bottom),
            (x + 8, aro.bottom + 35),
            2
        )

    pygame.draw.line(
        pantalla,
        GRIS_OSCURO,
        (aro.left, aro.bottom + 35),
        (aro.right, aro.bottom + 35),
        2
    )


def dibujar_jugador():
    if imagen_jugador:
        pantalla.blit(imagen_jugador, jugador)
    else:
        pygame.draw.rect(pantalla, AZUL, jugador)

#la pelota se dibula con circle y utilizamos el parametro transparente para cuando el jugador tenga la pelota
def dibujar_pelota(x, y, transparente=False):
    if transparente:
        superficie = pygame.Surface((radio_pelota * 2 + 4, radio_pelota * 2 + 4), pygame.SRCALPHA)
        pygame.draw.circle(
            superficie,
            (255, 140, 40, 120),
            (radio_pelota + 2, radio_pelota + 2),
            radio_pelota
        )
        pygame.draw.circle(
            superficie,
            (120, 70, 20, 130),
            (radio_pelota + 2, radio_pelota + 2),
            radio_pelota,
            2
        )
        pantalla.blit(superficie, (x - radio_pelota - 2, y - radio_pelota - 2))
    else:
        pygame.draw.circle(pantalla, NARANJA, (int(x), int(y)), radio_pelota)
        pygame.draw.circle(pantalla, NEGRO, (int(x), int(y)), radio_pelota, 2)

#para dibujar los obstaculos en el segundo nivel
def dibujar_obstaculos(nivel):
    for obstaculo in nivel["obstaculos"]:
        pygame.draw.rect(pantalla, GRIS_OSCURO, obstaculo)
        pygame.draw.rect(pantalla, NEGRO, obstaculo, 2)

#esta funcion renderiza el menu 
def dibujar_ui():
    texto_puntos = fuente.render(f"Puntuación: {puntuacion}", True, NEGRO)
    texto_nivel = fuente.render(niveles[nivel_actual]["nombre"], True, NEGRO)
    texto_controles = fuente.render(
        "A/D moverse | W saltar | Mantén ESPACIO | Ratón apunta | R reinicia",
        True,
        NEGRO
    )

    pantalla.blit(texto_puntos, (30, 25))
    pantalla.blit(texto_nivel, (30, 60))
    pantalla.blit(texto_controles, (30, ALTO - 35))

    if mensaje:
        texto_mensaje = fuente_grande.render(mensaje, True, ROJO)
        pantalla.blit(texto_mensaje, (ANCHO // 2 - texto_mensaje.get_width() // 2, 40))

    if cargando:
        porcentaje = min(tiempo_carga, carga_max) / carga_max

        pygame.draw.rect(pantalla, NEGRO, (30, 100, 230, 22), 2)
        pygame.draw.rect(pantalla, AMARILLO, (30, 100, int(230 * porcentaje), 22))

        texto = fuente.render("Fuerza", True, NEGRO)
        pantalla.blit(texto, (270, 95))


cargar_nivel(nivel_actual)
#aqui empieza el bucle del juego 
ejecutando = True

while ejecutando:
    reloj.tick(FPS)
    pantalla.fill(BLANCO)

    nivel = niveles[nivel_actual]
    #si se cierra el programa
    for evento in pygame.event.get():
        if evento.type == pygame.QUIT:
            ejecutando = False
        #KEYDOWN es cuando se presiona una tecla, por lo que cuando se presiona el espacio empieza a cargar
        if evento.type == pygame.KEYDOWN:
            if evento.key == pygame.K_SPACE and not pelota_activa:
                cargando = True
                tiempo_carga = 0
            #recargar el nivel con la letra r
            if evento.key == pygame.K_r:
                cargar_nivel(nivel_actual)
        #al soltar el espacio (KEYUP) se suelta la pelota
        if evento.type == pygame.KEYUP:
            if evento.key == pygame.K_SPACE and cargando and not pelota_activa:
                cargando = False
                pelota_activa = True
                pelota_pos = centro_jugador()
                pelota_vel = calcular_velocidad_disparo()

    teclas = pygame.key.get_pressed()

    vel_x = 0
    #letra a es izquierda por lo que la velocidad se resta en el eje x
    if teclas[pygame.K_a]:
        vel_x = -velocidad
    #la letra d es derecha por lo que la velocidad es positiva en el eje x
    if teclas[pygame.K_d]:
        vel_x = velocidad
    #la letra w es para saltar 
    if teclas[pygame.K_w] and en_suelo:
        vel_jugador_y = salto
        en_suelo = False

    mover_jugador_con_colisiones(vel_x)

    if cargando:
        tiempo_carga += 1

    if pelota_activa and pelota_pos:
        actualizar_pelota()

    pygame.draw.rect(pantalla, GRIS, suelo)
    pygame.draw.rect(pantalla, NEGRO, suelo, 2)

    dibujar_obstaculos(nivel)
    dibujar_canasta(nivel)

    if not pelota_activa:
        dibujar_parabola()

    dibujar_jugador()

    if pelota_activa and pelota_pos:
        dibujar_pelota(pelota_pos.x, pelota_pos.y, transparente=False)
    else: #si el jugador tiene la pelota (centro del jugador) la pelota es trasnparente
        dibujar_pelota(jugador.centerx, jugador.centery, transparente=True)

    dibujar_ui()

    pygame.display.flip()

pygame.quit()