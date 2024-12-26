lista = []
contador = int(input())
for nom in range(contador):
    nombre = input().split()
    cadena = ""
    
    for caracter in range(int(nombre[0]) + 1):
        caracterNuevo = nombre[caracter][0]
        try: 
            int(caracterNuevo)
        except:
            cadena += caracterNuevo
    if cadena in lista:
        lista.remove(cadena)
    else:
        lista.append(cadena)
print(len(lista))