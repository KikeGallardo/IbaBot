import discord
from discord.ext import commands
from Tokens import DISCORD_TOKEN, GEMINI_TOKEN, YELLOW_TOKEN, BOT_YELLOW
import asyncio
import os
import asyncio
from ibabot import BotIba
from YellowBot import BotJack

# Obtén la ruta del script actual
script_dir = os.path.dirname(os.path.abspath(__file__))

# Cambia el directorio de trabajo al directorio del script
os.chdir(script_dir)
# Configura los intents de Discord
intents = discord.Intents.default()
intents.messages = True 
intents.message_content = True
intents.guilds = True 
intents.members = True 
intents.reactions = True 
intents.voice_states = True

botiba = commands.Bot(command_prefix='-', intents=intents)
botJack = commands.Bot(command_prefix='/', intents=intents)


async def run_bots():
    # Agregar el cog al bot
    await botiba.add_cog(BotIba(botiba, DISCORD_TOKEN, GEMINI_TOKEN))
    await botJack.add_cog(BotJack(botJack, YELLOW_TOKEN, BOT_YELLOW))

    # Ejecutar ambos bots en paralelo
    await asyncio.gather(
        botiba.start(DISCORD_TOKEN),
        botJack.start(YELLOW_TOKEN)
    )

# Ejecutar el bucle principal
asyncio.run(run_bots())
