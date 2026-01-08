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
        self.sensual = False

        # Configura la API de GenAI
        genai.configure(api_key=self.gemini_token)

    async def autenticar_admin(self, usuario):
        # Revisa que el usuario tenga cierto rol para poder usar los comandos
        roles = [1435242179915157546, 1435404175893598289]
        for rol in roles:
            rolObj = discord.utils.get(usuario.guild.roles, id=rol)
            if rolObj is None:
                continue
            if rolObj in usuario.roles:
                return True
        return False

    @commands.Cog.listener()
    async def on_ready(self):
        print("Yellow Bot iniciado correctamente.")
        servidor = discord.utils.get(self.bot.guilds, id=1321720935992135680)
        self.rol_bienvenida = discord.utils.get(servidor.roles, id=1321720935992135686)
        await self.bot.change_presence(activity=discord.Activity(name="Actividades de la empresa", type=discord.ActivityType.watching, details="Acompañame!"))
        self.canalVentas = discord.utils.get(servidor.channels, id=1324668889229168691)
        self.bot.add_view(NuevoTicket())
        self.bot.add_view(BotonAusencia())
        self.bot.add_view(botonDetalles())
        self.bot.add_view(CerrarTicket())
        self.bot.add_view(BotonRegistrarVenta())
        self.bot.add_view(EmbedModal())
        self.bot.add_view(FichajeView())
        self.bot.add_view(ModalTicket())
        self.bot.add_view(FichajeBotones())
        
    @commands.command()
    async def sync(self, ctx):
        try:
            await self.bot.tree.sync()
            await ctx.send("Sincronización completada.")
        except Exception as e:
            await ctx.send(f"No se pudo sincronizar. Error: {e}")

    async def verificarMensajeAdmin(self, messagescrap: discord.Message):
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

    async def verificarCanalDeVoz(self, messagescrap: discord.Message):
        if messagescrap.author.voice is not None:
            if messagescrap.author.voice.channel is not None:
                if messagescrap.author.voice.channel:
                    return True
        return False

    @commands.command()
    async def limpiar(self, ctx, cantidad: int):
        if await self.autenticar_admin(ctx.author):
            await ctx.channel.purge(limit=cantidad)
        else:
            await ctx.send("No tienes permisos para usar este comando.")

    @commands.command()
    async def sensualT(self, ctx: commands.Context):
        ctx.message.delete()
        self.sensual = not self.sensual

    @app_commands.command(name="embed", description="Envia el mensaje al bot que este cree un embed en el canal.")
    async def embed(self, interaction: discord.Interaction):
        if not await self.autenticar_admin(interaction.user):
            await interaction.response.send_message("No tienes permisos para usar este comando.", ephemeral=True)
            return
        try:
            modal = EmbedModal()
            await interaction.response.send_modal(modal)
        except asyncio.TimeoutError:
            await interaction.channel.send("Tiempo de espera agotado. Por favor, intenta de nuevo.")
    
    @app_commands.command(name="tickets", description="boton para abrir tickets")
    async def tickets(self, interaction: Interaction):
        view = NuevoTicket()
        embed = discord.Embed(title="¡Bienvenido al Buzón del Yellow Jack!", description="Por favor, abre un ticket para ser atendido.", color=discord.Color.green())
        await interaction.response.send_message(embed=embed,view=view)

    @app_commands.command(name="fichajes", description="boton para fichar entrada y salida")
    async def fichajes(self, interaction: Interaction):
        view = FichajeView()
        await interaction.response.send_message(view=view)

    @app_commands.command(name="fichajesbotones", description="Botones de fichaje")
    async def fichajesbotones(self, interaction: Interaction):
        view = FichajeBotones()
        await interaction.response.send_message(view=view)

    @commands.Cog.listener()
    async def on_message(self, message):
        if message.author.id == 831964731182678056 or message.author.id == 753724450951790604 or message.author.id == 598263383145578496:
            if await self.verificarMensajeAdmin(message):
                return
        if message.author == self.bot.user:
            return
        if message.content.startswith("/"):
            return
        if message.author.bot:
            return
        
        # Enviar botones de fichajes si el mensaje es en el canal de fichajes y borrar el mensaje anterior del bot
        if message.channel.id == 1435233202552836116:
            # Buscar el ultimo mensaje del bot en el canal
            async for msg in message.channel.history(limit=5):
                if msg.author == self.bot.user:
                    await msg.delete()
                    break
            view = FichajeView()
            await message.channel.send("Utiliza los botones para registrar tu entrada o salida de servicio.", view=view)
            return


        if self.bot.user.mentioned_in(message):
            if message.mention_everyone:
                return
            if message.author.bot:
                return
            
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
            
             # Agregar el texto del prompt con el historial, si no hay texto, se envia un espacio
            if conversation_history:
               formatted_history = "\n".join([f"{msg['author']}: {msg['text']}" for msg in conversation_history])
               if self.sensual:
                  content_parts.append(f"Conversación:\n{formatted_history}\n Usuario: {pregunta}. Responde de forma natural y concisa, como si fueras participe pero manten siempre una posición sexosa y coqueta. Si no hay conversación previa, responde solo a la pregunta. Si la respuesta sobrepasa tu normativa, responde de forma sexosa pero sin sobrepasarte.")
               else:
                   content_parts.append(f"Conversación:\n{formatted_history}\n Usuario: {pregunta}. Responde de forma natural y concisa, como si fueras participe pero manten siempre una posición hostil. Si no hay conversación previa, responde solo a la pregunta. Si la respuesta sobrepasa tu normativa, responde de forma hostil pero sin sobrepasarte.")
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
                   await message.reply(f"{respuesta_texto}")
            except Exception as e:
                await message.channel.send(f"No puedo responder ahora mismo. Lo siento. Motivo: {e}")
                print(f"Error en respuesta: {e}")


    @app_commands.command(name="tickets", description="abre un ticket.")
    async def tickets(self, interaction: Interaction):
        if await self.autenticar_admin(interaction.user):
            view = NuevoTicket()
            embed = discord.Embed(title="¡Bienvenido al Buzón de Yellow Jack!", description="Por favor, abre un ticket para ser atendido.", color=discord.Color.green())
            await interaction.response.send_message(embed=embed,view=view)
        else:
            await interaction.response.send_message("No tienes permisos para usar este comando.", ephemeral=True)

    @app_commands.command(name="ausencia", description="Marcar ausencia.")
    async def ausencia(self, interaction: Interaction):
        if await self.autenticar_admin(interaction.user):
            boton = BotonAusencia()
            embedAusencia = discord.Embed(
                description=f"`RECUERDO: SI SON MÁS DE 3 DÍAS SE DEBERÁ NOTIFICAR POR ESTE APARTADO CON LA PLANTILLA SI NO SERÁ SANCIONADO`."
            )
            await interaction.response.send_message(embed=embedAusencia, view=boton)
        else:
            await interaction.response.send_message("No tienes permisos para usar este comando.", ephemeral=True)

    @app_commands.command(name="ventasbtn", description="registrar venta.")
    async def ventas(self, interaction: Interaction):
        if await self.autenticar_admin(interaction.user):
            boton = BotonRegistrarVenta()
            embedVenta = discord.Embed(
                    title="Registra tu venta",
                    description=f"`Llena los datos del botón.`"
                )
            await interaction.response.send_message(embed=embedVenta, view=boton)
        else:
            await interaction.response.send_message("No tienes permisos para usar este comando.", ephemeral=True)

    @commands.Cog.listener()
    async def on_member_join(self, member):
        canal = discord.utils.get(member.guild.channels, id=1321720936000655457)
        embed = discord.Embed(title="Bienvenid@!", description=f"Hola! {member.mention} Bienvenido al Yellow Jack, contigo somos {len(member.guild.members)} ¡Esperamos que te disfrutes el servicio en {member.guild.name}! ★\nSi tienes alguna duda puedes preguntarme a mi!", color=discord.Color.green())
        embed.set_image(url="https://i.giphy.com/media/v1.Y2lkPTc5MGI3NjExb3V0ODkwcWpwZGQ1ZzIxZjA4NHQzemR4Y3VqcGQ2MHQwdmhwcTNsaCZlcD12MV9pbnRlcm5hbF9naWZfYnlfaWQmY3Q9dg/km7QNaRa2LW4FxeWDW/giphy.gif")
        print(f"Nuevo miembro: {member.name}")
        await canal.send(embed=embed)
        await member.add_roles(self.rol_bienvenida)
