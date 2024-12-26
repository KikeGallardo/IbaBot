import discord
from discord.ext import commands
import google.generativeai as genai


# Crear el segundo bot
class BotJack(commands.Cog):
    def __init__(self, bot, token, gemini_token):
        self.bot = bot
        self.token = token
        self.gemini_token = gemini_token

        self.rol_bienvenida = None

        # Configura la API de GenAI
        genai.configure(api_key=self.gemini_token)

    @commands.Cog.listener()
    async def on_ready(self):
        print("BotJack iniciado correctamente.")
        self.rol_bienvenida = discord.utils.get(self.bot.guilds[0].roles, id=1321723949540839474)
        await self.bot.change_presence(activity=discord.Activity(name="Atendiendo el Bar", url="https://discord.gg/j6sZ7mQh", type=discord.ActivityType.competing, details="Acompañame!"))

    @commands.command()
    async def sync(self, ctx):
        try:
            await self.bot.tree.sync()
            await ctx.send("Sincronización completada.")
        except Exception as e:
            await ctx.send(f"No se pudo sincronizar. Error: {e}")

    @commands.command()
    async def hola(self, ctx):
        await ctx.send("Hola! Soy Jack, Empleado del Yellow Jack. ¿En qué puedo ayudarte?")

    @commands.command()
    async def despedida(self, ctx):
        await ctx.send("¡Hasta luego! Vuelve pronto.")

    @commands.command()
    async def limpiar(self, ctx, cantidad: int):
        await ctx.channel.purge(limit=cantidad)

    @commands.command()
    async def info(self, ctx):
        embed = discord.Embed(title="Información", description="Soy Jack, el bot del bar. Estoy aquí para ayudarte.", color=discord.Color.gold())
        embed.set_footer(text="¡Gracias por usar mis servicios!")
        await ctx.send(embed=embed)

    @commands.command()
    async def link(self, ctx):
        await ctx.send("https://discord.gg/j6sZ7mQh")

    @commands.command()
    async def server(self, ctx):
        await ctx.send("https://discord.gg/y8tMBe57")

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
            pregunta = message.content.replace(f"<@!{self.bot.user.id}>", "")
            model = genai.GenerativeModel('tunedModels/bartest-40tjyja05ojs')
            usuario = message.author
            
            respuesta_texto = model.generate_content(pregunta)
            try:
                if "Error al obtener respuesta" in respuesta_texto:
                    await message.channel.send("**Respuesta:**\n No puedo responder ahora mismo. Lo siento... Error: " + respuesta_texto)
                else:
                    await message.channel.send(f"**Respuesta:**\n ```{respuesta_texto.text}```\n\n-# Respuesta a: {usuario.mention}")
            except Exception as e:
                await message.channel.send(f"No puedo responder ahora mismo. Lo siento. Motivo: {e}")
    
    @commands.Cog.listener()
    async def on_member_join(self, member):
        canal = discord.utils.get(member.guild.channels, id=1123762752591233024)
        embed = discord.Embed(title="Bienvenid@!", description=f"Hola! {member.mention} Bienvenido al Yellow Jack, contigo somos {len(member.guild.members)} ¡Esperamos que te disfrutes el servicio en {member.guild.name}! ★", color=discord.Color.green())
        embed.set_image(url="https://i.giphy.com/media/v1.Y2lkPTc5MGI3NjExb3V0ODkwcWpwZGQ1ZzIxZjA4NHQzemR4Y3VqcGQ2MHQwdmhwcTNsaCZlcD12MV9pbnRlcm5hbF9naWZfYnlfaWQmY3Q9dg/km7QNaRa2LW4FxeWDW/giphy.gif")
        print(f"Nuevo miembro: {member.name}")
        await canal.send(embed=embed)
        await member.add_roles(self.rol_bienvenida)


    @discord.app_commands.command(name="embed", description="Genera un embed personalizado.")
    async def embed(self, ctx: discord.Interaction, title: str, descripcion: str):

        descripcion_con_saltos = descripcion.replace("\\n", "\n")

        embed = discord.Embed(title=title, description=descripcion_con_saltos, color=discord.Color.gold())
        await ctx.response.send_message("Embed generado correctamente.", ephemeral=True)
        await ctx.channel.send(embed=embed)