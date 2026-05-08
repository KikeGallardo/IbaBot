import discord
from discord.ext import commands, tasks
from discord import app_commands, Interaction
from discord import PermissionOverwrite
import google.generativeai as genai
import os
import asyncio
import io
import random
from diccionariosBot import *
import datetime
from PIL import Image
import base64
import requests
from IbaModales import *
import re
import json
from renombrar import *

message_ids_esperados = []
class BotIba(commands.Cog):
    def __init__(self, bot, token, gemini_token):
        self.bot = bot
        self.token = token
        self.gemini_token = gemini_token
        self.canalesPermitidos = []
        self.channel_context = {}  
        self.max_context_messages = 3
        self.iaActivada = True
        self.autorespuestas = {}

        # Configura la API de GenAI
        genai.configure(api_key=self.gemini_token)

        

    @commands.Cog.listener()
    async def on_ready(self):
        print(f"BotIba está listo. Versión: {discord.__version__}")
        await self.cargarDatos()
        self.autorespuestas = await self.cargar_respuestas()
        print(f"Autorespuestas cargadas: {len(self.autorespuestas)}")
        self.cleanup_empty_channels.start()
        await self.bot.change_presence(activity=discord.Activity(name="Jugando Valorant", url="https://discord.gg/vy8cSX6Wx2", type=discord.ActivityType.competing, details="Acompañame!"))

    async def cargar_respuestas(self):
        if os.path.exists("autorespuestas.json"):
            with open("autorespuestas.json", "r", encoding="utf-8") as f:
                return json.load(f)
        return {}
    
    def guardar_respuestas(self):
        with open("autorespuestas.json", "w", encoding="utf-8") as f:
            json.dump(self.autorespuestas, f, indent=4, ensure_ascii=False)
        
    async def cargarDatos(self):
        try:
            with open("datosGuardados.txt", "r") as file:
                for line in file:
                    message_ids_esperados.append(int(line))
        except FileNotFoundError as e:
            print(f"No se encontró el archivo de datos guardados. {e} la ruta actual es: {os.getcwd()}")
        except Exception as e:
            print(f"Error al cargar los datos guardados: {e}")

    async def verificarMensajeKike(self, messagescrap: discord.Message):
        message = messagescrap.content.replace("<@1321728047795404881>", "")
        message = message.strip()
        try:

            objetivo = messagescrap.mentions[1]
            canal = objetivo.voice.channel
            message = message.replace(objetivo.mention, "")
        except:
            objetivo = None
            canal = None

        print(f"{message}")
        if "borra la conversación" == message:
            canal_id = messagescrap.channel.id
            await messagescrap.reply("Historial de conversación borrado.")
            if canal_id in self.channel_context:
                self.channel_context[canal_id] = []
                return True
        if "desactivate" == message:
            self.iaActivada = False
            await messagescrap.reply("IA desactivada.")
            return True
        if "activate" == message:
            self.iaActivada = True
            await messagescrap.reply("IA activada.")
            return True
        if "mutea a todos" == message:
            if not await self.verificarCanalDeVoz(messagescrap):
                await messagescrap.reply("No estás en un canal de voz.", mention_author=False)
                return True
            await messagescrap.reply("Todos los miembros muteados.", mention_author=False)
            for member in messagescrap.channel.members:
                await member.edit(mute=True)
            return True
        if "desmutea a todos" == message:
            if not await self.verificarCanalDeVoz(messagescrap):
                await messagescrap.reply("No estás en un canal de voz.", mention_author=False)
                return True
            await messagescrap.reply("Todos los miembros desmuteados.", mention_author=False)
            for member in messagescrap.channel.members:
                await member.edit(mute=False)
            return True
        if "mutea a" in message:
            if not await self.verificarCanalDeVoz(messagescrap):
                await messagescrap.reply("No estás en un canal de voz.", mention_author=False)
                return True
            await objetivo.edit(mute=True)
            await messagescrap.reply(f"{member.mention} muteado.", mention_author=False)
            return True
        if "mutea el canal de " == message:
            if canal is None:
                await messagescrap.reply(f"{objetivo.mention} no está en un canal de voz.", mention_author=False)
                return True
            await messagescrap.reply(f"Canal de {objetivo.mention} muteado.", mention_author=False)
            for member in canal.members:
                await member.edit(mute=True)
            return True
        if "desmutea el canal de " == message:
            if canal is None:
                await messagescrap.reply(f"{objetivo.mention} no está en un canal de voz.", mention_author=False)
                return True
            await messagescrap.reply(f"Canal de {objetivo.mention} desmuteado.", mention_author=False)
            for member in canal.members:
                await member.edit(mute=False)
            return True
    
    async def verificarCanalDeVoz(self, messagescrap: discord.Message):
        if messagescrap.author.voice is not None:
            if messagescrap.author.voice.channel is not None:
                if messagescrap.author.voice.channel:
                    return True
        return False
            

    async def refrescarDatos(self, nuevosDatos):
        try:
            with open("datosGuardados.txt", "a") as file:
                for message_id in nuevosDatos:
                    file.write(f"{message_id}\n")
                file.close()
        except Exception as e:
            print(f"Error al refrescar los datos guardados: {e}")

    # Función para verificar el rol permitido
    def tiene_rol_permiso(self, interaccion):
        usuarios_permitidos = [831964731182678056, 698790817925431418]
        if isinstance(interaccion, Interaction):
            interaccion = interaccion.user.id
        if interaccion in usuarios_permitidos:
            return True
        return False
    
    @commands.command()
    async def sync(self, ctx):
        print("Sincronizando...")
        if ctx.author.id == 831964731182678056:
            await self.bot.tree.sync()
            await ctx.send('Arbol de comandos actualizado.')
        else:
            await ctx.send('Debes ser administrador para sincronizarlo!')

    @app_commands.command(
        name="boton_con_reaccion",
        description="Crea un mensaje que asigna un rol al usarse mediante un emoji",
    )
    async def boton_con_reaccion(self, Interaction: Interaction, mensaje: str, titulo: str = "Aviso", color: str = "0x0000FF"):
        
        if not self.tiene_rol_permiso(Interaction.user.id):
            await Interaction.response.send_message("Acceso denegado.", ephemeral=True)
            return

        await Interaction.response.defer(thinking=True, ephemeral=True)

        try:
            nuevas_ids = []
            
            descripcion_con_saltos = mensaje.replace("\\n", "\n")
            try:
                embed = discord.Embed(title=titulo, description=descripcion_con_saltos, color=int(color, 16))
            except:
                embed = discord.Embed(description=descripcion_con_saltos, color=int(color, 16))
            message = await Interaction.channel.send(embed=embed)            
            await message.add_reaction("✅")
            nuevas_ids.append(message.id)
            await self.refrescarDatos(nuevas_ids)
            await Interaction.followup.send(content="Botón con reacción creado correctamente.", ephemeral=True)
        except Exception as e:
            await Interaction.followup.send(content=f"Error al crear el botón con reacción: {e}", ephemeral=True)

    @app_commands.command(
        name="asignar_rol_reacciones",
        description="Asigna un rol a los usuarios que reaccionaron a un mensaje",
    )
    async def asignar_rol_reacciones(self, interaccion: Interaction, mensaje_id: str, rol_id: str):
        if not self.tiene_rol_permiso(interaccion.user.id):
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

    @app_commands.command(
        name="link",
        description="Envía un link",
    )
    async def enviar_link(self, Interaction: Interaction, link: str):
        try:
            await Interaction.response.send_message(link)
        except Exception as e:
            await Interaction.followup.send(content=f"Error al enviar el link: {e}")
        
    @app_commands.command(
        name="msg",
        description="Envía un msg",
    )
    async def enviar_mensaje(self, Interaction: Interaction, msg: str):
        if not self.tiene_rol_permiso(Interaction.user.id):
            await Interaction.response.send_message("Acceso denegado.")
            return
        try:
            channel = Interaction.channel
            await Interaction.response.send_message("Enviado.", ephemeral = True)
            await channel.send(msg)
        except:
            await Interaction.response.send_message("Error al enviar el mensaje.")

    @app_commands.command(
        name="enviaraviso",
        description="Envía un aviso a los canales que se especifiquen",
    )
    async def enviaraviso(self, Interaction: Interaction):
        
        if not self.tiene_rol_permiso(Interaction.user.id):
            await Interaction.response.send_message("Acceso denegado.")
            return
        
        await Interaction.response.defer(thinking=True, ephemeral=True)
        
        try:
            InteractionUser = Interaction.user

            # El bot envía un mensaje al usuario que ejecutó el comando por privado para solicitar la información del aviso
            InteractionUserDM = await InteractionUser.create_dm()
            await InteractionUserDM.send(f"Estás a punto de enviar un aviso masivo, escribe a continuación el mensaje.")
            def check(m):
                return m.author == InteractionUser and m.channel == InteractionUserDM
            
            aviso_respuesta = await self.bot.wait_for('message', check=check, timeout=600)  # Espera por 10 minutos
            aviso_mensaje = aviso_respuesta.content

            await InteractionUserDM.send(f"Mensaje recibido. Ahora, coloca la ID de la categoría a la que se enviará el aviso.")
            categoria_respuesta = await self.bot.wait_for('message', check=check, timeout=600)  # Espera por 5 minutos
            categoria_id = int(categoria_respuesta.content)
            categoria = discord.utils.get(Interaction.guild.categories, id=categoria_id)

            consEmbed = await InteractionUserDM.send(f"Categoría recibida. ¿Quieres que sea en un Embed? Reacciona ✅ para sí o ❌ para no.")
            await consEmbed.add_reaction('✅')
            await consEmbed.add_reaction('❌')
            def check_reaction(reaction, user):
                return user == InteractionUser and str(reaction.emoji) in ['✅', '❌'] and reaction.message.channel == InteractionUserDM
            reaction, user = await self.bot.wait_for('reaction_add', check=check_reaction, timeout=300)  # Espera por 5 minutos
            if str(reaction.emoji) == '✅':
                embed = True
                tituloEnmbed = await InteractionUserDM.send(f"Escribe el título del embed.")
                titulo_respuesta = await self.bot.wait_for('message', check=check, timeout=600)  # Espera por 10 minutos
                titulo = titulo_respuesta.content
            else:
                embed = False

            consExtra = await InteractionUserDM.send(f"Configuración recibida. ¿Quieres añadir un mensaje extra? reacciona ✅ para sí o ❌ para no.")
            await consExtra.add_reaction('✅')
            await consExtra.add_reaction('❌')
            reaction, user = await self.bot.wait_for('reaction_add', check=check_reaction, timeout=300)  # Espera por 5 minutos
            if str(reaction.emoji) == '✅':
                extra = await InteractionUserDM.send(f"Escribe el mensaje extra que quieres añadir.")
                extra_respuesta = await self.bot.wait_for('message', check=check, timeout=600)  # Espera por 10 minutos
                extra = extra_respuesta.content
            else:
                extra = False

            consReact = await InteractionUserDM.send(f"Configuración recibida. ¿Quieres que los mensajes tengan reacción? reacciona ✅ para sí o ❌ para no.")
            await consReact.add_reaction('✅')
            await consReact.add_reaction('❌')
            reaction, user = await self.bot.wait_for('reaction_add', check=check_reaction, timeout=300)  # Espera por 5 minutos
            if str(reaction.emoji) == '✅':
                reaccion = True
            else:
                reaccion = False

            consRol = await InteractionUserDM.send(f"Configuración recibida. ¿Quieres mencionar algún rol? reacciona ✅ para sí o ❌ para no.")
            await consRol.add_reaction('✅')
            await consRol.add_reaction('❌')
            reaction, user = await self.bot.wait_for('reaction_add', check=check_reaction, timeout=300)  # Espera por 5 minutos
            if str(reaction.emoji) == '✅':
                mencionar_rol = True
            else:
                mencionar_rol = False

            if mencionar_rol:
                rol_mencion = await InteractionUserDM.send(f"Escribe la ID del rol que quieres mencionar.")
                rol_respuesta = await self.bot.wait_for('message', check=check, timeout=300)  # Espera por 5 minutos
                rol_id = int(rol_respuesta.content)
                rol = discord.utils.get(Interaction.guild.roles, id=rol_id)
                rolMencion = f"{rol.mention}\n{aviso_mensaje}"

            canales = categoria.text_channels
            channel_counter = 0
            nuevalista = []
            for channel in canales:
                if embed:
                    aviso_mensaje_con_saltos = aviso_mensaje.replace("\\n", "\n")
                    mensajeembed = discord.Embed(title=titulo, description=aviso_mensaje_con_saltos, color=discord.Color.blue())
                    if extra:
                        message = await channel.send(extra, embed=mensajeembed)
                        if mencionar_rol:
                            message = await channel.send(rolMencion, embed=mensajeembed)
                    else:
                        if mencionar_rol:
                            message = await channel.send(rolMencion, embed=mensajeembed)
                        message = await channel.send(embed=mensajeembed)
                    if reaccion:
                        nuevalista.append(message.id)
                        await message.add_reaction("✅")
                else:
                    if mencionar_rol:
                        message = await channel.send(f"{aviso_mensaje}\n{rolMencion}")
                    else:
                        message = await channel.send(aviso_mensaje)
                channel_counter += 1
            await self.refrescarDatos(nuevalista)
            await Interaction.followup.send(f"Aviso enviado a {channel_counter} canales de la categoría {categoria.name}.", ephemeral=True)

        except asyncio.TimeoutError:
            await asyncio.sleep(5)
            await Interaction.followup.send("Tiempo de espera agotado. No se envió ningún aviso.")
            return

    @app_commands.command(
        name="borrar_ultimo_mensaje",
        description="Borrar el último mensaje enviado a varios canales",
    )
    async def borrar_ultimo_mensaje(self, Interaction: Interaction, canales: str, start: int, end: int):
        
        if not self.tiene_rol_permiso(Interaction.user.id):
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
                if last_message.author.id == self.bot.user.id:
                    await last_message.delete()
                    channel_counter += 1

    @app_commands.command(
        name="crearcanales",
        description="Crear varios canales",
    )
    async def crearcanales(self, Interaction: Interaction, nombres: str, start: int, end: int):
        
        if not self.tiene_rol_permiso(Interaction.user.id):
            await Interaction.response.send_message("Acceso denegado.")
            return

        contador = 0

        await Interaction.response.send_message(f'Iniciando creación de canales, indica la ID de la categoria para crearlos', ephemeral=True)
        def check(m):
            return m.author == Interaction.user and m.channel == Interaction.channel
        categoria_respuesta = await self.bot.wait_for('message', check=check, timeout=600)  # Espera por 10 minutos
        categoriaID = categoria_respuesta.content
        await categoria_respuesta.delete()

        try:
            categoria = None
            categoria = discord.utils.get(Interaction.guild.categories, id=int(categoriaID))
            await Interaction.followup.send(f'Canales se crearán en la categoría {categoria.name}.')
            for i in range(start, end+1):
                if contador >= 50:
                    nuevaCategoria = await Interaction.guild.create_category(name=f'Canales {nombres} {contador//50 + 1}')
                    categoria = nuevaCategoria
                    contador = 0
                await Interaction.guild.create_text_channel(name=f'{nombres}{i}', category=categoria)
                contador += 1
            await Interaction.followup.send(f'Canales con nombre {nombres} creados correctamente.')
        except Exception as e:
            await Interaction.followup.send(f'Error al crear los canales: {e}')

    @app_commands.command(
        name="am",
        description="añadir miembro a un canal con su ID",
    )
    async def anadir_miembro(self, Interaction, member: discord.Member, miembro2: discord.Member = None, miembro3: discord.Member = None, miembro4: discord.Member = None, miembro5: discord.Member = None):
        
        if not self.tiene_rol_permiso(Interaction):
            await Interaction.response.send_message("Acceso denegado.")
            return
        
        await Interaction.response.defer(thinking=True)
        try:
            channel = Interaction.channel
            if channel is None:
                await Interaction.followup.send('Canal no encontrado.')
                return
            if isinstance(channel, discord.VoiceChannel):
                await Interaction.followup.send('Este comando solo funciona en canales de texto.')
                return
            if member:
                await channel.set_permissions(member, read_messages=True)
                await Interaction.followup.send(f'{member.mention} añadido al canal correctamente.')
            if miembro2:
                await channel.set_permissions(miembro2, read_messages=True)
                await Interaction.followup.send(f'{miembro2.mention} añadido al canal correctamente.')
            if miembro3:
                await channel.set_permissions(miembro3, read_messages=True)
                await Interaction.followup.send(f'{miembro3.mention} añadido al canal correctamente.')
            if miembro4:
                await channel.set_permissions(miembro4, read_messages=True)
                await Interaction.followup.send(f'{miembro4.mention} añadido al canal correctamente.')
            if miembro5:
                await channel.set_permissions(miembro5, read_messages=True)
                await Interaction.followup.send(f'{miembro5.mention} añadido al canal correctamente.')
            return
        except Exception as e:
            await Interaction.followup.send(f"Error al añadir miembros al canal: {e}")
            return

    @app_commands.command(
        name="eliminar_miembro",
        description="Eliminar miembro de un canal con su ID",
    )
    async def rm(self, Interaction: Interaction, member: discord.Member):
        
        if not self.tiene_rol_permiso(Interaction.user.id):
            await Interaction.response.send_message("Acceso denegado.")
            return
        
        await Interaction.response.defer(thinking=True)
        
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
        
    @app_commands.command(
        name="eliminar_canales",
        description="Eliminar varios canales",
    )
    async def eliminarcanales(self, Interaction: Interaction, nombre_de_los_canales: str, start: int, end: int):
        
        if not self.tiene_rol_permiso(Interaction.user.id):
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

    @app_commands.command(
        name="addrespuesta",
        description="Añadir una nueva palabra clave y su respuesta asociada"
    )
    async def addrespuesta(self, Interaction: Interaction, palabra: str, respuesta: str):

        if not self.tiene_rol_permiso(Interaction.user.id):
            await Interaction.response.send_message("Acceso denegado.")
            return
        try:
            await Interaction.response.defer(thinking=True)
            self.autorespuestas[palabra.lower()] = respuesta
            self.guardar_respuestas()
            await Interaction.followup.send(f"✅ Autorespuesta añadida: **{palabra}** → {respuesta}")
        except Exception as e:
            await Interaction.followup.send(f"❌ Error al añadir la autorespuesta: {e}")

    @app_commands.command(
        name="delrespuesta",
        description="Eliminar una palabra clave y su respuesta asociada"
    )
    async def delrespuesta(self, Interaction: Interaction, palabra: str):
        if not self.tiene_rol_permiso(Interaction.user.id):
            await Interaction.response.send_message("Acceso denegado.")
            return
        try:
            await Interaction.response.defer(thinking=True)
            if palabra.lower() in self.autorespuestas:
                del self.autorespuestas[palabra.lower()]
                self.guardar_respuestas()
                await Interaction.followup.send(f"✅ Autorespuesta eliminada: **{palabra}**")
            else:
                await Interaction.followup.send(f"❌ No se encontró la autorespuesta para: **{palabra}**")
        except Exception as e:
            await Interaction.followup.send(f"❌ Error al eliminar la autorespuesta: {e}")

    @app_commands.command(
        name="embed",
        description="Crea un mensaje embed personalizado",
    )
    async def crearembed(self, Interaction:Interaction, titulo: str, descripcion: str, extra: str = None, color: str = "0x0000FF"):
        
        if not self.tiene_rol_permiso(Interaction.user.id):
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

    @app_commands.command(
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
            
    @app_commands.command(
        name="obtener_miembros",
        description="Extrae los usuarios que hablaron en un canal",
    )
    async def lista_usuarios(self, Interaction: Interaction):
        
        if not self.tiene_rol_permiso(Interaction.user.id):
            await Interaction.response.send_message("Acceso denegado.")
            return
        
        usuariosparciales = []
        usuarioscompletos = []
        iteraciones = 0
        
        await Interaction.response.defer(thinking=True, ephemeral=True)
        async for message in Interaction.channel.history(limit=300):
            channel = Interaction.channel
            if message.author not in usuariosparciales and not message.author.botIba:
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

    @app_commands.command(
        name="guardar_copia",
        description="Da un rol específico a un miembro.",
    )
    async def guardarCopia(self, interaction: Interaction, channel_id: str):
        await interaction.response.defer(thinking=True, ephemeral=True)

        channel = self.bot.get_channel(int(channel_id))    
        send_channel_id = 1123769509866651770
        send_channel = self.bot.get_channel(send_channel_id)
        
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

    @app_commands.command(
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

    @app_commands.command(
        name="iba_banana",
        description="Mira cuanto mide tu banana",
    )
    async def iba_banana(self, Interaction: Interaction):
        medidaRandom = random.randint(1, 40)
        mEmbed = discord.Embed(title="", description=f"## ¡Increible! 🍌 \nA {Interaction.user.mention} le mide {medidaRandom} cm la banana", color=discord.Color.orange())
        mEmbed.set_image(url="https://images-ext-1.discordapp.net/external/ywUzO838uF66iFgri7ikbwVd_xD6k3flMWfy-mGQ9Iw/https/cdn.nekotina.com/res/menus/banana.png?format=webp&quality=lossless&width=700&height=700")
        await Interaction.response.send_message(embed=mEmbed)

    @app_commands.command(
        name="bola_magica",
        description="Hazle una pregunta a la bola mágica",
    )
    async def bola_magica(self, Interaction: Interaction, pregunta: str):
        respuesta = random.choice(respuestasMagicas)
        pensamiento = random.choice(pensamientoMagico)
        mensaje = await Interaction.response.send_message(f"> **{Interaction.user.name}**: {pregunta}\n🤔 {pensamiento}")
        await asyncio.sleep(delay=4)
        await Interaction.edit_original_response(content=f"> **{Interaction.user.name}**: {pregunta}\n🔮 {respuesta}")
        
    @app_commands.command(
        name="timeout",
        description="Mutea a un miembro por un tiempo determinado",
    )
    async def timeout(self, Interaction: Interaction, miembro: discord.Member, segundos: int = None, minutos: int = None, razon: str = None):
        if not self.tiene_rol_permiso(Interaction.user.id):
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

    @app_commands.command(
        name="md",
        description="Envía un mensaje directo a un miembro",
    )
    async def mensaje_directo(self, Interaction: Interaction, miembro: discord.Member, mensaje: str):
        if not self.tiene_rol_permiso(Interaction.user.id):
            await Interaction.response.send_message("Acceso denegado.")
            return
        
        await Interaction.response.defer(thinking=True, ephemeral=True)
        
        administrador = self.bot.get_user(831964731182678056)
        try:
            await miembro.send(mensaje)
            await administrador.send(f"Mensaje enviado a {miembro.mention} correctamente. Mensaje: {mensaje}")
            await asyncio.sleep(5)
            await Interaction.followup.send(f"Mensaje enviado a {miembro.mention} correctamente.", ephemeral=True)
        except:
            await asyncio.sleep(5)
            await Interaction.followup.send(f"No se pudo enviar el mensaje a {miembro.mention}.", ephemeral=True)

    @app_commands.command(
        name="renombrar",
        description="Renombra un canal",
    )
    async def renombrar(self, Interaction: Interaction, nombre: str):
        if not self.tiene_rol_permiso(Interaction.user.id):
            if Interaction.channel.category.id == 123:
                pass
            await Interaction.response.send_message("Acceso denegado.")
            return
        
        await Interaction.response.defer(thinking=True, ephemeral=True)
        canal = Interaction.channel
        await canal.edit(name=nombre)
        
        await asyncio.sleep(5)
        await Interaction.followup.send(f"Canal renombrado a {nombre} correctamente.", ephemeral=True)

    @app_commands.command(
        name="limpiar_rol",
        description="Elimina un rol de todos los miembros",
    )
    async def limpiar_rol(self, Interaction: Interaction, rol: discord.Role):
        if not self.tiene_rol_permiso(Interaction.user.id):
            await Interaction.response.send_message("Acceso denegado.")
            return
        
        await Interaction.response.defer(thinking=True, ephemeral=True)
        for miembro in rol.members:
            await miembro.remove_roles(rol)
        
        await asyncio.sleep(5)
        await Interaction.followup.send(f"Rol {rol.name} eliminado de todos los miembros correctamente.", ephemeral=True)
        
    @app_commands.command(
        name="clonar_categoria",
        description="Comando para clonar una categoría completa",
    )
    async def clonar_categoria(self, Interaction: Interaction, idc: str = None):
        if not self.tiene_rol_permiso(Interaction.user.id):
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

    @app_commands.command(
            name="eliminar_categoria",
            description="Comando para eliminar una categoría completa",
    )
    async def eliminar_categoria(self, Interaction: Interaction, idc: str = None):
        if not self.tiene_rol_permiso(Interaction.user.id):
            await Interaction.response.send_message("Acceso denegado.")
            return
        
        await Interaction.response.defer(thinking=True, ephemeral=True)
        try:
            category = discord.utils.get(Interaction.guild.categories, id=int(idc))
            if category is None:
                await Interaction.followup.send(f'La categoría no existe.')
                return
            
            for channel in category.channels:
                await channel.delete()
            await category.delete()
            
            await asyncio.sleep(5)
            await Interaction.followup.send(f'Categoría {category.name} eliminada correctamente.')
        except:
            await Interaction.followup.send("Error al eliminar la categoría.")

    @app_commands.command(
            name="crear_torneo",
            description="Comando para crear un torneo completo",
    )
    async def setup_torneo(self, Interaction: Interaction, id_categoria: str, nombre_torneo: str):
        if not self.tiene_rol_permiso(Interaction.user.id):
            await Interaction.response.send_message("Acceso denegado.")
            return
        guild = Interaction.guild
        categoria = discord.utils.get(guild.categories, id=int(id_categoria))

        await Interaction.response.defer(thinking=True)
        # Crea un hilo en el mensaje para enviar todos los faltantes
        thread = await Interaction.channel.create_thread(name=f"Configurando torneo: {nombre_torneo}", auto_archive_duration=60)
        print(f"Buscando categoría: {id_categoria}") # Mira tu consola
        categoria = discord.utils.get(guild.categories, id=int(id_categoria))
        contador = 0

        if not categoria:
            print("No se encontró la categoría")
            return await Interaction.followup.send("❌ ID de categoría inválido.")

        print(f"Categoría encontrada: {categoria.name}. Iniciando bucle...")

        for num, miembros in DATOS_TORNEO.items():
            try:
                print(f"Creando canal y rol para Equipo {num} con miembros: {', '.join(miembros)}")
                nombre_rol = f"Equipo {num} - {nombre_torneo}"
                rol = await guild.create_role(name=nombre_rol, color=discord.Color.gold())

                rol_admin = guild.get_role(1217353750528790659)
                print(f"Permisos para el rol: {nombre_rol} - Admin encontrado: {bool(rol_admin)}")
                permisos = {
                    guild.default_role: discord.PermissionOverwrite(view_channel=False),
                    rol: discord.PermissionOverwrite(view_channel=True, send_messages=True, connect=True),
                    guild.me: discord.PermissionOverwrite(view_channel=True)
                }
                if rol_admin:
                    permisos[rol_admin] = discord.PermissionOverwrite(view_channel=True, manage_channels=True)

                nombre_canal = f"equipo-{num}"
                if contador >= 50:
                    nuevaCategoria = await guild.create_category(name=f'Equipos {nombre_torneo} {contador//50 + 1}')
                    categoria = nuevaCategoria
                    contador = 0
                await guild.create_text_channel(nombre_canal, category=categoria, overwrites=permisos)
                print(f"✅ Canal y Rol creados para Equipo {num}")
                contador += 1

                miembros_faltantes = []
            
                for tag in miembros:
                    try:
                        # Normalizamos el tag del Excel a minúsculas y quitamos espacios
                        tag_limpio = tag.lower().strip()
                        
                        # Buscamos de forma exhaustiva en la caché de miembros
                        member = discord.utils.find(
                            lambda m: tag_limpio in [
                                m.name.lower(), 
                                m.display_name.lower(), 
                                (m.nick.lower() if m.nick else None)
                            ], 
                            guild.members
                        )
                        
                        if member:
                            await member.add_roles(rol)
                            print(f"   + {tag} añadido (encontrado como {member.name}).")
                        else:
                            miembros_faltantes.append(tag)
                            
                    except Exception as e:
                        print(f"   ❌ Error con {tag}: {e}")
                        miembros_faltantes.append(tag)

                if miembros_faltantes:
                    # Usamos un mensaje que se borra solo para no saturar
                    await thread.channel.send(f"⚠️ **Equipo {num}**: Faltan `{', '.join(miembros_faltantes)}`")

                # Aumentamos un poco el tiempo de espera para evitar el bloqueo de Discord
                await asyncio.sleep(2) 

            except Exception as e:
                print(f"❌ Error crítico en Equipo {num}: {e}")

        await thread.channel.send(f"🏁 **¡Proceso terminado!** Se han configurado {len(DATOS_TORNEO)} equipos.")

    @app_commands.command(
    name="limpiar_roles_torneo",
    description="Borra exclusivamente los roles creados para un torneo específico",
    )
    async def limpiar_roles_torneo(self, Interaction: discord.Interaction, nombre_torneo: str):
        if not self.tiene_rol_permiso(Interaction.user.id):
            await Interaction.response.send_message("Acceso denegado.")
            return
        # 1. Defer para evitar que la aplicación "no responda" durante el borrado masivo
        await Interaction.response.defer(thinking=True)
        
        guild = Interaction.guild
        roles_borrados = 0
        errores = 0

        # Definimos el sufijo que pusimos al crear los roles: " - Nombre del Torneo"
        sufijo_objetivo = f"- {nombre_torneo}"

        for role in guild.roles:
            # Filtramos: que el nombre termine con el sufijo y que empiece con "Equipo "
            if role.name.endswith(sufijo_objetivo) and role.name.startswith("Equipo "):
                try:
                    await role.delete(reason=f"Limpieza de torneo: {nombre_torneo}")
                    roles_borrados += 1
                except discord.Forbidden:
                    print(f"❌ Error: El bot no tiene permisos para borrar el rol {role.name}")
                    errores += 1
                except Exception as e:
                    print(f"❌ Error inesperado con el rol {role.name}: {e}")
                    errores += 1

        # 2. Respuesta final
        if roles_borrados > 0:
            mensaje = f"✅ Se han eliminado `{roles_borrados}` roles del torneo **{nombre_torneo}**."
            if errores > 0:
                mensaje += f"\n⚠️ No se pudieron borrar `{errores}` roles (revisa la jerarquía del bot)."
        else:
            mensaje = f"❓ No se encontró ningún rol que coincida con el torneo: **{nombre_torneo}**."

        await Interaction.followup.send(mensaje)
    
    @app_commands.command(
        name="cambiar_fuente_categoria",
        description="Comando para cambiar la fuente de una categoría",
    )
    async def cambiar_fuente_categoria(self, Interaction: Interaction, idc: str = None):
        if not self.tiene_rol_permiso(Interaction.user.id):
            await Interaction.response.send_message("Acceso denegado.")
            return

        await Interaction.response.defer(thinking=True, ephemeral=True)
        try:
            category = discord.utils.get(Interaction.guild.categories, id=int(idc))
            if category is None:
                await Interaction.followup.send(f'La categoría no existe.')
                return
            
            for channel in category.channels:
                if isinstance(channel, discord.TextChannel):
                    nuevoNombre = renombrarPalabra(channel.name)
                    await channel.edit(name=nuevoNombre)
                elif isinstance(channel, discord.VoiceChannel):
                    nuevoNombre = renombrarPalabra(channel.name)
                    await channel.edit(name=nuevoNombre)

            categoriaNueva = renombrarPalabra(category.name)
            await category.edit(name=categoriaNueva)
            await Interaction.followup.send(f'Fuente de la categoría {category.name} cambiada correctamente.')
        except Exception as e:
            await Interaction.followup.send(f"Error al cambiar la fuente: {e}")

    @app_commands.command(
        name="amongus",
        description="Comando para botonera de amongus",
    )
    async def amongus(self, interaction: Interaction):
        if not self.tiene_rol_permiso(interaction.user.id):
            await interaction.channel.send("Acceso denegado.")
            return
        
        print(f"Creando mensaje de Among Us...")
        view = AmongUs()
        await interaction.response.send_message("Botonera de Among Us", view=view)
        view.message = await interaction.original_response()
    
    @app_commands.command(
        name="quitar_rol_a_miembro",
        description="Menciona un canal",
    )
    async def quitar_rol_a_miembro(self, Interaction: Interaction, miembro: discord.Member, rol: discord.Role):
        if not self.tiene_rol_permiso(Interaction.user.id):
            await Interaction.response.send_message("Acceso denegado.")
            return
        
        await Interaction.response.defer(thinking=True, ephemeral=True)
        await miembro.remove_roles(rol)
        
        await asyncio.sleep(5)
        await Interaction.followup.send(f"Rol {rol.name} eliminado de {miembro.mention} correctamente.", ephemeral=True)
        
    @commands.command()
    async def md(self, ctx, member: discord.Member, *, message):
        if not self.tiene_rol_permiso(ctx.author.id):
            await ctx.send("Acceso denegado.")
            return
        
        administrador = self.bot.get_user(831964731182678056)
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

    @commands.Cog.listener()
    async def on_raw_reaction_add(self, payload):
        # Comprobar si la reacción añadida es el emoji que estás buscando
        channel = self.bot.get_channel(payload.channel_id)
        if channel and channel.id == 1331915712318672896:
            message = await channel.fetch_message(payload.message_id)
            if message.author.id == 698790817925431418:
                canalRegistro = discord.utils.get(channel.guild.channels, id=1332219019335569408)
                fechayhora = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(int(time.time())))
                await canalRegistro.send(f"Reacción añadida por {payload.member.mention} en el mensaje {message.jump_url}\nFecha: {fechayhora}.")

        if str(payload.emoji) == "✅":
            # Obtener el canal donde está el mensaje
            channel = self.bot.get_channel(payload.channel_id)
            # Obtener el mensaje
            message = await channel.fetch_message(payload.message_id)
            await self.cargarDatos()
            if payload.message_id in message_ids_esperados:
                # Extrae el rol a asignar del mensaje reaccionado
                message_content = message.embeds[0].description
                rolAsignado = message_content.split()[-1]
                rolAsignado = rolAsignado.replace("<@&", "")
                rolAsignado = rolAsignado.replace(">", "")
                rolAsignado = int(rolAsignado)

                # Obtener el miembro que añadió la reacción
                guild = self.bot.get_guild(payload.guild_id)
                member = guild.get_member(payload.user_id)
                
                rol = discord.utils.get(member.guild.roles, id=rolAsignado)

                if rol is not None:
                    if rol in member.roles:
                        print(f"El usuario {member.name} ya tiene el rol {rol.name}")
                    await member.add_roles(rol)
                    print(f"Rol {rol.name} asignado a {member.name}")
                else:
                    print(f"No se encontró ningún rol con el ID {rolAsignado}")
                    
    @commands.Cog.listener()
    async def on_voice_state_update(self, member, _before, after):
        if after.channel is not None:
            print(f"Ingresó al canal de {after.channel.id}")
        torneos = 1233664781588758550
        juegos = 1128429106736930847
        
        categoriaEquipos = 1305690921261862942
        categoriaJuegos = 1407546106858049597

        if after.channel is not None and after.channel.id == torneos or after.channel.id == juegos:
            guild = member.guild
            
            rol_administrador = discord.utils.get(guild.roles, id=1217353750528790659)
            
            overwrites = {
                guild.default_role: discord.PermissionOverwrite(read_messages=True, connect=False),
                rol_administrador: discord.PermissionOverwrite(read_messages=True, connect=True, manage_channels=True, manage_permissions=True),
                member: discord.PermissionOverwrite(connect=True, mute_members=True, manage_channels=True, manage_permissions=True, move_members=True),
            }
            
            # Verifica si es el canal de equipos para ingresar a los usuarios a la categoría de equipos o juegos
            if after.channel.id == torneos:
                maincategory = discord.utils.get(guild.categories, id=categoriaEquipos)
                try:
                    channel = await guild.create_voice_channel(name=f'Equipo: {member.name}', category=maincategory, overwrites=overwrites)
                    await member.move_to(channel)
                except Exception as e:
                    print(f"Error al crear o eliminar el canal: {e}")
            if after.channel.id == juegos:
                maincategory = discord.utils.get(guild.categories, id=categoriaJuegos)
                try:
                    channel = await guild.create_voice_channel(name=f"Sala {member.name}", category=maincategory, overwrites=overwrites)
                    await member.move_to(channel)
                    await channel.send(f"{member.mention}\n{modificaciondecanal}")
                except:
                    print("Se generó un error creando los canales.")
                    


                

    @tasks.loop(minutes=15)  # Ejecutar esta tarea cada 10 minutos
    async def cleanup_empty_channels(self):
        guild = self.bot.get_guild(747562087319863417)
        categorias = []
        category = discord.utils.get(guild.categories, id=1305690921261862942)
        categoriaJuegos = discord.utils.get(guild.categories, id=1407546106858049597)
    
        categorias.append(category)
        categorias.append(categoriaJuegos)
        
        for categoria in categorias:
            if categoria is not None:
                for channel in categoria.voice_channels:
                    if len(channel.members) == 0:
                        try:
                            await channel.delete()
                        except Exception as e:
                            print(f"Error al eliminar el canal: {e}")

    @commands.Cog.listener()
    async def on_message(self, message: discord.Message):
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

            if re.search(r"https?://\S+|discord\.gg/\S+", message.content):
                # Bloquear o eliminar mensaje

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
                    await autor.timeout(discord.utils.utcnow() + datetime.timedelta(seconds=10), reason="ENLACE DETECTADO. Por precaución serás muteado.")
                    mensaje = await message.channel.send(f"{message.author.mention} ha sido aislado temporalmente por enviar un enlace. Si crees que es un error, vuelve a intentarlo con /link.")
                    await asyncio.sleep(15)
                    await mensaje.delete()
                    
                else:
                    await canal.send(f"Advertencia de SCAM o SPAM <@&1217353750528790659>", embed=embed)
                    await autor.timeout(discord.utils.utcnow() + datetime.timedelta(minutes=10), reason="Cuenta probablemente Hackeada.")
                    await message.channel.send(f"{message.author.mention} ha sido aislado temporalmente por posible SCAM.")

        if message.channel.type == discord.ChannelType.private:
            if message.author.self.bot:
                return
            print(f"Mensaje recibido en MD: {message.content} de {message.author} con ID: {message.author.id}")
            administrador = self.bot.get_user(831964731182678056)
            if message.author.id != 831964731182678056:
                await administrador.send(f"Mensaje recibido de {message.author.mention}: {message.content}. Hora: {message.created_at}")
        
        
        if self.bot.user.mentioned_in(message):
            if message.author.id == 831964731182678056 or message.author.id == 463415866193739787 or message.author.id == 350948213668315137:
                if await self.verificarMensajeKike(message):
                    return
            if message.mention_everyone:
                return
            if message.author.bot:
                return
            if self.iaActivada:
                pregunta = message.content.replace(f"<@{self.bot.user.id}>", "").strip()
                model = genai.GenerativeModel('gemini-2.5-flash')
                usuario = message.author
                canal_id = message.channel.id
                
                # Obtener el historial de conversación del canal
                if canal_id not in self.channel_context:
                    self.channel_context[canal_id] = []
                conversation_history = self.channel_context[canal_id]
                
                # Agregar el nuevo mensaje al historial
                conversation_history.append({"author": usuario.name, "text": pregunta})
                # Limitar el tamaño del historial
                if len(conversation_history) > self.max_context_messages:
                    conversation_history = conversation_history[-self.max_context_messages:]
                self.channel_context[canal_id] = conversation_history
            
                content_parts = []

                # Manejar archivos adjuntos
                for attachment in message.attachments:
                    try:
                        # Descarga el archivo
                        response = requests.get(attachment.url)
                        response.raise_for_status()
                        file_bytes = response.content
                        
                        # Detecta el tipo de archivo
                        if attachment.content_type.startswith('image'):
                            content_parts.append({
                            "mime_type": attachment.content_type,
                            "data": file_bytes
                            })
                        elif attachment.content_type.startswith('video'):
                            content_parts.append({
                                "mime_type": attachment.content_type,
                                "data": file_bytes
                            })
                        elif attachment.content_type.startswith('audio'):
                            content_parts.append({
                                "mime_type": attachment.content_type,
                                "data": file_bytes
                            })
                        else:
                            await message.channel.send(f"No puedo procesar archivos con este formato: {attachment.content_type}")
                    except requests.exceptions.RequestException as e:
                        await message.channel.send(f"Error al descargar el archivo adjunto: {e}")
                
                # Agregar el texto del prompt con el historial, si no hay texto, se envia un espacio
                if conversation_history:
                    formatted_history = "\n".join([f"{msg['author']}: {msg['text']}" for msg in conversation_history])
                    content_parts.append(f"Conversación:\n{formatted_history}\n Usuario: {pregunta}")
                else:
                    content_parts.append(pregunta, ". Continua la conversación sin decir nada más que la respuesta, si no hay conversación previa, responde solo a la pregunta.")
            
                try:
                    response = model.generate_content(content_parts)

                    if response.parts:
                        image_part = None
                        for part in response.parts:
                            if hasattr(part, 'mime_type') and part.mime_type.startswith('image/'):
                                image_part = part
                                break
                        
                        if image_part:
                            image_bytes = image_part.data
                            
                            # Enviar imagen
                            image = Image.open(io.BytesIO(image_bytes))
                            with io.BytesIO() as image_binary:
                                image.save(image_binary, 'png')
                                image_binary.seek(0)
                                await message.channel.send(file=discord.File(fp=image_binary, filename='generated_image.png'))
                            await message.channel.send(f"-# Respuesta a: {usuario.mention}")
                            return
                    
                    # Si no hay imagen en la respuesta o hubo algún error
                    respuesta_texto = ""
                    for part in response.parts:
                        if hasattr(part, 'text'):
                            respuesta_texto += part.text
                        if not respuesta_texto :
                            respuesta_texto = "Respuesta vacía de Gemini."

                    if "Error al obtener respuesta" in respuesta_texto:
                        await message.channel.send("No puedo responder ahora mismo. Lo siento... Error: " + respuesta_texto)
                    else:
                        if len(respuesta_texto) > 2000:
                            max_length = 2000
                            for i in range(0, len(respuesta_texto), max_length):
                                parte = respuesta_texto[i:i + max_length]
                                await message.channel.send(parte)
                        elif len(respuesta_texto) < 2000:
                            await message.channel.send(respuesta_texto)
                except Exception as e:
                    await message.channel.send(f"No puedo responder ahora mismo. Lo siento. Motivo: {e}")
                    print(f"Error en respuesta: {e}")        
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
        await self.bot.process_commands(message)

        # Configuración de autorespuestas  
        for palabra, respuesta in self.autorespuestas.items():
            if palabra.lower() in message.content.lower():
                await message.channel.send(respuesta)
                break

    @commands.Cog.listener()
    async def on_delete(self, message):
        id_eliminada = message.id
        if id_eliminada in message_ids_esperados:
            message_ids_esperados.remove(id_eliminada)
            await self.refrescarDatos(message_ids_esperados)

    @commands.Cog.listener()
    async def on_member_join(member):
        canal = discord.utils.get(member.guild.channels, id=1123762752591233024)
        embed = discord.Embed(title="Bienvenid@!", description=f"Hola! {member.mention} Bienvenido al servidor, contigo somos {len(member.guild.members)} ¡Esperamos que te diviertas en {member.guild.name}! ★", color=discord.Color.green())
        embed.set_image(url="https://i.pinimg.com/originals/e0/6c/ad/e06cad869e8b19c426c2c3cec414fe2e.gif")
        print(f"Nuevo miembro: {member.name}")
        await canal.send(embed=embed)
