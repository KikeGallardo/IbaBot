def renombrarPalabra(palabra):
        palabraRenombrada = ""
        for letra in palabra:
            if letra in alfabetoReemplazado:
                palabraRenombrada += alfabetoReemplazado[letra]
            else:
                palabraRenombrada += letra
        return palabraRenombrada
    
alfabetoReemplazado = {
    "a": "𝔞",
    "b": "𝔟",
    "c": "𝔠",
    "d": "𝔡",
    "e": "𝔢",
    "f": "𝔣",
    "g": "𝔤",
    "h": "𝔥",
    "i": "𝔦",
    "j": "𝔧",
    "k": "𝔨",
    "l": "𝔩",
    "m": "𝔪",
    "n": "𝔫",
    "ñ": "ñ",
    "o": "𝔬",
    "p": "𝔭",
    "q": "𝔮",
    "r": "𝔯",
    "s": "𝔰",
    "t": "𝔱",
    "u": "𝔲",
    "v": "𝔳",
    "w": "𝔴",
   "x": "𝔵",
   "y": "𝔶",
   "z": "𝔷"
}