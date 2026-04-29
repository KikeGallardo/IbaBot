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
    1: ['sumisadelu1s', 'federico013108', 'Darks8440', 'itss.m4x_', 'gexiner'],
    2: ['lgsteven._10390', 'charli8019', 'luckmvs', '.purgaa', 'julitoeleder'],
    3: ['OnixShawk', 'JREYCRAD', 'miguelcdi', 'cripyshad0w', 'macei0408'],
    4: ['Arturoolivoduran', 'rulitos_', 'tosux', 'fedde1019', 'CoquitaDePiñaUwU'],
    5: ['raul_lp04', 'Deku79', 'skib', 'yanzellito', 'k4i.rat'],
    6: ['altem_', 'luan_121', 'sebgamer0148', 'alexander_rybak', 'santi07491'],
    7: ['Platazg', 'harryadn789', 'cmr4422', 'leqndro28', 'giupss.'],
    8: ['senci01', 'champurrado.rodrigo', 'kayzo_may', 'retrix_trix#5423', 'rafacexo'],
    9: ['corzo666', 'luckmvs', 'darlex_0', 'alex.atsuo', 'elamortuyo'],
    10: ['khonins', 'talup_.', 'angeluwu071', 'lav.1_', 'kittyp4ww'],
    11: ['imiau7', 'diego_201121', 'sele_quiere', 'cherryfer5672'],
    12: ['joel.r.b.r', 'n1ks_as', 'pwer02', 'raymamtequilla', 'quesooo4216'],
    13: ['merecuerdas9265', 'murdocz.', 'darkstarsett#1782', 'Valen#8525', 'alfreciy#9927'],
    14: ['nilsjimenez', 'manum2f', 'jairo10_c', 'sonclar', 'Shadow'],
    15: ['sebtro90900', 'dispo3456', 'on0145', 'jvixz_', 'vl_pixels3d'],
    16: ['ayo.laick', '_zensuki', 'mr.rgdk', 'icubito', 'n4t4l4n'],
    17: ['cristall_.', 'jfrancisco_', 'holasoyandrs'],
    18: ['juanhellsing', 'inocenterl', 'leonel30_82092', 'emerson_20758', 'matias_03846'],
    19: ['nogman98.', 'aea', 'warrior3322', '.yuki_winter', 'isaactor'],
    20: ['joel.r.b.r', 'M', 'musashi3001', 'rx_1943', 'sxmuel.e1'],
    21: ['IsntRodri', 'sixreaedaed70', 'gmd3v', 'mounthua000', 'Lexylvr'],
    22: ['sa', 'martinpardo_', 'antonio1862', 'Rsantiagx'],
    23: ['maria.op', 'Scoped', 'hrxz0111', 'leonardofmp', 'Ferxoxe'],
    24: ['Moonheyra', 'paulo6356', 'elandrew_', 'alexarmijos', 'josue444'],
    25: ['aronvalll', 't1nz0x_', 'escarlet30', 'adrian6_9_80751', 'alexander_jeiw'],
    26: ['gekkoozz', 'marioodiaz', 'Isaac806032', 'Ssnkx_', '2pac_6666'],
    27: ['krakn_x', 'umberto6207'],
    28: ['drackarts', 'manolitopdp4'],
    29: ['Sora17', 'rxlsflz'],
    30: ['zentynx', 'santyvp20'],
    31: ['kekojones4203', 'dav'],
    32: ['anamagica', 'flupyyy'],
    33: ['andres_primex', 'jasiton', 'sami__10'],
    34: ['sankru_09', 'santi4841', 'Fabri6010', 'yumbigg'],
    35: ['daniel_anaconda', 'dfh7ye', 'demxxz3', 'alig4t.', 'pequenovills_78161'],
    36: ['fd_felix16', 'prodex34'],
    37: ['Ryusoul', 'luuuuuu.u'],
    38: ['dogge', 'olaf6818'],
    39: ['eltiktoker', 'hatoki'],
    40: ['doom_sday', 'YRT'],
    41: ['joacom23', 'alex.5472', '.9890'],
    42: ['Klurit', 'orbexth', 'alecitooo_owo', 'quetalpaldechicle', 'miguegd.'],
    43: ['Cygo', 'roni1176.', 'tiger_ja', 'j4p4668', 'mayonesagamer'],
    44: ['alecrack_', 'crowketa'],
    45: ['lotwit', 'drsimitactico#5055', 'TheMany#5593', 'June Targaryen#0136', 'oswaldomorales19#8005'],
    46: ['seniyel', 'mitssu8739', 'luciaano11_', 'nayku_', 'pbmora'],
    47: ['Jose_Cha', 'sanchopo', 'FELIPINO']
}