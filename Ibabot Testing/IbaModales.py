import discord
from discord import ui, Interaction
import traceback
import time

def validarAdmin(interaction):
    if interaction.user.id == 831964731182678056:
        return True
    else:
        return False

class AmongUs(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.value = None
        self.message = None

    @ui.button(label='MUTEAR CANAL', style=discord.ButtonStyle.red, custom_id='mute')
    async def mutearcanal(self, interaction: Interaction, button: discord.ui.Button):
        if validarAdmin(interaction):
            await interaction.response.send_message('Canal Muteado', ephemeral=True)
            self.value = 'mute'
            canaldeVoz = interaction.user.voice.channel
            if canaldeVoz is None:
                await interaction.response.send_message('No estas en un canal de voz', ephemeral=True)
                return
            for member in canaldeVoz.members:
                await member.edit(mute=True)
        else:
            await interaction.response.send_message('No tienes permisos para mutear el canal', ephemeral=True)

    @ui.button(label='DESMUTEAR CANAL', style=discord.ButtonStyle.green, custom_id='desmute')
    async def desmute(self, interaction: Interaction, button: discord.ui.Button):
        if validarAdmin(interaction):
            await interaction.response.send_message('Canal Desmuteado', ephemeral=True)
            self.value = 'desmute'
            canaldeVoz = interaction.user.voice.channel
            if canaldeVoz is None:
                await interaction.response.send_message('No estas en un canal de voz', ephemeral=True)
                return
            for member in canaldeVoz.members:
                await member.edit(mute=False)
        else:
            await interaction.response.send_message('No tienes permisos para desmutear el canal', ephemeral=True)
        
    @ui.button(label='SALIR', style=discord.ButtonStyle.red, custom_id='salir')
    async def salir(self, interaction: Interaction, button: discord.ui.Button):
        if validarAdmin(interaction):
            self.value = 'salir'
            await interaction.response.send_message('Saliendo', ephemeral=True)
            self.stop()
            await self.message.delete()
        else:
            await interaction.response.send_message('No tienes permisos para salir', ephemeral=True)

    @ui.button(label='LISTAR MIEMBROS', style=discord.ButtonStyle.blurple, custom_id='miembros')
    # Lista los miembros con un botón por cada uno para mutear/desmutear
    async def listar(self, interaction: Interaction, button: discord.ui.Button):
        if validarAdmin(interaction):
            self.value = 'listar'
            canaldeVoz = interaction.user.voice.channel
            if canaldeVoz is None:
                await interaction.response.send_message('No estas en un canal de voz', ephemeral=True)
                return
            print(canaldeVoz.members)
            for member in canaldeVoz.members:
                miembro = await interaction.channel.send(view=MutearMiembro(member))
                miembro.view.mensaje = miembro
            await interaction.response.defer()
        else:
            await interaction.response.send_message('No tienes permisos para listar miembros', ephemeral=True)
        
class MutearMiembro(discord.ui.View):
    def __init__(self, member):
        super().__init__(timeout=None)
        self.value = None
        self.member = member
        self.mensaje = None
        self.alternar.label = self.member.name
        self.alternar.style = discord.ButtonStyle.red if self.member.voice.mute else discord.ButtonStyle.gray

    @ui.button(style=discord.ButtonStyle.red, custom_id='alternar')
    async def alternar(self, interaction: Interaction, button: discord.ui.Button):
        if validarAdmin(interaction):
            await interaction.response.defer()
            self.value = 'alternar'
            if self.member.voice.mute:
                await self.member.edit(mute=False)
            else:
                await self.member.edit(mute=True)
            self.alternar.style = discord.ButtonStyle.red if self.member.voice.mute else discord.ButtonStyle.gray
        else:
            await interaction.response.send_message('No tienes permisos para alternar miembros', ephemeral=True)

    @ui.button(label='❌', style=discord.ButtonStyle.gray, custom_id='eliminar')
    async def eliminar(self, interaction: Interaction, button: discord.ui.Button):
        if validarAdmin(interaction):
            await interaction.response.defer()
            self.value = 'eliminar'
            self.stop()
            if self.mensaje:
                await self.mensaje.delete()
        else:
            await interaction.response.send_message('No tienes permisos para eliminar miembros', ephemeral=True)