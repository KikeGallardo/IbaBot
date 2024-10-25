from datetime import timedelta
import datetime
import io
import random
import discord
from discord.ext import commands, tasks
from discord import app_commands, Interaction
from discord import PermissionOverwrite
import pandas as pd
from Tokens import DISCORD_TOKEN, GEMINI_TOKEN
from diccionariosBot import *
import asyncio
from typing import Union
import difflib
import google.generativeai as genai
import os
# Obtén la ruta del script actual
script_dir = os.path.dirname(os.path.abspath(__file__))

# Cambia el directorio de trabajo al directorio del script
os.chdir(script_dir)

genai.configure(api_key=GEMINI_TOKEN)

intents = discord.Intents.default()
intents.messages = True
intents.members = True
intents.guilds = True
intents.message_content = True
intents.voice_states = True
bot = commands.Bot(command_prefix='-', intents=intents)
message_ids_esperados = []
canalesPermitidos = []


async def cargarDatos():
    global message_ids_esperados # Lista de IDs de mensajes esperados
    try:
        with open("datosGuardados.txt", "r") as file:
            for line in file:
                message_ids_esperados.append(int(line))
    except FileNotFoundError as e:
        print(f"No se encontró el archivo de datos guardados. {e} la ruta actual es: {os.getcwd()}")
    except Exception as e:
        print(f"Error al cargar los datos guardados: {e}")

async def refrescarDatos(nuevosDatos):
    try:
        with open("datosGuardados.txt", "a") as file:
            for message_id in nuevosDatos:
                file.write(f"{message_id}\n")
    except Exception as e:
        print(f"Error al refrescar los datos guardados: {e}")

# Función para verificar el rol permitido
def tiene_rol_permiso(interaccion):
    usuarios_permitidos = [831964731182678056, 698790817925431418]
    if interaccion in usuarios_permitidos:
        return True
    return False
    
@bot.command()
async def sync(ctx):
    print("Sincronizando...")
    if ctx.author.id == 831964731182678056:
        await bot.tree.sync()
        await ctx.send('Arbol de comandos actualizado.')
    else:
        await ctx.send('Debes ser administrador para sincronizarlo!')

@bot.tree.command(
    name="boton_con_reacción",
    description="Crea un mensaje que asigna un rol al usarse mediante un emoji",
)
async def boton_con_reaccion(Interaction: Interaction, mensaje: str, titulo: str = "Aviso", color: str = "0x0000FF"):
    
    if not tiene_rol_permiso(Interaction.user.id):
        await Interaction.response.send_message("Acceso denegado.", ephemeral=True)
        return

    await Interaction.response.defer(thinking=True, ephemeral=True)

    try:
        nuevas_ids = []
        color = int(color, 16)
        
        descripcion_con_saltos = mensaje.replace("\\n", "\n")
        if titulo:
            embed = discord.Embed(title=titulo, description=mensaje, color=color)
        else:
            embed = discord.Embed(description=mensaje, color=color)
            
        message = await Interaction.channel.send(embed=embed)
        message_id = message.id
        
        await message.add_reaction("✅")
        nuevas_ids.append(message_id)
        await refrescarDatos(nuevas_ids)
            
        await Interaction.followup.send(content="Botón con reacción creado correctamente.", ephemeral=True)
    except Exception as e:
        await Interaction.followup.send(content=f"Error al crear el botón con reacción: {e}", ephemeral=True)

@bot.tree.command(
    name="asignar_rol_reacciones",
    description="Asigna un rol a los usuarios que reaccionaron a un mensaje",
)
async def asignar_rol_reacciones(interaccion: Interaction, mensaje_id: str, rol_id: str):
    
    if not tiene_rol_permiso(interaccion.user.id):
        await interaccion.response.send_message("Acceso denegado.")
        return
    
    await interaccion.response.defer(thinking=True, ephemeral=True)
    channel = interaccion.channel
    message = await channel.fetch_message(mensaje_id)
    rol = discord.utils.get(interaccion.guild.roles, id=int(rol_id))
    
    if message is None:
        await interaccion.followup.send(content="Mensaje no encontrado.")
        return
    
    if rol is None:
        await interaccion.followup.send(content="Rol no encontrado.")
        return
    
    try:
        for reaction in message.reactions:
            async for user in reaction.users():
                # Convertir User a Member
                member = interaccion.guild.get_member(user.id)
                if member is not None:
                    await member.add_roles(rol)
        await interaccion.followup.send(content="Roles asignados correctamente.")
    except Exception as e:
        await interaccion.followup.send(content=f"Error al asignar roles: {e}")

@bot.tree.command(
    name="link",
    description="Envía un link",
)
async def enviar_link(interaccion: Interaction, link: str):
    try:
        await interaccion.response.send_message(link)
    except Exception as e:
        await interaccion.followup.send(content=f"Error al enviar el link: {e}")
    
@bot.tree.command(
    name="msg",
    description="Envía un msg",
)
async def enviar_mensaje(Interaction: Interaction, msg: str):
    if not tiene_rol_permiso(Interaction.user.id):
        await Interaction.response.send_message("Acceso denegado.")
        return
    try:
        channel = Interaction.channel
        await Interaction.response.send_message("Enviado.", ephemeral = True)
        await channel.send(msg)
    except:
        await Interaction.response.send_message("Error al enviar el mensaje.")

@bot.tree.command(
    name="crear_canal",
    description="Crear un nuevo canal",
)
async def crearcanal(Interaction: Interaction, nombre: str, categoria: str, tipo_de_canal: str = "texto", privacidad: str = "publico"):
    
    if not tiene_rol_permiso(Interaction.user.id):
        await Interaction.response.send_message("Acceso denegado.")
        return

    await Interaction.response.defer(thinking=True, ephemeral=True)
    try:
        if privacidad == 'privado':
            overwrites = {
                Interaction.guild.default_role: PermissionOverwrite(read_messages=False),
                Interaction.guild.me: PermissionOverwrite(read_messages=True)
            }
        else:
            overwrites = {
                Interaction.guild.default_role: PermissionOverwrite(read_messages=True)
            }

        category = discord.utils.get(Interaction.guild.categories, name=categoria)
        if category is None:
            await asyncio.sleep(5)
            await Interaction.followup.send(content = f'La categoría {categoria} no existe.')
            return

        if tipo_de_canal == 'texto':
            channel = await Interaction.guild.create_text_channel(nombre, category=category, overwrites=overwrites)
        elif tipo_de_canal == 'voz':
            channel = await Interaction.guild.create_voice_channel(nombre, category=category, overwrites=overwrites)
        else:
            await asyncio.sleep(5)
            await Interaction.followup.send(content = "Tipo de canal no válido. Intente con 'texto' o 'voz'.")
            return
        
        await asyncio.sleep(5)
        await Interaction.followup.send(content = f'Canal <#{channel.id}> creado correctamente.')
    except:
        await asyncio.sleep(5)
        await Interaction.followup.send(content = "Error al crear el canal.")

@bot.tree.command(
    name="enviar_aviso",
    description="Envía un aviso a los canales que se especifiquen",
)
async def enviaraviso(Interaction: Interaction, mensaje: str, canales: str, start: int, end: int, embed: bool = False, extra: str = None, reaccion: bool = False):
    
    if not tiene_rol_permiso(Interaction.user.id):
        await Interaction.response.send_message("Acceso denegado.")
        return
    
    await Interaction.response.defer(thinking=True, ephemeral=True)
    
    try:
        if embed:
            mensaje = mensaje.replace("\\n", "\n")
            mensajeembed = discord.Embed(title="Aviso", description=mensaje, color=discord.Color.blue())
            await asyncio.sleep(5)
            await Interaction.followup.send(f"Enviando... {mensaje}", embed=mensajeembed, ephemeral=True)
        else:
            await Interaction.followup.send(f"Enviando... {mensaje}", ephemeral=True)
            
        interactionChannel = Interaction.channel
        channel_counter = 0
        nuevalista = []
        canalesNoencontrados = []
        for i in range(start, end+1):
            channel = discord.utils.get(Interaction.guild.channels, name=f'{canales}{i}')
            
            if channel is None: # Si el canal no existe, enviar un mensaje de error y salir del bucle
                canalesNoencontrados.append(f'{canales}{i}')
                continue
            else:            
                if embed:
                    if extra:
                        message = await channel.send(extra, embed=mensajeembed)
                    else:
                        message = await channel.send(embed=mensajeembed)
                    if reaccion:
                        nuevalista.append(message.id)
                        await message.add_reaction("✅")
                else:
                    message = await channel.send(mensaje)
            
                channel_counter += 1
        await refrescarDatos(nuevalista)
        await asyncio.sleep(10)
        await Interaction.followup.send(content = f'Aviso enviado a {channel_counter} canales correctamente. No se encontraron los siguientes canales: {", ".join(canalesNoencontrados)}.')
    except:
        await asyncio.sleep(10)
        await Interaction.followup.send(content = "Error al enviar el aviso.")
    

@bot.tree.command(
    name="borrar_ultimo_mensaje",
    description="Borrar el último mensaje enviado a varios canales",
)
async def borrar_ultimo_mensaje(Interaction: Interaction, canales: str, start: int, end: int):
    
    if not tiene_rol_permiso(Interaction.user.id):
        await Interaction.response.send_message("Acceso denegado.")
        return

    channel_counter = 0
    
    await Interaction.response.defer(thinking=True, ephemeral=True)
    await asyncio.sleep(15)

    for i in range(start, end+1):
        channel = discord.utils.get(Interaction.guild.channels, name=f'{canales}{i}')
        if channel is None:
            await Interaction.channel.send(f'Canal {canales} {i} no encontrado.')
            return

        # Obtener el último mensaje enviado en el canal
        messages = [msg async for msg in channel.history(limit=10)]
        if messages:
            last_message = messages[0]
            if last_message.author.id == bot.user.id:
                await last_message.delete()
                channel_counter += 1

@bot.tree.command(
    name="crear_canales",
    description="Crear varios canales",
)
async def crearcanales(Interaction: Interaction, nombres: str, start: int, end: int, categoria: str = None):
    
    if not tiene_rol_permiso(Interaction.user.id):
        await Interaction.response.send_message("Acceso denegado.")
        return

    channel_counter = 0
    channel_counter
    global category
    
    guild = Interaction.guild
    role_id = 1217353750528790659  # ID del rol que quieres añadir
    role = guild.get_role(role_id)
    overwrites = {
        guild.default_role: discord.PermissionOverwrite(read_messages=False),
        role: discord.PermissionOverwrite(read_messages=True, send_messages=True, manage_channels=True, manage_permissions=True)
    }
    
    await Interaction.response.defer(thinking=True, ephemeral=True)

    try:
        for i in range(start, end+1):
            if channel_counter % 50 == 0:
                if categoria is not None:
                    category = discord.utils.get(guild.categories, id=int(categoria))
                else:
                    category = await Interaction.guild.create_category('Categoria {}'.format(channel_counter // 50 + 1))

            channel = await Interaction.guild.create_text_channel(f'{nombres} {i}', category=category, overwrites=overwrites)
            channel_counter += 1
            if channel_counter == end:
                await asyncio.sleep(10)
                await Interaction.followup.send(content = f"Se han creado {end} canales.")
    except Exception as e:
        await asyncio.sleep(10)
        await Interaction.followup.send(content = f"Error al crear canales. IbaBotError Logger: {e}")

@bot.tree.command(
    name="crear_roles",
    description="Crear varios rooles",
)
async def crear_roles(Interaction: Interaction, nombres: str, start: int = None, end: int = None):
    
    if not tiene_rol_permiso(Interaction.user.id):
        await Interaction.response.send_message("Acceso denegado.")
        return

    try:
        role_count = 0
        if start is None:
            role = await Interaction.guild.create_role(name = nombres)
            await Interaction.response.send_message(f'Creando rol {nombres}...')
        else:
            # Enviar una respuesta inicial
            await Interaction.response.send_message(f'Creando {end - start + 1} roles...')
            for i in range(start, end+1):
                role = await Interaction.guild.create_role(name = f'{nombres} {i}')
                role_count += 1
                if role_count == end:
                    # Editar la respuesta inicial
                    await Interaction.edit_original_response(content=f'{role_count} roles creados correctamente. Fueron creados {role_count} roles.')
                    return
    except:
        await Interaction.edit_original_response(content = "Error al crear roles.")
            
@bot.tree.command(
    name="borrar_roles",
    description="Borra varios rooles",
)
async def borrar_roles(Interaction: Interaction, nombres: str, start: int = None, end: int = None):
    
    if not tiene_rol_permiso(Interaction.user.id):
        await Interaction.response.send_message("Acceso denegado.")
        return

    try:
        role_count = 0
        if start is None:
            role = await Interaction.guild.role(name = nombres)
            await Interaction.response.send_message(f'Creando rol {nombres}...')
        else:
            # Enviar una respuesta inicial
            await Interaction.response.send_message(f'Creando {end - start + 1} roles...')
            for i in range(start, end+1):
                role = await Interaction.guild.create_role(name = f'{nombres} {i}')
                role_count += 1
                if role_count == end:
                    # Editar la respuesta inicial
                    await Interaction.edit_original_response(content=f'{role_count} roles creados correctamente. Fueron creados {role_count} roles.')
                    return
    except:
        await Interaction.edit_original_response(content = "Error al crear roles.")

@bot.tree.command(
    name="am",
    description="añadir miembro a un canal con su ID",
)
async def anadir_miembro(Interaction, member: discord.Member, otromiembro: discord.Member = None):
    
    if not tiene_rol_permiso(Interaction):
        await Interaction.response.send_message("Acceso denegado.")
        return
    
    channel = Interaction.channel
    if channel is None:
        await Interaction.response.send_message('Canal no encontrado.')
        return

    if isinstance(channel, discord.VoiceChannel):
        await Interaction.response.send_message('Este comando solo funciona en canales de texto.')
        return
    
    if otromiembro is not None:
        await channel.set_permissions(member, read_messages=True)
        await channel.set_permissions(otromiembro, read_messages=True)
        await Interaction.response.send_message(f'{member.mention} y {otromiembro.mention} añadidos al canal correctamente.')
        return
    else:
        await channel.set_permissions(member, read_messages=True)
        await Interaction.response.send_message(f'{member.mention} añadido al canal correctamente.')

@bot.tree.command(
    name="eliminar_miembro",
    description="Eliminar miembro de un canal con su ID",
)
async def rm(Interaction: Interaction, member: discord.Member):
    
    if not tiene_rol_permiso(Interaction.user.id):
        await Interaction.response.send_message("Acceso denegado.")
        return
    
    await Interaction.response.defer(thinking=True, ephemeral=True)
    
    channel = Interaction.channel
    if channel is None:
        await Interaction.followup.send('Canal no encontrado.')
        return

    if isinstance(channel, discord.VoiceChannel):
        await Interaction.followup.send('Este comando solo funciona en canales de texto.')
        return

    await channel.set_permissions(member, read_messages=False)
    await asyncio.sleep(5)
    await Interaction.followup.send(f'{member.mention} removido del canal correctamente.')
    
@bot.tree.command(
    name="eliminar_canales",
    description="Eliminar varios canales",
)
async def eliminarcanales(Interaction: Interaction, nombre_de_los_canales: str, start: int, end: int):
    
    if not tiene_rol_permiso(Interaction.user.id):
        await Interaction.response.send_message("Acceso denegado.")
        return
    
    await Interaction.response.defer(thinking=True, ephemeral=True)
    
    channel_counter = 0
    for i in range(start, end+1):
        channel = discord.utils.get(Interaction.guild.channels, name=f'{nombre_de_los_canales}{i}')
        if channel is None:
            asyncio.sleep(5)
            await Interaction.followup.send(f'Canal {nombre_de_los_canales} {i} no encontrado.')
            return

        await channel.delete()
        channel_counter += 1

    await asyncio.sleep(5)
    await Interaction.followup.send(f'Canales con nombre {nombre_de_los_canales} eliminados correctamente.')

@bot.tree.command(
    name="embed",
    description="Crea un mensaje embed personalizado",
)
async def crearembed(Interaction:Interaction, titulo: str, descripcion: str, extra: str = None, color: str = "0x0000FF"):
    
    if not tiene_rol_permiso(Interaction.user.id):
        await Interaction.response.send_message("Acceso denegado.")
        return
    
    await Interaction.response.defer(thinking=True)
    descripcion_con_saltos = descripcion.replace("\\n", "\n")
    
    if extra:
        embed = discord.Embed(title=titulo, description=descripcion_con_saltos, color=int(color, 16))
        await asyncio.sleep(5)
        await Interaction.followup.send(extra, embed=embed)
        return
    else:
        embed = discord.Embed(title=titulo, description=descripcion_con_saltos, color=int(color, 16))
        await asyncio.sleep(5)
        await Interaction.followup.send(embed=embed)

@bot.tree.command(
    name="eliminar_canal",
    description="Eliminar un canal",
)
async def eliminarcanal(Interaction: Interaction, nombre: str = None, canal: Union[discord.channel.TextChannel, discord.channel.VoiceChannel] = None):
    
    if not tiene_rol_permiso(Interaction.user.id):
        await Interaction.response.send_message("Acceso denegado.")
        return
    
    await Interaction.response.defer(thinking=True, ephemeral=True)
    
    if canal is None:
        await asyncio.sleep(5)
        await Interaction.followup.send(f'Canal {nombre} no encontrado.')
        return
    
    if not canal:
        try:
            channel = discord.utils.get(Interaction.guild.channels, name=nombre)
            await channel.delete()
            await asyncio.sleep(5)
            await Interaction.followup.send(f'Canal {nombre} eliminado correctamente.')
        except:
            await asyncio.sleep(5)
            await Interaction.followup.send(f'Canal {nombre} no encontrado.')
    else:
        try:
            await canal.delete()
            await asyncio.sleep(5)
            await Interaction.followup.send(f'Canal {canal.name} eliminado correctamente.')
        except:
            await asyncio.sleep(5)
            await Interaction.followup.send(f'Canal {canal.name} no encontrado.')
    
@bot.tree.command(
    name="calcular",
    description="Hace una operación matemática",
)
async def calcular(Interaction, numeroa: int = 0, operador: str = "+", numerob: int = 0):
    
    if operador == '+':
        await Interaction.response.send_message(f'{numeroa} + {numerob} = {numeroa + numerob}')
    elif operador == '-':
        await Interaction.response.send_message(f'{numeroa} - {numerob} = {numeroa - numerob}')
    elif operador == '*':
        await Interaction.response.send_message(f'{numeroa} * {numerob} = {numeroa * numerob}')
    elif operador == '/':
        await Interaction.response.send_message(f'{numeroa} / {numerob} = {numeroa / numerob}')
    else:
        await Interaction.response.send_message('Operador no válido. Intente con +, -, * o /')
        
@bot.tree.command(
    name="obtener_miembros",
    description="Extrae los usuarios que hablaron en un canal",
)
async def lista_usuarios(Interaction: Interaction):
    
    if not tiene_rol_permiso(Interaction.user.id):
        await Interaction.response.send_message("Acceso denegado.")
        return
    
    usuariosparciales = []
    usuarioscompletos = []
    iteraciones = 0
    
    await Interaction.response.defer(thinking=True, ephemeral=True)
    async for message in Interaction.channel.history(limit=300):
        channel = Interaction.channel
        if message.author not in usuariosparciales and not message.author.bot:
            usuario = f"<@{message.author.id}>"
            if usuario not in usuarioscompletos:
                usuariosparciales.append(usuario)
                usuarioscompletos.append(usuario)
            if len(usuariosparciales) > 50:
                await channel.send(f"{', '.join(str(usuario) for usuario in usuariosparciales)}")
                usuariosparciales = []  # Reiniciar la lista para la siguiente iteración
                iteraciones += 1
    # Enviar la lista final de usuarios si no alcanza el límite de 1000
    if usuariosparciales:
        await asyncio.sleep(10)
        await Interaction.followup.send(f"{', '.join(str(usuario) for usuario in usuariosparciales)}")

@bot.tree.command(
    name="generar_combates_duos",
    description="Obtiene los miembros que tienen un rol y genera un archivo Excel con los combates",
)
async def generar_combates(ctx: Interaction, rol_id: str ):
    
    if not tiene_rol_permiso(ctx):
        await ctx.response.send_message("Acceso denegado.")
        return
    
    # Obtener el objeto de rol
    channel = ctx.channel
    rol = ctx.guild.get_role(int(rol_id))
    ctx.response.send_message("Procesando...")

    if rol is None:
        await channel.send("El rol especificado no existe en este servidor.")
        return

    # Obtener una lista de miembros que tienen el rol especificado
    miembros = rol.members
    
    if len(miembros) < 2:
        await channel.send("No hay suficientes miembros con el rol especificado para generar combates.")
        return

    # Crear un DataFrame de pandas para almacenar los combates
    df = pd.DataFrame(columns=['Jugador 1', 'Jugador 2'])
    
    # Crear una lista de diccionarios para almacenar los combates
    combates = []

    # Iterar sobre los miembros y crear los combates
    for i in range(0, len(miembros), 2):
        if i+1 < len(miembros):
            jugador_1 = miembros[i].discriminator
            jugador_2 = miembros[i+1].discriminator
            combates.append({'Jugador 1': jugador_1, 'Jugador 2': jugador_2})

    # Convertir la lista de combates en un DataFrame
    df = pd.DataFrame(combates)

    # Añadir una columna con el número de combate
    df = df.reset_index()
    df['index'] = df['index'] + 1  # Para empezar la numeración en 1 en lugar de 0
    df = df.rename(columns={'index': 'Combate'})

    # Guardar el DataFrame como un archivo Excel
    df.to_excel('combates.xlsx', index=False)
        
    # Enviar el archivo Excel al canal de Discord
    await channel.send(file=discord.File('combates.xlsx'))

@bot.tree.command(
    name="añadir_miembro",
    description="añade a un miembro a todos los canales especificados",
)
async def crearcanal(Interaction: Interaction, canales: str, start: int, end: int, miembro: discord.Member):
        
        if not tiene_rol_permiso(Interaction.user.id):
            await Interaction.response.send_message("Acceso denegado.")
            return
        
        channel_counter = 0
        listaVacios = []
        await Interaction.response.defer(thinking=True, ephemeral=True)
        
        for i in range(start, end+1):
            channel = discord.utils.get(Interaction.guild.channels, name=f'{canales}{i}')
            if channel is None:
                listaVacios.append(f'{canales}{i}')
                continue
            else:
                await channel.set_permissions(miembro, read_messages=True)
                channel_counter += 1
                
        await asyncio.sleep(5)
        await Interaction.followup.send(f'{miembro.mention} añadido a {channel_counter} canales correctamente, no se encontraron los siguientes canales: {", ".join(listaVacios)}.')

@bot.tree.command(
    name="dar_rol",
    description="Da un rol específico a un miembro.",
)
async def dar_rol(Interaction: Interaction, miembro: discord.Member, rol: discord.Role):
        if not tiene_rol_permiso(Interaction.user.id):
            await Interaction.response.send_message("Acceso denegado.")
            return
        
        await Interaction.response.defer(thinking=True, ephemeral=True)
        await miembro.add_roles(rol)
        await asyncio.sleep(5)
        await Interaction.followup.send(f'Se ha dado el rol "{rol.name}" a {miembro.mention} correctamente.')
        
@bot.tree.command(
    name="añadir_mensajes",
    description="Añade mensajes del bot en todos los canales de una categoría a la lista de mensajes esperados",
)
async def añadir_mensajes(Interaction: Interaction, categoria: str):
    if not tiene_rol_permiso(Interaction.user.id):
        await Interaction.response.send_message("Acceso denegado.")
        return
    
    await Interaction.response.send_message("Añadiendo mensajes...")
    try:
        category = discord.utils.get(Interaction.guild.categories, name=categoria)
        if category is None:
            await Interaction.response.send_message(f'La categoría {categoria} no existe.')
            return
        
        nuevosDatos = []
        for channel in category.channels:
            async for message in channel.history(limit=100):
                if message.author.id == bot.user.id:
                    nuevosDatos.append(message.id)
        await refrescarDatos(nuevosDatos)
        
        # Verificar si la interacción sigue activa antes de enviar el mensaje de respuesta
        if Interaction.response.is_done():
            return
        
        await Interaction.edit_original_response(content = f'Se han añadido {len(message_ids_esperados)} mensajes a la lista de mensajes esperados.')
    except:
        await Interaction.edit_original_response(content = "Error al añadir mensajes.")
        
@bot.tree.command(
    name="guardar_copia",
    description="Da un rol específico a un miembro.",
)
async def guardarCopia(interaction: Interaction, channel_id: str):
    await interaction.response.defer(thinking=True, ephemeral=True)

    channel = bot.get_channel(int(channel_id))    
    send_channel_id = 1123769509866651770
    send_channel = bot.get_channel(send_channel_id)
    
    content = f"CANAL GUARDADO AUTOMÁTICAMENTE EL {interaction.created_at.strftime('%d/%m/%Y, %H:%M:%S')} \n NOMBRE DEL CANAL: {channel.name} \n CONTENIDO:\n\n"
    async for message in channel.history(limit=None, oldest_first=True):
        content += f"[{message.created_at.strftime('%d/%m/%Y, %H:%M:%S')}] {message.author.name}: {message.content}\n\n"

    # Convertir el contenido a bytes
    bits = content.encode('utf-8')
    
    # Crear un objeto BytesIO
    file = io.BytesIO(bits)
    file.name = f"{channel.name}_backup.txt"  # Nombre del archivo de respaldo

    # Enviar el archivo al canal de destino
    await channel.delete()
    await send_channel.send(f"Contenido del canal {channel.name} guardado automáticamente: \n", file=discord.File(file))
    await asyncio.sleep(5)
    await interaction.followup.send("Copia del canal guardada correctamente.")

@bot.tree.command(
    name="confesion",
    description="Envía una confesión anónima",
)
async def confesion(Interaction: Interaction, mensaje: str):
    channel = Interaction.channel
    if channel is None:
        await Interaction.response.send_message("Canal no encontrado.")
        return
    await Interaction.response.defer(thinking=True, ephemeral=True)

    if channel.id == 1123771810928930826:        
        usuarioID = str(Interaction.user.id)
        membed = discord.Embed(title="Confesión anónima", description=mensaje, color=discord.Color.green())
        membed.set_footer(text=f"Confesión enviada por un usuario anónimo.\n{usuarioID.replace('1', 'a')}", 
                          icon_url="https://cdn.discordapp.com/icons/747562087319863417/a_d3c86b99d7ce28681e47f669c87f85ef.gif?size=4096")
        membed.timestamp = Interaction.created_at
        await channel.send(embed=membed)
        await asyncio.sleep(5)
        await Interaction.followup.send("Confesión enviada correctamente.", ephemeral=True)
    else:
        await asyncio.sleep(5)
        await Interaction.followup.send("No puedes enviar confesiones en este canal.", ephemeral=True)

@bot.tree.command(
    name="iba_banana",
    description="Mira cuanto mide tu banana",
)
async def iba_banana(Interaction: Interaction):
    medidaRandom = random.randint(1, 40)
    mEmbed = discord.Embed(title="", description=f"## ¡Increible! 🍌 \nA {Interaction.user.mention} le mide {medidaRandom} cm la banana", color=discord.Color.orange())
    mEmbed.set_image(url="https://images-ext-1.discordapp.net/external/ywUzO838uF66iFgri7ikbwVd_xD6k3flMWfy-mGQ9Iw/https/cdn.nekotina.com/res/menus/banana.png?format=webp&quality=lossless&width=700&height=700")
    await Interaction.response.send_message(embed=mEmbed)

@bot.tree.command(
    name="bola_magica",
    description="Hazle una pregunta a la bola mágica",
)
async def bola_magica(Interaction: Interaction, pregunta: str):
    respuesta = random.choice(respuestasMagicas)
    pensamiento = random.choice(pensamientoMagico)
    mensaje = await Interaction.response.send_message(f"> **{Interaction.user.name}**: {pregunta}\n🤔 {pensamiento}")
    await asyncio.sleep(delay=4)
    await Interaction.edit_original_response(content=f"> **{Interaction.user.name}**: {pregunta}\n🔮 {respuesta}")
    
@bot.tree.command(
    name="timeout",
    description="Mutea a un miembro por un tiempo determinado",
)
async def timeout(Interaction: Interaction, miembro: discord.Member, segundos: int = None, minutos: int = None, razon: str = None):
    if not tiene_rol_permiso(Interaction.user.id):
        await Interaction.response.send_message("Acceso denegado.")
        return
    
    await Interaction.response.defer(thinking=True)
    asyncio.sleep(5)
    
    canal = Interaction.channel
    if minutos is not None and segundos is None:
        await canal.send(f"{miembro.mention} ha sido muteado por {minutos} minutos.")
        await miembro.timeout(discord.utils.utcnow() + timedelta(minutes=minutos))
    elif segundos is not None and minutos is None:
        await canal.send(f"{miembro.mention} ha sido muteado por {segundos} segundos.")
        await miembro.timeout(discord.utils.utcnow() + timedelta(seconds=segundos))
        
    await asyncio.sleep(5)
    await Interaction.followup.send(f"{miembro.mention} ha sido muteado correctamente.", ephemeral=True)

@bot.tree.command(
    name="md",
    description="Envía un mensaje directo a un miembro",
)
async def mensaje_directo(Interaction: Interaction, miembro: discord.Member, mensaje: str):
    if not tiene_rol_permiso(Interaction.user.id):
        await Interaction.response.send_message("Acceso denegado.")
        return
    
    await Interaction.response.defer(thinking=True, ephemeral=True)
    
    administrador = bot.get_user(831964731182678056)
    try:
        await miembro.send(mensaje)
        await administrador.send(f"Mensaje enviado a {miembro.mention} correctamente. Mensaje: {mensaje}")
        await asyncio.sleep(5)
        await Interaction.followup.send(f"Mensaje enviado a {miembro.mention} correctamente.", ephemeral=True)
    except:
        await asyncio.sleep(5)
        await Interaction.followup.send(f"No se pudo enviar el mensaje a {miembro.mention}.", ephemeral=True)

@bot.tree.command(
    name="renombrar",
    description="Renombra un canal",
)
async def renombrar(Interaction: Interaction, nombre: str):
    if not tiene_rol_permiso(Interaction.user.id):
        await Interaction.response.send_message("Acceso denegado.")
        return
    
    await Interaction.response.defer(thinking=True, ephemeral=True)
    canal = Interaction.channel
    await canal.edit(name=nombre)
    
    await asyncio.sleep(5)
    await Interaction.followup.send(f"Canal renombrado a {nombre} correctamente.", ephemeral=True)

@bot.tree.command(
    name="vaciar_canal",
    description="Elimina todos los mensajes de un canal",
)
async def vaciar_canal(Interaction: Interaction):
    if not tiene_rol_permiso(Interaction.user.id):
        await Interaction.response.send_message("Acceso denegado.")
        return
    
    await Interaction.response.defer(thinking=True, ephemeral=True)
    canal = Interaction.channel
    await canal.purge(limit=None)
    
    await asyncio.sleep(5)
    await Interaction.followup.send(f"Canal vaciado correctamente.", ephemeral=True)
    
@bot.tree.command(
    name="limpiar_rol",
    description="Elimina un rol de todos los miembros",
)
async def limpiar_rol(Interaction: Interaction, rol: discord.Role):
    if not tiene_rol_permiso(Interaction.user.id):
        await Interaction.response.send_message("Acceso denegado.")
        return
    
    await Interaction.response.defer(thinking=True, ephemeral=True)
    for miembro in rol.members:
        await miembro.remove_roles(rol)
    
    await asyncio.sleep(5)
    await Interaction.followup.send(f"Rol {rol.name} eliminado de todos los miembros correctamente.", ephemeral=True)
    
@bot.tree.command(
    name="clonar_categoria",
    description="Comando para clonar una categoría completa",
)
async def clonar_categoria(Interaction: Interaction, idc: str = None):
    if not tiene_rol_permiso(Interaction.user.id):
        await Interaction.response.send_message("Acceso denegado.")
        return
    
    await Interaction.response.defer(thinking=True, ephemeral=True)
    try:
        category = discord.utils.get(Interaction.guild.categories, id=int(idc))
        if category is None:
            await Interaction.followup.send(f'La categoría no existe.')
            return
        
        new_category = await Interaction.guild.create_category(name=category.name + "Nueva")
        for channel in category.channels:
            if isinstance(channel, discord.TextChannel):
                await new_category.create_text_channel(name=channel.name)
            elif isinstance(channel, discord.VoiceChannel):
                await new_category.create_voice_channel(name=channel.name)
        
        await asyncio.sleep(5)
        await Interaction.followup.send(f'Categoría {new_category.name} creada correctamente.')
    except:
        await Interaction.followup.send("Error al clonar la categoría.")

@bot.command()
async def tag(ctx, id: str):
    try:
        await ctx.send(f"Hola. El canal solicitado es: <#{id}>")
        await ctx.message.delete()
    except:
        await ctx.send("Hola. Me siento mal y no puedo mencionar canales🤮")
    
@bot.command()
async def md(ctx, member: discord.Member, *, message):
    if not tiene_rol_permiso(ctx.author.id):
        await ctx.send("Acceso denegado.")
        return
    
    administrador = bot.get_user(831964731182678056)
    print(f"Enviando MD....")
    try:
        await member.send(message)
        if ctx.guild is not None:
            await ctx.send(f"Mensaje enviado a {member.mention} correctamente.")
        await administrador.send(f"Mensaje enviado a {member.mention} correctamente. Mensaje: {message}")
        print(f"Mensaje enviado a {member.mention} correctamente.")
    except:
        print(f"No se pudo enviar el mensaje a {member.mention}.")
        await ctx.send(f"No se pudo enviar el mensaje a {member.mention}.")

@bot.command()
async def inscripcion(ctx):
    await asyncio.sleep(5)
    await ctx.send('La información del torneo está en <#1267536000008323164> y el Link para inscribirse es: https://forms.gle/E2JDQuXDCPy7efD28')

@bot.command()
async def play(ctx, *, query):
    """Plays a file from the local filesystem"""

    source = discord.PCMVolumeTransformer(discord.FFmpegPCMAudio(query))
    ctx.voice_client.play(source, after=lambda e: print(f'Player error: {e}') if e else None)

    await ctx.send(f'Now playing: {query}')

@bot.command()
async def info(ctx, *, torneo):
    print(f"Mostrando información sobre el torneo {torneo}")
    if torneo.lower() == "rangosbajos":
        await ctx.send(rangosBajos)
    elif torneo.lower() == "2v2mixto":
        await ctx.send(dosVsDosMixto)
    elif torneo.lower() == "2v2bajos":
        await ctx.send(rangosbajos2v2)

@bot.event
async def on_raw_reaction_add(payload):
    # Comprobar si la reacción añadida es el emoji que estás buscando
    if str(payload.emoji) == "✅":
        # Obtener el canal donde está el mensaje
        channel = bot.get_channel(payload.channel_id)
        # Obtener el mensaje
        message = await channel.fetch_message(payload.message_id)
        await cargarDatos()
        if payload.message_id in message_ids_esperados:
            # Extrae el rol a asignar del mensaje reaccionado
            message_content = message.embeds[0].description
            rolAsignado = message_content.split()[-1]
            rolAsignado = rolAsignado.replace("<@&", "")
            rolAsignado = rolAsignado.replace(">", "")
            rolAsignado = int(rolAsignado)

            # Obtener el miembro que añadió la reacción
            guild = bot.get_guild(payload.guild_id)
            member = guild.get_member(payload.user_id)
            
            rol = discord.utils.get(member.guild.roles, id=rolAsignado)

            if rol is not None:
                await member.add_roles(rol)
            else:
                print(f"No se encontró ningún rol con el ID {rolAsignado}")
                
@bot.event
async def on_voice_state_update(member, before, after):
    Premier = 1241195652348903424
    Equipos = 1233664781588758550
    Chicas = 1243086060473290833
    
    CategoriaEquipos = 1233665706566881361
    CategoriaChicas1 = 1243086267886080101
    CategoriaChicas2 = 1243086459041218602
    CategoriaPremier = 1241199946179416154
    if after.channel is not None and (after.channel.id == Premier or after.channel.id == Equipos or after.channel.id == Chicas):
        guild = member.guild
        
        # Verificar si el bot tiene permisos suficientes
        if not guild.me.guild_permissions.manage_channels:
            print("El bot no tiene permiso para gestionar canales de voz.")
            return

        rol_administrador = discord.utils.get(guild.roles, id=1217353750528790659)
        
        overwrites = {
            guild.default_role: discord.PermissionOverwrite(read_messages=True, connect=False),
            rol_administrador: discord.PermissionOverwrite(read_messages=True, connect=True, manage_channels=True, manage_permissions=True),
            member: discord.PermissionOverwrite(connect=True, mute_members=True, manage_channels=True, manage_permissions=True, move_members=True),
        }
        
        # Verifica si es el canal de chicas para ingresar a los usuarios a las categorías de chicas
        if after.channel.id == Chicas:
            try:
                maincategory = discord.utils.get(guild.categories, id=CategoriaChicas1)
                if len(maincategory.voice_channels) == 50:
                    maincategory = discord.utils.get(guild.categories, id=CategoriaChicas2)
                    if len(maincategory.voice_channels) == 50:
                            return
                channel2 = await guild.create_voice_channel(name=f'Canal de {member.name}', category=maincategory, overwrites=overwrites)
                await member.move_to(channel2)
                
                # Esperar un tiempo antes de eliminar el canal
                await asyncio.sleep(10)  # 300 segundos = 5 minutos
                if len(channel2.members) == 0:
                    await channel2.delete()
            except Exception as e:
                print(f"Error al crear o eliminar el canal: {e}")
        
        # Verifica si es el canal de equipos para ingresar a los usuarios a la categoría de equipos
        elif after.channel.id == Equipos:
            maincategory = discord.utils.get(guild.categories, id=CategoriaEquipos)
            try:
                channel2 = await guild.create_voice_channel(name=f'Equipo: {member.name}', category=maincategory, overwrites=overwrites)
                await member.move_to(channel2)
            except Exception as e:
                print(f"Error al crear o eliminar el canal: {e}")
        
        # Verifica si es el canal de premier para ingresar a los usuarios a la categoría de premier
        elif after.channel.id == Premier:
            maincategory = discord.utils.get(guild.categories, id=CategoriaPremier)
            try:
                channel2 = await guild.create_voice_channel(name=f'Premier: {member.name}', category=maincategory, overwrites=overwrites)
                await member.move_to(channel2)
                
                # Esperar un tiempo antes de eliminar el canal
                await asyncio.sleep(10)  # 300 segundos = 5 minutos
                if len(channel2.members) == 0:
                    await channel2.delete()
            except Exception as e:
                print(f"Error al crear o eliminar el canal: {e}")
            
@tasks.loop(minutes=5)  # Ejecutar esta tarea cada 10 minutos
async def cleanup_empty_channels():
    guild = bot.get_guild(747562087319863417)  # Reemplaza YOUR_GUILD_ID con el ID de tu servidor
    categorias = []
    category = discord.utils.get(guild.categories, id=1243086267886080101)
    categoria2 = discord.utils.get(guild.categories, id=1243086459041218602)
    categoria4 = discord.utils.get(guild.categories, id=1233665706566881361)
    categoria5 = discord.utils.get(guild.categories, id=1241199946179416154)
    
    categorias.append(category)
    categorias.append(categoria2)
    categorias.append(categoria4)
    categorias.append(categoria5)
    
    for categoria in categorias:
        if categoria is not None:
            for channel in categoria.voice_channels:
                if len(channel.members) == 0:
                    try:
                        await channel.delete()
                    except Exception as e:
                        print(f"Error al eliminar el canal: {e}")
@bot.event
async def on_message(message: discord.Message):
    if message.guild is not None and message.guild.id == 747562087319863417:
        if message.author.bot:
            if message.author.id == 1239022005957951498:
                pass
            else:
                return
        if message.author.id == 276060004262477825:
            return

        try:
            print(f"Mensaje recibido: {message.content} de {message.author} con ID: {message.author.id}")
        except UnicodeEncodeError:
            print("Mensaje recibido contiene caracteres no imprimibles.")
        if "mala" in message.content and "admin" in message.content:
            destinatarios = [831964731182678056, 704115097047662653]
            for destinatario in destinatarios:
                await message.channel.send("<@831964731182678056> <@704115097047662653>")
                user = await bot.fetch_user(destinatario)
                embed = discord.Embed(title=f"Mensaje de advertencia. Usuario: {message.author.global_name}", description=f"{message.content}.", color=discord.Color.red(), timestamp=message.created_at)
                embed.set_footer(text=f"Mensaje enviado por {message.author.name}#{message.author.name} en {message.channel}")
                await user.send(embed=embed)
        
        if message.author.id == 1239022005957951498:
            nombres_miembros = [member.name for member in message.guild.members]
            nombres = [member.name for member in message.guild.members]
            
            listaCompleta = []
            for nombre in nombres:
                listaCompleta.append(nombre.lower())
            for nombre in nombres_miembros:
                listaCompleta.append(nombre.lower())
            
            message.content = message.content.replace(":", ": ")
            message.content = message.content.replace("@", "")
            mensaje_separado = message.content.split()
            mensaje_separado = [palabra.lower() for palabra in mensaje_separado]
            
            canal = discord.utils.get(message.guild.channels, id=1238023303382175795)
            try:
                discordU = difflib.get_close_matches("discord", mensaje_separado, n=1)
                id = difflib.get_close_matches(mensaje_separado[mensaje_separado.index(discordU[0])+1].replace("@", ""), listaCompleta, n=1)
                usuario = discord.utils.get(message.guild.members, name=id[0])
            except:
                discordU = None
                usuario = None

            if discordU and usuario:
                try:
                    if usuario is not None:
                        user = await bot.fetch_user(usuario.id)
                        embed = discord.Embed(title="Registro", description=f"{message.content}", color=discord.Color.green())
                        await canal.send(f"Se intentó buscar al autor del registro.... Coincidencia mas cercana: {usuario.mention}", embed=embed)
                        try:
                            dm = await user.create_dm()
                            await dm.send(embed=embed)
                        except:
                            await canal.send(f"Se intentó enviar el registro a {user.mention}.")
                    else:
                        embed = discord.Embed(title="Registro", description=f"{message.content}", color=discord.Color.red())                            
                        await canal.send(f"No se encontró al autor en el discord...", embed=embed)
                except Exception as e:
                    await canal.send(f"Ibabot Error Logger: '{e}'")
                finally:
                    await message.delete()
            else:
                try:
                    embed = discord.Embed(title="Registro", description=f"{message.content}", color=discord.Color.red())
                    await canal.send(f"Registro con formato erroneo.", embed=embed)
                except Exception as e:
                    await canal.send(f"Ibabot Error Logger: '{e}'")
                finally:
                    await message.delete()

        if "discord.com/" in message.content or "steamcommunity.com/gift" in message.content or "http://" in message.content or "https://" in message.content or "discord.gg/" in message.content:
            # validar los roles del usuario para evitar que los administradores sean muteados
            if message.author.guild_permissions.administrator:
                return
            equipoTrabajo = discord.utils.get(message.guild.roles, id=1217353750528790659)
            if equipoTrabajo in message.author.roles:
                return
            autor = message.author
            canal = discord.utils.get(message.guild.channels, id=1239589131269705811)
            embed = discord.Embed(title="Registro", description=f"Se detectó posible scam... \n Mensaje: ||{message.content}|| | Usuario: {autor.mention}", color=discord.Color.red())
            await message.delete()
            if "http://" in message.content or "https://" in message.content and not "discord.gg/" in message.content and not "steamcommunity.com/gift" in message.content:
                if message.channel.id in canalesPermitidos:
                    await autor.timeout(discord.utils.utcnow() + datetime.timedelta(seconds=30), reason="ENLACE DETECTADO. Por precaución serás muteado 1 minuto.")
                    await message.channel.send(f"{message.author.mention} ha sido aislado temporalmente por enviar un enlace | Precaución.")
                    await message.author.send("Has sido muteado temporalmente por enviar un enlace. En caso de ser un enlace necesario usa **/link**.")
            else:
                await canal.send(f"Advertencia de SCAM o SPAM <@&1217353750528790659>", embed=embed)
                await autor.timeout(discord.utils.utcnow() + datetime.timedelta(minutes=10), reason="Cuenta probablemente Hackeada.")
                await message.channel.send(f"{message.author.mention} ha sido aislado temporalmente por posible SCAM.")
                        
        if message.channel.id == 1123771810928930826:
            await message.channel.send(f"{message.author.mention} No supo usar un simple /confesion. Ahora lo funamos. Su confesión era: `{message.content}`. ||Cuidado con usar el /confesión de nekotina porque me los soleo a todos||")
        
    if message.channel.type == discord.ChannelType.private:
        if message.author.bot:
            return
        print(f"Mensaje recibido en MD: {message.content} de {message.author} con ID: {message.author.id}")
        administrador = bot.get_user(831964731182678056)
        if message.author.id != 831964731182678056:
            await administrador.send(f"Mensaje recibido de {message.author.mention}: {message.content}. Hora: {message.created_at}")
    await bot.process_commands(message)
    
    if bot.user.mentioned_in(message):
        if message.mention_everyone:
            return
        pregunta = message.content.replace(f"<@!{bot.user.id}>", "")
        model = genai.GenerativeModel('models/gemini-pro')
        
        prompt = f"Eres un bot asistente de la administración de una comunidad llamada 'Ibarrolos', tu creador es Kike Gallardo, tu comportamiento debe ser algo indiferente y seco. Además de que al recibir preguntas con un ambiente hostil o de caracter sarcástico, responderás en ese mismo tono. responde a la pregunta: {pregunta}"
        respuesta_texto = model.generate_content(prompt)
        try:
            if "Error al obtener respuesta" in respuesta_texto:
                await message.channel.send("No puedo responder a esa pregunta por algún motivo...")
            else:
                await message.channel.send(f"**{respuesta_texto.text}**")
        except:
            await message.channel.send("No puedo responder ahora mismo. Lo siento.")
    
    if message.channel.id == 1245855533114720308:
        nuevoCanal = discord.utils.get(message.guild.channels, id=1246595583544922182)
        await message.delete()
        await nuevoCanal.send(content=f"**Participante nuevo:** {message.author.mention} | **MC ID:** {message.content}")
    
    if message.channel.id == 1242862376613576855:
        try:
            sugerencia = discord.Embed(title=f"Nueva sugerencia de: {message.author.name}", description=f">>> {message.content}", color=discord.Color.green())
            sugerencia.set_footer(text=f"Usuario: {message.author.id}")
            sugerencia.set_author(name=message.author.name)
            sugerencia.set_thumbnail(url=message.author._avatar)
            sugerenciaEnviada: discord.message = await message.channel.send(embed=sugerencia)
            await sugerenciaEnviada.add_reaction("✅")
            
            await sugerenciaEnviada.add_reaction("❌")
            hilo = await sugerenciaEnviada.create_thread(name=f"Sugerencia de {message.author.name}", auto_archive_duration=1440)
            await message.delete()
        except Exception as e:
            await message.channel.send(f"Tuve un problema al enviar la sugerencia... Error: {e}") 

@bot.event
async def on_member_join(member):
    canal = discord.utils.get(member.guild.channels, id=1123762752591233024)
    embed = discord.Embed(title="Bienvenid@!", description=f"Hola! {member.mention} Bienvenido al servidor, contigo somos {len(member.guild.members)} ¡Esperamos que te diviertas en {member.guild.name}! ★", color=discord.Color.green())
    embed.set_image(url="https://i.pinimg.com/originals/e0/6c/ad/e06cad869e8b19c426c2c3cec414fe2e.gif")
    print(f"Nuevo miembro: {member.name}")
    await canal.send(embed=embed)

# Iniciar la tarea en segundo plano cuando el bot esté listo
@bot.event
async def on_ready():
    cleanup_empty_channels.start()

@bot.event
async def on_delete(message):
    id_eliminada = message.id
    if id_eliminada in message_ids_esperados:
        message_ids_esperados.remove(id_eliminada)
        await refrescarDatos(message_ids_esperados)
    
# Ejecuta el bot
cargarDatos()
bot.run(DISCORD_TOKEN)