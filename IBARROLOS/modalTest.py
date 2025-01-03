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

def get_worksheet_ventas(sheet_name):
    client = authenticate_google_sheets()
    sheet = client.open(sheet_name).worksheet('VENTAS')  # Cambiado para acceder a la hoja con nombre específico
    return sheet

class FichajeView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    # Botón de registro
    @discord.ui.button(label="Registrar Fichaje", style=discord.ButtonStyle.green, custom_id="fichajeinicialbuttonID")
    async def fichajeinicial(self, interaction: discord.Interaction, button: discord.ui.Button):

        try:
            rol_servicio = discord.utils.get(interaction.guild.roles, id=1324667686856425524)

            # Verificar si el usuario tiene el rol de servicio
            if rol_servicio in interaction.user.roles:
                await interaction.response.send_message("No puedes iniciar servicio si ya estás en servicio.", ephemeral=True)
                return

            await interaction.response.send_message("Registrando fichaje...", ephemeral=True)
            usuario = interaction.user
            hora_fichaje_discord = int(time.time())
            canal_log = discord.utils.get(interaction.guild.channels, id=1322849351285997578)
            hora_fichaje = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(hora_fichaje_discord))

            # Obtener la hoja de cálculo y registrar los datos
            sheet = get_worksheet('Fichaje Yellow Jack')
            sheet.append_row([usuario.name, hora_fichaje, "INICIADO",])

            # Enviar mensaje de confirmación
            mensajeURL = [msg async for msg in canal_log.history(limit=1)]
            await interaction.edit_original_response(content=f"{usuario.mention} ha sido registrado con éxito a las <t:{hora_fichaje_discord}:f>.\n# [CLICK AQUÍ]({mensajeURL[0].jump_url})")

            await usuario.add_roles(rol_servicio)
            # Verificar si el canal de log está disponible
            if canal_log:

                embed = discord.Embed(
                    title="Fichaje Iniciado",
                    description=f"Usuario: {usuario.mention}\nHora: <t:{hora_fichaje_discord}:f>.\n\n"
                )
                await canal_log.send(content=f"-# {interaction.user.mention}",embed=embed)
            else:
                print("Canal de log no encontrado.")
        except Exception as e:
            await interaction.followup.send(f"Error al registrar el fichaje: {e}", ephemeral=True)
            traceback.print_exception(type(e), e, e.__traceback__)

    @discord.ui.button(label="Finalizar Fichaje", style=discord.ButtonStyle.red, custom_id="fichajefinalbuttonID")
    async def fichajefinal(self, interaction: discord.Interaction, button: discord.ui.Button):
        try:
            rol_servicio = discord.utils.get(interaction.guild.roles, id=1324667686856425524)

            # Verificar si el usuario tiene el rol de servicio
            if rol_servicio not in interaction.user.roles:
                await interaction.response.send_message("No puedes finalizar servicio si no estás en servicio.", ephemeral=True)
                return

            await interaction.response.send_message("Finalizando fichaje...", ephemeral=True)
            usuario = interaction.user
            hora_fichaje_cerrado_discord = int(time.time())
            canal_log = discord.utils.get(interaction.guild.channels, id=1322849351285997578)
            hora_fichaje_cerrado = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(hora_fichaje_cerrado_discord))

            # Obtener la hoja de cálculo y registrar los datos
            sheet = get_worksheet('Fichaje Yellow Jack')
            sheet.append_row([usuario.name, hora_fichaje_cerrado, "FINALIZADO",])

            # Enviar mensaje de confirmación
            mensajeURL = [msg async for msg in canal_log.history(limit=1)]
            await interaction.edit_original_response(content=f"{usuario.mention} ha finalizado su servicio a las <t:{hora_fichaje_cerrado_discord}:f>.\n# [CLICK AQUÍ]({mensajeURL[0].jump_url})")

            await usuario.remove_roles(rol_servicio)
            # Verificar si el canal de log está disponible
            if canal_log:
                embed = discord.Embed(
                    title="Fichaje Finalizado",
                    description=f"Usuario: {usuario.mention}\nHora: <t:{hora_fichaje_cerrado_discord}:f>.\n\n"
                )
                await canal_log.send(content=f"-# {interaction.user.mention}",embed=embed)

            else:
                print("Canal de log no encontrado.")
        except Exception as e:
            await interaction.followup.send(f"Error al finalizar el fichaje: {e}", ephemeral=True)
            traceback.print_exception(type(e), e, e.__traceback__)

class BotonesVenta(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Registrar Venta", style=discord.ButtonStyle.green, custom_id="registrarventabuttonID")
    async def registrar_venta(self, interaction: discord.Interaction, button: discord.ui.Button):
        modal = VentaModal()
        await interaction.response.send_modal(modal)

class VentaModal(discord.ui.Modal, title="Registrar Venta"):
    def __init__(self):
        super().__init__()

        self.nombre_cliente = discord.ui.TextInput(
            label="Productos vendidos:",
            placeholder="Productos",
        )
        self.add_item(self.nombre_cliente)

        self.direccion_cliente = discord.ui.TextInput(
            label="Ingresa el total:",
            placeholder="$0.00",
        )
        self.add_item(self.direccion_cliente)

        self.telefono_cliente = discord.ui.TextInput(
            label="Nombre cliente:",
            placeholder="Nombre_Apellido",
        )
        self.add_item(self.telefono_cliente)

        self.placa_cliente = discord.ui.TextInput(
            label="Placa en caso de ser burocrata:",
            placeholder="Placa",
        )
        self.add_item(self.placa_cliente)

    async def on_submit(self, interaction: Interaction):
        canal_ventas = discord.utils.get(interaction.guild.channels, id=1324668889229168691)

        embed = discord.Embed(
            title="Venta registrada",
            description=f"Venta registrada por: **{interaction.user.mention}**.\n\n"
                        f"- Productos vendidos: **{self.nombre_cliente.value}**.\n"
                        f"- Total: **{self.direccion_cliente.value}**.\n"
                        f"- Nombre cliente: **{self.telefono_cliente.value}**.\n"
                        f"- Placa: **{self.placa_cliente.value}**.\n"
        )

        detalles = botonDetalles()
        await canal_ventas.send(embed=embed, view=detalles)

        # Link del mensaje
        mensaje = [msg async for msg in canal_ventas.history(limit=1)]
        await interaction.response.send_message(f"Venta registrada con éxito.\n# [CLICK AQUÍ]({mensaje[0].jump_url})", ephemeral=True)


    async def on_error(self, interaction: discord.Interaction, error: Exception) -> None:
        await interaction.response.send_message('Oops! Un error.', ephemeral=True)
        traceback.print_exception(type(error), error, error.__traceback__)

class AusenciaModal(discord.ui.Modal, title="Registrar Ausencia"):
    def __init__(self):
        super().__init__()

        self.motivo_ausencia = discord.ui.TextInput(
            label="Motivo de la ausencia:",
            placeholder="Motivo",
        )
        self.add_item(self.motivo_ausencia)

        self.inicio_fecha_ausencia = discord.ui.TextInput(
            label="Desde:",
            placeholder="Fecha",
        )
        self.add_item(self.inicio_fecha_ausencia)

        self.fin_fecha_ausencia = discord.ui.TextInput(
            label="Hasta:",
            placeholder="Fecha",
        )
        self.add_item(self.fin_fecha_ausencia)

    async def on_submit(self, interaction: Interaction):
        canal_ausencias = discord.utils.get(interaction.guild.channels, id=1324680648627326977)

        embed = discord.Embed(
            title="Ausencia registrada",
            description=f"Ausencia de: **{interaction.user.mention}**.\n\n"
                        f"- Motivo de la ausencia: **{self.motivo_ausencia.value}**.\n"
                        f"- Desde: **{self.inicio_fecha_ausencia.value}**.\n"
                        f"- Hasta: **{self.fin_fecha_ausencia.value}**.\n"
        )

        mensajeR = await canal_ausencias.send(embed=embed)
        # Link del mensaje
        mensaje = [msg async for msg in canal_ausencias.history(limit=1)]
        await interaction.response.send_message(f"Ausencia registrada con éxito.\n# [CLICK AQUÍ]({mensaje[0].jump_url})", ephemeral=True)

        await mensajeR.add_reaction('👍')
        hilo = await mensajeR.create_thread(name=f"Ausencia de {interaction.user.name}")
        await hilo.send(f"Hola! {interaction.user.mention}, adelante, revisaremos tu ausencia cuando sea posible!.\n\n")


    async def on_error(self, interaction: discord.Interaction, error: Exception) -> None:
        await interaction.response.send_message('Oops! Un error.', ephemeral=True)
        traceback.print_exception(type(error), error, error.__traceback__)

class BotonAusencia(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Ausentarse", style=discord.ButtonStyle.red, custom_id="ausenciabuttonID")
    async def registrar_ausencia(self, interaction: discord.Interaction, button: discord.ui.Button):
        modal = AusenciaModal()
        await interaction.response.send_modal(modal)

class botonDetalles(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Detalles", style=discord.ButtonStyle.blurple, custom_id="detallesbuttonID")
    async def detalles(self, interaction: discord.Interaction, button: discord.ui.Button):

        mensaje = [msg async for msg in interaction.channel.history(limit=1)]
        hilo = await mensaje[0].create_thread(name=f"Detalles de venta")
        await hilo.send(f"Hola! {interaction.user.mention}, adelante, revisaremos tu venta cuando sea posible!.\n\n")