import asyncio
import io
import discord
from discord import ui, Interaction
import traceback
import time
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from datetime import datetime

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

class NuevoTicket(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    # Botón de registro
    @discord.ui.button(label="Nuevo Ticket", style=discord.ButtonStyle.green, custom_id="ticketinicialbuttonID")
    async def ticketnuevo(self, interaction: discord.Interaction, button: discord.ui.Button):
        try:
            modal = ModalTicket()    
            await interaction.response.send_modal(modal)        
            # Verificar si el canal de log está disponible
        except Exception as e:
            await interaction.followup.send(f"Error al registrar el fichaje: {e}", ephemeral=True)
            traceback.print_exception(type(e), e, e.__traceback__)

class ModalTicket(discord.ui.Modal, title="Registrar Ticket"):
    def __init__(self):
        super().__init__()

        self.tema_ticket = discord.ui.TextInput(
            label="Tema: ",
            placeholder="Tema",
        )
        self.add_item(self.tema_ticket)

        self.nombre_cliente = discord.ui.TextInput(
            label="Nombre:",
            placeholder="Nombre",
        )
        self.add_item(self.nombre_cliente)

        self.telefono_cliente = discord.ui.TextInput(
            label="Número de telefono:",
            placeholder="Teléfono",
        )
        self.add_item(self.telefono_cliente)

        self.placa_cliente = discord.ui.TextInput(
            label="Rango:",
            placeholder="Rango",
        )
        self.add_item(self.placa_cliente)

    async def on_submit(self, interaction: Interaction):
        try:
            categoriaTickets = discord.utils.get(interaction.guild.categories, id=1345293557942063135)

            await interaction.response.send_message("Abriendo ticket...", ephemeral=True)
            usuario = interaction.user
            hora_fichaje_discord = int(time.time())

            ticket = await interaction.guild.create_text_channel(name=f"ticket-{usuario.name}", category=categoriaTickets)
            embed = discord.Embed(
                title="Ticket de soporte",
                description=f"Ticket creado por: **{usuario.mention}** por favor, espera a que se te atienda.",
                color=discord.Color.green()
            )
            embed.add_field(name="Nombre", value=f"```{self.nombre_cliente.value}```", inline=False)
            embed.add_field(name="Teléfono", value=f"```{self.telefono_cliente.value}```", inline=False)
            embed.add_field(name="Rango", value=f"```{self.placa_cliente.value}```", inline=False)
            embed.add_field(name="Tema", value=f"```{self.tema_ticket.value}```", inline=False)
            embed.set_footer(text=f"ID: {usuario.id}")

            await ticket.send(embed=embed, view=cerrarticket())

            await interaction.edit_original_response(content=f"{usuario.mention} ha sido registrado con éxito a las <t:{hora_fichaje_discord}:f>.\n# {ticket.jump_url}")
            
            # Verificar si el canal de log está disponible
        except Exception as e:
            await interaction.followup.send(f"Error al registrar el fichaje: {e}", ephemeral=True)
            traceback.print_exception(type(e), e, e.__traceback__)


    async def on_error(self, interaction: discord.Interaction, error: Exception) -> None:
        await interaction.response.send_message('Oops! Un error.', ephemeral=True)
        traceback.print_exception(type(error), error, error.__traceback__)

class cerrarticket(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    # Botón de cerrar
    @discord.ui.button(label="Cerrar Ticket", style=discord.ButtonStyle.red, custom_id="ticketfinalbuttonID")
    async def cerrarticket(self, interaction: discord.Interaction, button: discord.ui.Button):
        try:
            # verificar permisos de usuario
            if interaction.user.guild_permissions.manage_channels:
                pass
            else:
                await interaction.response.send_message("No tienes permisos para cerrar este ticket.", ephemeral=True)
                return

            await interaction.response.defer(thinking=True, ephemeral=True)
            channel = interaction.channel
            send_channel_id = 1345309110731673692
            send_channel = discord.utils.get(interaction.guild.channels, id=send_channel_id)

            # HTML Base con estilos mejorados
            content = f"""<!DOCTYPE html>
            <html lang="es">
            <head>
                <meta charset="UTF-8">
                <meta name="viewport" content="width=device-width, initial-scale=1.0">
                <title>Backup {channel.name}</title>
                <style>
                    body {{ font-family: Arial, sans-serif; background-color: #36393f; color: white; padding: 20px; }}
                    .chat-container {{ max-width: 800px; margin: auto; background: #2f3136; padding: 15px; border-radius: 10px; }}
                    .message {{ padding: 8px; border-bottom: 1px solid #444; }}
                    .user {{ font-weight: bold; color: #ffcc00; }}
                    .timestamp {{ font-size: 12px; color: #bbb; margin-left: 10px; }}
                    .attachment img, .attachment video {{ max-width: 100%; border-radius: 5px; margin-top: 5px; }}
                    .attachment a {{ color: #7289da; text-decoration: none; }}
                    .embed {{ background: #23272a; padding: 10px; border-radius: 8px; margin-top: 5px; border-left: 4px solid #00aff4; }}
                    .embed-title {{ font-weight: bold; color: #00aff4; }}
                    .embed-description {{ color: #ddd; }}
                    .embed-footer {{ font-size: 12px; color: #bbb; margin-top: 5px; }}
                </style>
            </head>
            <body>
                <div class="chat-container">
                    <h2>📌 Canal: {channel.name}</h2>
                    <p>Guardado el {interaction.created_at.strftime('%d/%m/%Y, %H:%M:%S')}</p>
            """

            async for message in channel.history(limit=None, oldest_first=True):
                content += f'<div class="message"><span class="user">{message.author.name}</span>'
                content += f'<span class="timestamp">{message.created_at.strftime("%d/%m/%Y, %H:%M:%S")}</span><br>'
                content += f'<p>{message.content}</p>'

                # Agregar archivos adjuntos
                for attachment in message.attachments:
                    if attachment.url.endswith(("png", "jpg", "jpeg", "gif", "webp")):
                        content += f'<div class="attachment"><img src="{attachment.url}" alt="Imagen"></div>'
                    elif attachment.url.endswith(("mp4", "webm", "ogg")):
                        content += f'<div class="attachment"><video controls><source src="{attachment.url}" type="video/mp4"></video></div>'
                    else:
                        content += f'<div class="attachment"><a href="{attachment.url}" target="_blank">📎 Archivo adjunto</a></div>'

                # Agregar Embeds
                for embed in message.embeds:
                    content += '<div class="embed">'
                    if embed.title:
                        content += f'<p class="embed-title">{embed.title}</p>'
                    if embed.description:
                        content += f'<p class="embed-description">{embed.description}</p>'
                    if embed.url:
                        content += f'<p><a href="{embed.url}" target="_blank">{embed.url}</a></p>'
                    if embed.image and embed.image.url:
                        content += f'<div class="attachment"><img src="{embed.image.url}" alt="Imagen del Embed"></div>'
                    if embed.footer and embed.footer.text:
                        content += f'<p class="embed-footer">{embed.footer.text}</p>'
                    content += '</div>'

                content += "</div>"

            content += "</div></body></html>"

            # Convertir a bytes y guardar en un archivo
            bits = content.encode('utf-8')
            file = io.BytesIO(bits)
            file.name = f"{channel.name}_backup.html"

            # Enviar el archivo al canal de destino
            await send_channel.send(f"📂 **Backup del canal {channel.name}:**", file=discord.File(file))

            await asyncio.sleep(5)
            await interaction.followup.send("✅ Copia del canal guardada correctamente.")

            # Eliminar el canal después del respaldo
            await channel.delete()

            await interaction.edit_original_response(content="Ticket cerrado con éxito.")
        except Exception as e:
            await interaction.followup.send(f"⚠️ Error al cerrar el ticket: {e}", ephemeral=True)
            traceback.print_exception(type(e), e, e.__traceback__)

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
        canal_ausencias = discord.utils.get(interaction.guild.channels, id=1345268680631648278)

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
        await interaction.response.send_message(f"Ausencia registrada con éxito.", ephemeral=True)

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

class RegistrarVentaModal(discord.ui.Modal, title="Registrar Venta"):
    def __init__(self):
        super().__init__()

        self.productos = discord.ui.TextInput(
            label="Productos",
            style=discord.TextStyle.paragraph,
            placeholder="Lista de productos y cantidades",
        )
        self.add_item(self.productos)

        self.total = discord.ui.TextInput(
            label="Total",
            placeholder="Total a pagar (ej. 123)",
        )
        self.add_item(self.total)

        self.descuento = discord.ui.TextInput(
            label="Descuento",
            placeholder="Descuento % (ej. 10) dejar en blanco si no aplica",
        )
        self.add_item(self.descuento)

        self.state_id = discord.ui.TextInput(
            label="State ID",
            placeholder="ID de estado",
        )
        self.add_item(self.state_id)

    async def on_submit(self, interaction: discord.Interaction):
        try:
            if not self.total.value.isdigit():
                await interaction.response.send_message(
                    "El total y el descuento debe ser un número.",
                    ephemeral=True
                )
                return
            if not self.descuento.value.isdigit():
                    await interaction.response.send_message(
                        "El descuento debe ser un porcentaje.",
                        ephemeral=True
                    )
                    return
            if int(self.descuento.value) > 100 or int(self.descuento.value) < 0:
                await interaction.response.send_message(
                    "El descuento es de 0 a 100.",
                    ephemeral=True
                )
                return
            

            # ID del canal donde quieres registrar las ventas (ajusta según tu servidor)
            ventas_channel_id = 1324668889229168691
            ventas_channel = discord.utils.get(interaction.guild.channels, id=ventas_channel_id)

            embed = discord.Embed(
                title="Registro de Venta",
                color=discord.Color.blurple()
            )
            embed.add_field(name="Productos", value=f"```{self.productos.value}```", inline=False)
            embed.add_field(name="Descuento", value=f"```{self.descuento.value}%```", inline=True)
            if self.descuento.value:
                embed.add_field(name="Total", value=f"```{int(self.total.value) }$ - {int(self.total.value)}$ = {int(self.total.value) * int(self.descuento.value) / 100}$```", inline=True)
            else:
                embed.add_field(name="Total", value=f"```{self.total.value}$```", inline=True)
            embed.add_field(name="State ID", value=f"```{self.state_id.value}```", inline=False)
            embed.set_author(name=interaction.user.display_name, icon_url=interaction.user.display_avatar.url if interaction.user.display_avatar else None)
            embed.set_footer(text=f"Registrado por ID: {interaction.user.id}")

            # Enviar embed al canal de ventas si existe, si no, enviar al canal donde se ejecutó
            if ventas_channel:
                await ventas_channel.send(embed=embed)
            else:
                await interaction.channel.send(embed=embed)

            # Intentar guardar en Google Sheets (opcional)
            try:
                spreadsheet_name = "NombreDeTuSpreadsheet"  # Cambia esto por el nombre real
                sheet = get_worksheet_ventas(spreadsheet_name)
                timestamp = datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S")
                row = [timestamp, str(interaction.user.id), self.productos.value, self.total.value, self.descuento.value, self.state_id.value]
                sheet.append_row(row)
            except Exception:
                # No interrumpir el flujo si falla la hoja de cálculo
                pass

            await interaction.response.send_message("Venta registrada con éxito.", ephemeral=True)
        except Exception as e:
            await interaction.response.send_message(f"Error al registrar la venta: {e}", ephemeral=True)
            traceback.print_exception(type(e), e, e.__traceback__)

class BotonRegistrarVenta(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Registrar Venta", style=discord.ButtonStyle.green, custom_id="registrarventasbuttonID")
    async def abrir_modal_venta(self, interaction: discord.Interaction, button: discord.ui.Button):
        modal = RegistrarVentaModal()
        await interaction.response.send_modal(modal)
