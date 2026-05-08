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
    1: ['xzuooks', 'erick.1161', '__fafi__', 'jota06022024', 'Darks8440'],
    2: ['daniel_anaconda', 'dfh7ye', 'demxxz3', 'alig4t.', 'federico013108'],
    3: ['Platazg', 'leqndro28', 'giupss.', 'IsntRodri', 'sixreaedaed70'],
    4: ['drsimitactico#5055', 'TheMany#5593', 'June Targaryen#0136', 'oswaldomorales19#8005', 'sumisadelu1s'],
    5: ['merecuerdas9265', 'murdocz.', 'darkstarsett#1782', 'Valen#8525', 'skibidifotjob69'],
    6: ['julian_08', 'mcalejo', 'kevinb6193', 'itss.m4x_', 'gexiner'],
    7: ['jarexzz', 'erenjeager2408', 'jabenja6687', 'gounter0083', 'charli8019'],
    8: ['nolan2948', 'garucit0', 'hrxz0111', 'Scoped', 'luckmvs'],
    9: ['anamagica', 'flupyyy', 'leonel30_82092', 'emerson_20758', 'lgsteven._10390'],
    10: ['drackarts', 'manolitopdp4', 'jvixz_', 'dispo3456', 'Deku79'],
    11: ['escarlet30', 'adrian6_9_80751', 'talup_.', 'angeluwu071', 'OnixShawk'],
    12: ['crislord96x', 'Aldair1097#6073', 'Knzlul', 'cripyshad0w', 'macei0408'],
    13: ['meimeiormaimai', 'shiratilin', 'dazaihooks', 'Arturoolivoduran', 'CoquitaDePiñaUwU '],
    14: ['zentynx', 'santyvp20', 'jfrancisco_', 'cristall_.', 'miguelcdi'],
    15: ['sankru_09', 'santi4841', 'Fabri6010', 'altem_', 'luan_121'],
    16: ['aronvalll', 't1nz0x_', 'nayku_', 'pbmora', 'tosux'],
    17: ['marcelo66', '.buggster', 'sele_quiere', 'cherryfer5672'],
    18: ['Rahhver', 'franciscozt', 'jasiton', 'sami__10', 'rulitos_'],
    19: ['raymamtequilla', 'pwer02', 'on0145', 'sebtro90900', 'senci01'],
    20: ['Diavolo', 'YRT', 'gmd3v', 'mounthua000', 'corzo666'],
    21: ['seniyel', 'mitssu8739', 'luciaano11_', 'saidbarba34', 'atrisk8986'],
    22: ['doom_sday', 'YRT', 'joacom23', 'alex.5472', 'Lexylvr'],
    23: ['w_jnxnet29_w', 'sebaz2372', 'khonins', 'maria.op', 'cmr4422'],
    24: ['Rigby Jere', 'elamortuyo', 'juanhellsing', 'nogman98.', 'sebgamer0148'],
    25: ['alecrack_', 'crowketa', 'a_gr120', 'nicopro13', 'izaginako#9604'],
    26: ['Jose_Cha', 'sanchopo', 'rafacexo', 'vils.gg', 'pequenovills_78161'],
    27: ['mynthra_', 'paulitapau', 'dylanqueee', 'elsebah xd', 'eiderfeliz'],
    28: ['gekkoozz', 'marioodiaz', 'j_balvin', 'kayzo_may', 'champurrado.rodrigo'],
    29: ['krakn_x', 'umberto6207', 'Sora17', 'luckmvs', 'alexander_rybak'],
    30: ['rxlsflz', 'kekojones4203', 'santi07491', 'darlex_0', 'retrix_trix#5423'],
    31: ['Moonheyra', 'paulo6356', 'elandrew_', 'alexarmijos', 'josue444'],
    32: ['fedde1019', 'tigeer6715', 'inocenterl', 'Rsantiagx', 'lotwit'],
    33: ['jozzzc', 'alr1kz', 'aea', 'leonardofmp', 'Ferxoxe'],
    34: ['tikz06', 'alex.atsuo', 'martinpardo_', 'david00193e', 'lav.1_'],
    35: ['andres_primex', 'bedoya1011', 'milo#7996', '2pac_6666', 'alexander_jeiw'],
    36: ['Chokopez89', 'DieguitOwO#0089', 'yumbigg', 'Isaac806032', 'n1ks_as'],
    37: ['fd_felix16', 'CKcazador', 'gokuprogamer87943', 'angelboy_nt', 'holasoyandrs'],
    38: ['take1721', 'prodex34', 'Ryusoul', 'kittyp4ww', 'Ssnkx_'],
    39: ['luuuuuu.u', 'dogge', 'olaf6818', 'quesooo4216', 'matias_03846'],
    40: ['zulfrix', 'biruca_enrique', 'sanssx_', 'lachepada', 'lidel19'],
    41: ['jink1', 'luci4__lover', 'imiau7', 'warrior3322', '.yuki_winter'],
    42: ['eltiktoker', 'Hellboy', 'hatoki', 'peligro196', 'antonio1862'],
    43: ['ayo.laick', '_zensuki', 'mr.rgdk', 'icubito', 'n4t4l4n'],
    44: ['.9890', 'Cygo', 'marvindeleon4959', 'xxnicsanxx', 'yosoyyosk'],
    45: ['Klurit', 'orbexth', 'alecitooo_owo', 'quetalpaldechicle', 'miguegd.'],
    46: ['sltis', 'lilitsu7172', 'sksk_77', 'chocorroll'],
    47: ['kurumimyqueen', 'meguminz', 'vainilla1539', 'kalmer_', 'ryu_444'],
    48: ['urnsz', 'iraik___', 'lgsusuwu', 'dianalguwu', 'parzivalpillz'],
    49: ['ghoster69xd', 'ascensionline', 'cylrit12345', 'jedagames_', 'alejoxproxx'],
    50: ['waflesito0807(Cynthi)', 'andregamer365', 'HowDude', 'alex_j.o.m', 'kurito1321'],
    51: ['joel.r.b.r', 'Midsteam5786', 'yanzellito', 'rx_1943', 'k4i.rat'],
    52: ['kaledbbcita', 'yoshida_3', 'JREYCRAD'],
    53: ['soul4lover', 'ENVY Laplace', 'XODO', 'poto__', 'Montse'],
    54: ['ronlaflamme', 'estrada_11', 'mako616', 'aquinodln', 'julitoeleder'],
    55: ['nilsjimenez', 'manum2f', 'jairo10_c', 'sonclar', 'Shadow'],
    56: ['roni1176.', 'tiger_ja', 'j4p4668', 'mayonesagamer', '.chrisly']
}