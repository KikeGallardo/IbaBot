import discord
from discord import app_commands, Interaction, guild
from discord.ext import commands
import google.generativeai as genai
from PIL import Image
import io
import base64
import requests
from YellowModales import *

# Crear el segundo bot
class BotJack(commands.Cog):
    def __init__(self, bot, token, gemini_token):
        self.bot = bot
        self.token = token
        self.gemini_token = gemini_token
        self.channel_context = {}  
        self.max_context_messages = 3

        self.rol_bienvenida = None

        # Configura la API de GenAI
        genai.configure(api_key=self.gemini_token)

    async def autenticar_admin(self, usuario):
        # Revisa que el usuario tenga cierto rol para poder usar los comandos
        return True
    
    async def autenticar_empleado(self, usuario):
        # Revisa que el usuario tenga cierto rol para poder usar los comandos
        return True

    @commands.Cog.listener()
    async def on_ready(self):
        print("WolfBot iniciado correctamente.")
        servidor = discord.utils.get(self.bot.guilds, id=1321720935992135680)
        self.rol_bienvenida = discord.utils.get(servidor.roles, id=1321720935992135686)
        await self.bot.change_presence(activity=discord.Activity(name="Actividades de la empresa", type=discord.ActivityType.watching, details="Acompañame!"))
        self.canalVentas = discord.utils.get(servidor.channels, id=1324668889229168691)
        fichasC = discord.utils.get(servidor.channels, id=1321720936529006658)

        self.bot.add_view(NuevoTicket())
        self.bot.add_view(BotonAusencia())
        self.bot.add_view(botonDetalles())
        self.bot.add_view(cerrarticket())
        self.bot.add_view(BotonRegistrarVenta())
        
    @commands.command()
    async def sync(self, ctx):
        try:
            await self.bot.tree.sync()
            await ctx.send("Sincronización completada.")
        except Exception as e:
            await ctx.send(f"No se pudo sincronizar. Error: {e}")

    async def verificarMensajeAdmin(self, messagescrap: discord.Message):
        message = messagescrap.content.replace("<@1155960514132856853>", "")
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

    @commands.command()
    async def limpiar(self, ctx, cantidad: int):
        if await self.autenticar_admin(ctx.author):
            await ctx.channel.purge(limit=cantidad)
        else:
            await ctx.send("No tienes permisos para usar este comando.")

    @commands.Cog.listener()
    async def on_message(self, message):
        if message.author.id == 831964731182678056:
            if await self.verificarMensajeKike(message):
                return
        if message.author == self.bot.user:
            return
        if message.content.startswith("/"):
            return
        if message.author.bot:
            return
        if self.bot.user.mentioned_in(message):
            if message.mention_everyone:
                return
            if message.author.bot:
                return
            
            pregunta = message.content.replace(f"<@{self.bot.user.id}>", "").strip()
            model = genai.GenerativeModel('gemini-1.5-pro')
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
               content_parts.append(f"Historial de conversación:\n{formatted_history}\nUsuario: {pregunta}")
            else:
              content_parts.append(pregunta)
           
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
                   await message.channel.send(f"{respuesta_texto}\n-# Respuesta a: {usuario.mention}")
            except Exception as e:
                await message.channel.send(f"No puedo responder ahora mismo. Lo siento. Motivo: {e}")
                print(f"Error en respuesta: {e}")


    @app_commands.command(name="tickets", description="abre un ticket.")
    async def tickets(self, interaction: Interaction):
        if await self.autenticar_admin(interaction.user):
            view = NuevoTicket()
            embed = discord.Embed(title="¡Bienvenido al Buzón de Fire Wolf!", description="Por favor, abre un ticket para ser atendido.", color=discord.Color.green())
            await interaction.response.send_message(embed=embed,view=view)
        else:
            await interaction.response.send_message("No tienes permisos para usar este comando.", ephemeral=True)

    @app_commands.command(name="ausencia", description="Marcar ausencia.")
    async def ausencia(self, interaction: Interaction):
        if await self.autenticar_admin(interaction.user):
            boton = BotonAusencia()
            await interaction.response.send_message("Registra tu ausencia.", view=boton)
        else:
            await interaction.response.send_message("No tienes permisos para usar este comando.", ephemeral=True)

    @app_commands.command(name="ventas", description="registrar venta.")
    async def venta(self, interaction: Interaction):
        if await self.autenticar_admin(interaction.user):
            boton = BotonRegistrarVenta()
            await interaction.response.send_message("Registra tu venta.", view=boton)

    @commands.Cog.listener()
    async def on_member_join(self, member):
        canal = discord.utils.get(member.guild.channels, id=1321720936000655457)
        embed = discord.Embed(title="Bienvenid@!", description=f"Hola! {member.mention} Bienvenido al Yellow Jack, contigo somos {len(member.guild.members)} ¡Esperamos que te disfrutes el servicio en {member.guild.name}! ★\nSi tienes alguna duda puedes preguntarme a mi!", color=discord.Color.green())
        embed.set_image(url="https://i.giphy.com/media/v1.Y2lkPTc5MGI3NjExb3V0ODkwcWpwZGQ1ZzIxZjA4NHQzemR4Y3VqcGQ2MHQwdmhwcTNsaCZlcD12MV9pbnRlcm5hbF9naWZfYnlfaWQmY3Q9dg/km7QNaRa2LW4FxeWDW/giphy.gif")
        print(f"Nuevo miembro: {member.name}")
        await canal.send(embed=embed)
        await member.add_roles(self.rol_bienvenida)

    @discord.app_commands.command(name="embed", description="Envia el mensaje al bot que este cree un embed en el canal.")
    async def embed(self, interaction: discord.Interaction):
        if not await self.autenticar_admin(interaction.user):
            await interaction.response.send_message("No tienes permisos para usar este comando.", ephemeral=True)
            return
        md = await interaction.user.send("¡Bienvenido! Por favor, envíame el titulo del embed, y en otro mensaje el contenido! NO USAR EMOJIS NITRO. SOLO LOS ORIGINALES!")
        await interaction.response.send_message(f"¡Listo! Revisa tus mensajes privados. {md.jump_url}", ephemeral=True)
        try:
            def check(m):
                return m.author == interaction.user and m.channel == interaction.user.dm_channel
            titulo = await self.bot.wait_for('message', check=check, timeout=60)
            await interaction.user.send("¡Listo! Ahora envíame el contenido del embed.")
            message = await self.bot.wait_for('message', check=check, timeout=60)
            await interaction.user.send("¡Gracias! Creando embed...")
            embed = discord.Embed(title=titulo.content,description=message.content, color=discord.Color.green())
            await interaction.channel.send(embed=embed)
            await titulo.delete()
            await message.delete()
        
        except asyncio.TimeoutError:
            await interaction.channel.send("Tiempo de espera agotado. Por favor, intenta de nuevo.")
        

        