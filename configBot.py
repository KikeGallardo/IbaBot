import discord
from discord.ext import commands
from discord import app_commands
from discord import PermissionOverwrite, Permissions

TOKEN = "MTE1NTk2MDUxNDEzMjg1Njg1Mw.GeJaXQ.Y027EUpIKOd8zzn2EoDL_2jgiqw046YI1y3VYQ"

intents = discord.Intents.default()
intents.messages = True
intents.members = True
intents.guilds = True
intents.message_content = True
client = discord.Client(intents=intents)
tree = app_commands.CommandTree(client)
bot = commands.Bot(command_prefix='/', intents=intents)


@bot.event
async def on_ready():
    print(f'El bot se ha conectado correctamente como: {bot.user}')

def is_me(ctx):
    return ctx.message.author.id == 831964731182678056


@bot.command()
@commands.check(is_me)
async def crearcanal(ctx, nombre: str, categoria: str, tipoDeCanal: str, privacidad = "publico"):
    if privacidad == 'privado':
        overwrites = {
            ctx.guild.default_role: PermissionOverwrite(read_messages=False),
            ctx.guild.me: PermissionOverwrite(read_messages=True)
        }
    else:
        overwrites = {
            ctx.guild.default_role: PermissionOverwrite(read_messages=True)
        }

    category = discord.utils.get(ctx.guild.categories, name=categoria)
    if category is None:
        await ctx.send(f'La categoría {categoria} no existe.')
        return

    if tipoDeCanal == 'texto':
        channel = await ctx.guild.create_text_channel(nombre, category=category, overwrites=overwrites)
    elif tipoDeCanal == 'voz':
        channel = await ctx.guild.create_voice_channel(nombre, category=category, overwrites=overwrites)
    else:
        ctx.send("Tipo de canal no válido. Intente con 'texto' o 'voz'.")

    await ctx.send(f'Canales con nombre {nombre} creados correctamente.')

@bot.command()
@commands.check(is_me)
async def crearcanales(ctx, prefijo: str, start: int, end: int):
    channel_counter = 0
    channel_counter
    global category

    overwrites = {
        ctx.guild.default_role: PermissionOverwrite(read_messages=False),
        ctx.guild.me: PermissionOverwrite(read_messages=True)
    }

    for i in range(start, end+1):
        if channel_counter % 50 == 0:
            category = await ctx.guild.create_category('Categoria {}'.format(channel_counter // 50 + 1))

        channel = await ctx.guild.create_text_channel(f'{prefijo} {i}', category=category, overwrites=overwrites)
        channel_counter += 1

    await ctx.send(f'Canales con nombre {prefijo} creados correctamente.')

@bot.command()
@commands.check(is_me)
async def am(ctx, member: discord.Member):
    channel = ctx.channel
    if channel is None:
        await ctx.send('Canal no encontrado.')
        return

    if isinstance(channel, discord.VoiceChannel):
        await ctx.send('Este comando solo funciona en canales de texto.')
        return

    await channel.set_permissions(member, read_messages=True)
    await ctx.send(f'{member.name} añadido al canal correctamente.')
    
@bot.command()
@commands.check(is_me)
async def rm(ctx, member: discord.Member):
    channel = ctx.channel
    if channel is None:
        await ctx.send('Canal no encontrado.')
        return

    if isinstance(channel, discord.VoiceChannel):
        await ctx.send('Este comando solo funciona en canales de texto.')
        return

    await channel.set_permissions(member, read_messages=False)
    await ctx.send(f'{member.name} removido del canal correctamente.')

@bot.command()
@commands.check(is_me)
async def borrarcanal(ctx, nombre = None):
    if nombre is None:
        channel = ctx.channel
        if channel is None:
            await ctx.send('Canal no encontrado.')
            return

        await channel.delete()
        await ctx.send('Canal eliminado correctamente.')
    else:
        for channel in ctx.guild.channels:
            if channel.name == nombre:
                await channel.delete()
                await ctx.send(f'Canal {nombre} eliminado correctamente.')
                return
        await ctx.send('Canal no encontrado.')
    
@bot.command()
@commands.check(is_me)
async def borrarcanales(ctx, canal: str, start: int, end: int):
    for channel in ctx.guild.channels:
        if channel.name.startswith(canal + '-'):
            try:
                num = int(channel.name.split('-')[1])
                if start <= num <= end:
                    await channel.delete()
            except ValueError:
                continue
    await ctx.send('Canales eliminados correctamente.')

@bot.command()
async def calcular(ctx, numeroa: int, operador: str, numerob: int):
    if operador == '+':
        await ctx.send(f'{numeroa} + {numerob} = {numeroa + numerob}')
    elif operador == '-':
        await ctx.send(f'{numeroa} - {numerob} = {numeroa - numerob}')
    elif operador == '*':
        await ctx.send(f'{numeroa} * {numerob} = {numeroa * numerob}')
    elif operador == '/':
        await ctx.send(f'{numeroa} / {numerob} = {numeroa / numerob}')
    else:
        await ctx.send('Operador no válido. Intente con +, -, * o /')

@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.CommandNotFound):
        await ctx.send("Comando no encontrado.")
    elif isinstance(error, commands.MissingRequiredArgument):
        await ctx.send("Faltan argumentos para ejecutar el comando.")
    # Otros casos de manejo de errores...
    else:
        await ctx.send(f"Error: {str(error)}")
        

        
@bot.event
async def on_message(message):
    if message.author == bot.user:
        return

    print(f"Mensaje recibido: {message.content} de {message.author} con ID: {message.author.id}")  # Imprime el contenido del mensaje y el autor

    await bot.process_commands(message)


bot.run(TOKEN)
