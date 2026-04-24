alfabetoReemplazado = {
    "a":"𝔞","b":"𝔟","c":"𝔠","d":"𝔡","e":"𝔢","f":"𝔣","g":"𝔤","h":"𝔥",
    "i":"𝔦","j":"𝔧","k":"𝔨","l":"𝔩","m":"𝔪","n":"𝔫","ñ":"ñ","o":"𝔬",
    "p":"𝔭","q":"𝔮","r":"𝔯","s":"𝔰","t":"𝔱","u":"𝔲","v":"𝔳",
    "x":"𝔵","y":"𝔶","z":"𝔷"
}

normalizar_custom = {
    "ᴀ":"a","ʙ":"b","ᴄ":"c","ᴅ":"d","ᴇ":"e","ꜰ":"f","ɢ":"g","ʜ":"h",
    "ɪ":"i","ᴊ":"j","ᴋ":"k","ʟ":"l","ᴍ":"m","ɴ":"n","ᴏ":"o","ᴘ":"p",
    "ǫ":"q","ʀ":"r","ꜱ":"s","ᴛ":"t","ᴜ":"u","ᴠ":"v","ᴡ":"w",
    "ʏ":"y","ᴢ":"z",

    # acentos
    "á":"a","é":"e","í":"i","ó":"o","ú":"u",
    "Á":"a","É":"e","Í":"i","Ó":"o","Ú":"u",

    # otros comunes
    "ñ":"ñ","Ñ":"ñ"
}

def renombrarPalabra(texto):
    resultado = ""

    for c in texto:
        # 1. Normalizar (ej: ᴅ → d)
        base = normalizar_custom.get(c, c.lower())

        # 2. Reemplazar a gótico
        if base in alfabetoReemplazado:
            resultado += alfabetoReemplazado[base]
        else:
            resultado += c  # emojis, símbolos, etc.

    return resultado