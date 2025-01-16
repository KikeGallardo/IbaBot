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
        rol = discord.utils.get(usuario.roles, id=1321720935992135687)
        if rol in usuario.roles:
            return True
        return False
    
    async def autenticar_empleado(self, usuario):
        # Revisa que el usuario tenga cierto rol para poder usar los comandos
        rol = discord.utils.get(usuario.roles, id=1321720935992135684)
        if rol in usuario.roles:
            return True
        return False

    @commands.Cog.listener()
    async def on_ready(self):
        print("BotJack iniciado correctamente.")
        servidor = discord.utils.get(self.bot.guilds, id=1321720935992135680)
        self.rol_bienvenida = discord.utils.get(servidor.roles, id=1321720935992135686)
        await self.bot.change_presence(activity=discord.Activity(name="Atendiendo el Bar", url="https://discord.gg/j6sZ7mQh", type=discord.ActivityType.streaming, details="Acompañame!"))
        self.canalVentas = discord.utils.get(servidor.channels, id=1321720936529006659)
        fichasC = discord.utils.get(servidor.channels, id=1321720936529006658)

        self.bot.add_view(FichajeView())
        self.bot.add_view(BotonesVenta())
        self.bot.add_view(BotonAusencia())
        self.bot.add_view(botonDetalles())
        
    @commands.command()
    async def sync(self, ctx):
        try:
            await self.bot.tree.sync()
            await ctx.send("Sincronización completada.")
        except Exception as e:
            await ctx.send(f"No se pudo sincronizar. Error: {e}")

    @commands.command()
    async def limpiar(self, ctx, cantidad: int):
        if await self.autenticar_admin(ctx.author):
            await ctx.channel.purge(limit=cantidad)
        else:
            await ctx.send("No tienes permisos para usar este comando.")

    @commands.Cog.listener()
    async def on_message(self, message):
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


    @app_commands.command(name="fichaje", description="Registra tu fichaje.")
    async def fichaje(self, interaction: Interaction):
        if await self.autenticar_admin(interaction.user):
            view = FichajeView()
            await interaction.response.send_message("¡Bienvenido al Yellow Jack! Por favor, registra tu fichaje.", view=view)
        else:
            await interaction.response.send_message("No tienes permisos para usar este comando.", ephemeral=True)

    @app_commands.command(name="ventas", description="Finaliza tu fichaje.")
    async def ventas(self, interaction: Interaction):
        if await self.autenticar_admin(interaction.user):
            vistaVenta = BotonesVenta()
            await interaction.response.send_message("¡Bienvenido al Yellow Jack! Por favor, registra tu venta.", view=vistaVenta)
        else:
            await interaction.response.send_message("No tienes permisos para usar este comando.", ephemeral=True)

    @app_commands.command(name="ausencia", description="Marcar ausencia.")
    async def ausencia(self, interaction: Interaction):
        if await self.autenticar_admin(interaction.user):
            boton = BotonAusencia()
            await interaction.response.send_message("Registra tu ausencia.", view=boton)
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

    @discord.app_commands.command(name="embed", description="Genera un embed personalizado.")
    async def embed(self, ctx: discord.Interaction, title: str, descripcion: str):
        if not await self.autenticar_admin(ctx.author):
            await ctx.response.send_message("No tienes permisos para usar este comando.", ephemeral=True)
            return

        descripcion_con_saltos = descripcion.replace("\\n", "\n")
        embed = discord.Embed(title=title, description=descripcion_con_saltos, color=discord.Color.gold())
        await ctx.response.send_message("Embed generado correctamente.", ephemeral=True)
        await ctx.channel.send(embed=embed)