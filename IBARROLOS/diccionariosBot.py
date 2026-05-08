# Diccionarios y funciones para el bot

respuestasMagicas = [
                    "Sí, definitivamente.",
                    "No cuentes con ello.",
                    "Es probable.",
                    "Mejor no te lo digo ahora.",
                    "Las perspectivas son buenas.",
                    "No puedo predecirlo ahora.",
                    "Sí, pero no te emociones demasiado.",
                    "No lo creo.",
                    "Es posible, pero poco probable.",
                    "¡Claro que sí!",
                    "No estoy seguro, intenta de nuevo más tarde.",
                    "Las señales apuntan a que sí.",
                    "No lo veo en mi cristal mágico.",
                    "Puedes confiar en ello.",
                    "No te puedo responder en este momento.",
                    "Concentrate y pregunta de nuevo.",
                    "No te fíes mucho de eso.",
                    "Todo apunta a que no.",
                    "Sí, sin lugar a dudas.",
                    "No lo dudes."
                    ]

pensamientoMagico = [
                        "Déjame reflexionar sobre eso...",
                        "Voy a considerarlo...",
                        "Hmm, interesante, déjame pensar...",
                        "Necesito meditar un momento...",
                        "Estoy analizando la situación...",
                        "Esa pregunta merece una pausa para reflexionar...",
                        "Dame un momento para ponderarlo...",
                        "Estoy evaluando la mejor respuesta...",
                        "Hmm, requiere un momento de reflexión...",
                        "Estoy sopesando las opciones...",
                        "Requiero un momento para deliberar...",
                        "Estoy en proceso de contemplación...",
                        "Hmm, eso me hace reflexionar...",
                        "Dame un instante para considerarlo...",
                        "Necesito un momento para formular una respuesta adecuada..."
                    ]

rangosBajosEx = (
    "El torneo de rangos bajos, es un torneo en formato 5v5, donde los participantes pueden tener un rango máximo de Oro 3, y un mínimo de Hierro 1.",
    "Toda la información para inscribirse, su reglamento, etc. Lo encuentras en el apartado inferior que tiene como nombre 'Rangos Bajos'. En ese mismo tienes",
    "el reglamento, inscripciones, registro, canal de dudas. Etc. Lee el canal de <#1233605201693511682> y <#1209609107301081109> para obtener toda la información necesaria[.](https://cdn.discordapp.com/attachments/1238789720297963520/1252859270064635955/image.png?ex=6673bf9e&is=66726e1e&hm=ef984c4fe2f24cf76ff41112d3e9c1e7642bd783056ad834d7599c9a269a43a9&)",

    "El torneo se basa en: Se arman los equipos, se les da un rival. Pactan una fecha y cuentan con 1 semana para su enfrentamiento, el mismo consiste en 3 partidas, ganador en Bo3."
)

dosVsDosMixto = (
    "El torneo de 2v2 Mixto, es un torneo en formato 2v2, donde los participantes pueden ser de cualquier rango. Siempre y cuando el duo sea un chico con una chica...",
    "Toda la información para inscribirse, su reglamento, etc. Lo encuentras en el apartado inferior que tiene como nombre '2v2 Mixto'. En ese mismo tienes",
    "el reglamento, inscripciones, registro, canal de dudas. Etc. Lee el canal de <#1250888918816133221> para obtener toda la información necesaria[.](https://cdn.discordapp.com/attachments/1238789720297963520/1252859771930017854/image.png?ex=6673c016&is=66726e96&hm=9f24de25a03bd04c347726a559303a6576d253aef1201fa2fcf55a4912e6afab&)"
)

rangosbajos2v2 = (
    "El torneo de 2v2 Rangos Bajos, es un torneo en formato 2v2, donde los participantes pueden tener un rango máximo de Oro 3, y un mínimo de Hierro 1.",
    "Toda la información para inscribirse, su reglamento, etc. Lo encuentras en el apartado inferior que tiene como nombre '2v2 Rangos Bajos'. En ese mismo tienes",
    "el reglamento, inscripciones, registro, canal de dudas. Etc. Lee el canal de <#1267536000008323164> para obtener toda la información necesaria[.](https://cdn.discordapp.com/attachments/1123777566659063858/1267609776901328988/image.png?ex=66a96919&is=66a81799&hm=ce00635e7cbd0785f903608cfeb98bb3072d7fa95bf152870261973c5f6a8d2a&)"
)

modificaciondecanal = (
    """Hola! Para modificar este canal como tu sala, puedes hacer lo siguiente:
    - Click derecho al canal y "Editar Canal", seguido puedes hacer lo que desees con el.
    Por ejemplo, hacer el canal privado para que no entre mas gente de la que quieres, crear un límite de usuarios, añadir a ciertas personas para que jueguen contigo, etc.
    
    **SE SUGIERE ALTAMENTE QUE COLOQUES EL NOMBRE DEL JUEGO QUE JUGARÁS EN LA SALA PARA QUE LA GENTE SEPA QUE ESTÁS JUGANDO**"""
)

# Luego, puedes unir las cadenas de texto con el método join
rangosBajos = ' '.join(rangosBajosEx)
dosVsDosMixto = ' '.join(dosVsDosMixto)

DATOS_TORNEO = {
    51: ['joel.r.b.r', 'Midsteam5786', 'yanzellito', 'rx_1943', 'k4i.rat'],
    52: ['kaledbbcita', 'yoshida_3', 'JREYCRAD'],
    53: ['soul4lover', 'ENVY Laplace', 'XODO', 'poto__', 'Montse'],
    54: ['ronlaflamme', 'estrada_11', 'mako616', 'aquinodln', 'julitoeleder'],
    55: ['nilsjimenez', 'manum2f', 'jairo10_c', 'sonclar', 'Shadow'],
    56: ['roni1176.', 'tiger_ja', 'j4p4668', 'mayonesagamer', '.chrisly']
}