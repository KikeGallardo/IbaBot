import discord
from discord import ui, Interaction
import traceback
import time
import gspread
from oauth2client.service_account import ServiceAccountCredentials

def authenticate_google_sheets():
    scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/spreadsheets",
             "https://www.googleapis.com/auth/drive"]
    creds = ServiceAccountCredentials.from_json_keyfile_name("Credenciales.json", scope)
    client = gspread.authorize(creds)
    return client

# Abre la hoja de cálculo de Google Sheets
def get_worksheet(sheet_name):
    client = authenticate_google_sheets()
    sheet = client.open(sheet_name).worksheet('FICHAJE')  # Cambiado para acceder a la hoja con nombre específico
    return sheet

class FichajeView(discord.ui.View):
    def __init__(self):
        super().__init__()

    # Botón de registro
    @discord.ui.button(label="Registrar Fichaje", style=discord.ButtonStyle.green)
    async def fichajeinicial(self, interaction: discord.Interaction, button: discord.ui.Button):
        try:
            await interaction.response.send_message("Registrando fichaje...", ephemeral=True)
            usuario = interaction.user
            hora_fichaje_discord = int(time.time())
            canal_log = discord.utils.get(interaction.guild.channels, id=1322849351285997578)
            hora_fichaje = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(hora_fichaje_discord))

            # Obtener la hoja de cálculo y registrar los datos
            sheet = get_worksheet('Fichaje Yellow Jack')
            sheet.append_row([usuario.name, hora_fichaje, "INICIADO",])

            # Enviar mensaje de confirmación
            await interaction.edit_original_response(content=f"{usuario.mention} ha sido registrado con éxito a las <t:{hora_fichaje_discord}:f>.")

            # Verificar si el canal de log está disponible
            if canal_log:
                await canal_log.send(f"{usuario.mention} Entró de servicio: <t:{hora_fichaje_discord}:f>.")
            else:
                print("Canal de log no encontrado.")
        except Exception as e:
            await interaction.followup.send(f"Error al registrar el fichaje: {e}", ephemeral=True)
            traceback.print_exception(type(e), e, e.__traceback__)

    @discord.ui.button(label="Finalizar Fichaje", style=discord.ButtonStyle.red)
    async def fichajefinal(self, interaction: discord.Interaction, button: discord.ui.Button):
        try:
            await interaction.response.send_message("Finalizando fichaje...", ephemeral=True)
            usuario = interaction.user
            hora_fichaje_cerrado_discord = int(time.time())
            canal_log = discord.utils.get(interaction.guild.channels, id=1322849351285997578)
            hora_fichaje_cerrado = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(hora_fichaje_cerrado_discord))

            # Obtener la hoja de cálculo y registrar los datos
            sheet = get_worksheet('Fichaje Yellow Jack')
            sheet.append_row([usuario.name, hora_fichaje_cerrado, "FINALIZADO",])

            # Enviar mensaje de confirmación
            await interaction.edit_original_response(content=f"{usuario.mention} ha finalizado su servicio a las <t:{hora_fichaje_cerrado_discord}:f>.")

            # Verificar si el canal de log está disponible
            if canal_log:
                await canal_log.send(f"{usuario.mention} Finalizó su servicio: <t:{hora_fichaje_cerrado_discord}:f>.")
            else:
                print("Canal de log no encontrado.")
        except Exception as e:
            await interaction.followup.send(f"Error al finalizar el fichaje: {e}", ephemeral=True)
            traceback.print_exception(type(e), e, e.__traceback__)


class VentaView(discord.ui.View):
    def __init__(self):
        super().__init__()
        self.comida = None
        self.bebida = None
        self.cantidad_comida = None
        self.cantidad_bebida = None

    preciosComidas = {
        "Tacos de carne asada": 7,
        "Burritos norteños": 10,
        "Quesadillas de rajas con queso": 8,
        "Tortas de milanesa": 12,
    }

    preciosBebidas = {
        "Café de olla": 7,
        "Agua": 7,
        "Paloma": 13,
        "Tequila puro": 18,
        "Tepache": 15,
    }

    # Selección de comida
    @discord.ui.select(
        placeholder="Selecciona una comida",
        options=[discord.SelectOption(label=item, description=f"${price}") for item, price in preciosComidas.items()],
    )
    async def select_comida(self, interaction: discord.Interaction, select: discord.ui.Select):
        self.comida = select.values[0]
        await interaction.message.add_reaction("🌮")
        await interaction.response.defer()

    # Cantidad de comida
    @discord.ui.select(
        placeholder="Selecciona la cantidad de comidas",
        options=[
            discord.SelectOption(label="1"),
            discord.SelectOption(label="2"),
            discord.SelectOption(label="3"),
            discord.SelectOption(label="4"),
            discord.SelectOption(label="5"),
            discord.SelectOption(label="6"),
            discord.SelectOption(label="7"),
            discord.SelectOption(label="8"),
            discord.SelectOption(label="9"),
            discord.SelectOption(label="10"),

        ],
    )
    async def select_cantidad_comida(self, interaction: discord.Interaction, select: discord.ui.Select):
        self.cantidad_comida = int(select.values[0])
        await interaction.message.add_reaction("🌯")
        await interaction.response.defer()

    # Selección de bebida
    @discord.ui.select(
        placeholder="Selecciona una bebida",
        options=[discord.SelectOption(label=item, description=f"${price}") for item, price in preciosBebidas.items()],
    )
    async def select_bebida(self, interaction: discord.Interaction, select: discord.ui.Select):
        self.bebida = select.values[0]
        await interaction.message.add_reaction("💧")
        await interaction.response.defer()

    # Cantidad de bebida
    @discord.ui.select(
        placeholder="Selecciona la cantidad de bebidas",
        options=[
            discord.SelectOption(label="1"),
            discord.SelectOption(label="2"),
            discord.SelectOption(label="3"),
            discord.SelectOption(label="4"),
            discord.SelectOption(label="5"),
            discord.SelectOption(label="6"),
            discord.SelectOption(label="7"),
            discord.SelectOption(label="8"),
            discord.SelectOption(label="9"),
            discord.SelectOption(label="10"),
        ],
    )
    async def select_cantidad_bebida(self, interaction: discord.Interaction, select: discord.ui.Select):
        self.cantidad_bebida = int(select.values[0])
        await interaction.message.add_reaction("🍹")
        await interaction.response.defer()

    # Botón de enviar
    @discord.ui.button(label="Enviar", style=discord.ButtonStyle.green)
    async def enviar(self, interaction: discord.Interaction, button: discord.ui.Button):
        if self.comida and self.bebida and self.cantidad_comida and self.cantidad_bebida:

            total = (self.cantidad_comida * self.preciosComidas[self.comida]) + (self.cantidad_bebida * self.preciosBebidas[self.bebida])
            timestamp = int(time.time())

            mensaje = (
                f"Venta registrada por {interaction.user.mention}:\n"
                f"- Comida: {self.comida}({self.cantidad_comida})\n"
                f"- Bebida: {self.bebida}({self.cantidad_bebida})\n"
                f"- Total: ${total}\n"
                f"-# Realizada por {interaction.user.mention} - <t:{timestamp}:f>"
            )
            await interaction.response.send_message(mensaje)
            self.stop()
            await interaction.message.delete()
        else:
            await interaction.response.send_message("Selecciona todos los campos antes de enviar.", ephemeral=True)

    
    # Botón de cancelar
    @discord.ui.button(label="Cancelar", style=discord.ButtonStyle.red)
    async def cancelar(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message("Venta cancelada.", ephemeral=True)
        self.stop()
        await interaction.message.delete()