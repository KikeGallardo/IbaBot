import discord

import discord

class BotonDeTickets(discord.ui.View):
    @discord.ui.button(style=discord.ButtonStyle.blurple, label='Abrir ticket', custom_id='open_ticket')
    async def click_me_button(self, button: discord.ui.Button, interaction: discord.Interaction):
        guild = interaction.message.guild  # Accede a la propiedad 'guild'
        user = interaction.user

        # Crear el canal
        channel = await guild.create_text_channel(f'ticket-{user.name}', category=guild.category)

        # Enviar mensaje de confirmación
        await interaction.response.send_message(f'Se ha creado el canal {channel.mention} para {user.mention}', ephemeral=True)