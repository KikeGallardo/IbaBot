import asyncio
import io
import discord
from discord import ui, Interaction
import traceback
import time
import gspread
from oauth2client.service_account import ServiceAccountCredentials
from datetime import datetime
from gspread.exceptions import APIError


def authenticate_google_sheets():
    scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/spreadsheets", "https://www.googleapis.com/auth/drive"]
    creds = ServiceAccountCredentials.from_json_keyfile_name("Credenciales.json", scope)
    client = gspread.authorize(creds)
    return client

# Abre la hoja de cálculo de Google Sheets segúun el servidor en el que esté el bot
def get_worksheet(sheet_name, retries=3, delay=2):
    client = authenticate_google_sheets()
    for attempt in range(retries):
        try:
            sheet = client.open(sheet_name).worksheet('FICHAJE')
            return sheet
        except APIError as e:
            if e.response.status_code == 503 and attempt < retries - 1:
                time.sleep(delay)
            else:
                raise

class FichajeBotones(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    # Botón de registro
    @discord.ui.button(label="Entrar de servicio", style=discord.ButtonStyle.green, custom_id="fichajeabiertobuttonID")
    async def fichajeinicial(self, interaction: discord.Interaction, button: discord.ui.Button):
        try:
            await interaction.response.send_message("Registrando fichaje...", ephemeral=True)
            # Enviar embed con los datos del fichaje automáticamente
            usuario = interaction.user
            hora_fichaje_discord = int(time.time())
            hora_fichaje = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(hora_fichaje_discord))
            # Hora a GMT +1

            embed = discord.Embed(
                title="Fichaje de servicio",
                description=f"```{usuario.nick} ha entrado de servicio.```",
                color=discord.Color.green()
            )
            embed.add_field(name="Usuario", value=f"```{usuario.nick}```", inline=False)
            embed.add_field(name="Hora de fichaje", value=f"```{hora_fichaje}```", inline=False)
            embed.set_footer(text=f"ID: {usuario.id}")

            # Obtener solo el último mensaje del bot
            mensaje = [msg async for msg in interaction.channel.history(limit=20) if msg.author == interaction.client.user]
            if mensaje:
                await mensaje[0].delete()
                await interaction.channel.send(embed=embed)
                await interaction.channel.send(view=FichajeBotones())
            else:
                await interaction.channel.send(embed=embed)
                await interaction.channel.send(view=FichajeBotones())
            
        except Exception as e:
            await interaction.followup.send(f"Error al registrar el fichaje: {e}", ephemeral=True)
            traceback.print_exception(type(e), e, e.__traceback__)

    @discord.ui.button(label="Salir de servicio", style=discord.ButtonStyle.red, custom_id="fichajecerradobuttonID")
    async def fichajefinal(self, interaction: discord.Interaction, button: discord.ui.Button):
        try:
            await interaction.response.send_message("Finalizando fichaje...", ephemeral=True)
            # Verificar que el fichaje haya sido iniciado
            usuario = interaction.user
            hora_fichaje_cerrado_discord = int(time.time())
            hora_fichaje_cerrado = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(hora_fichaje_cerrado_discord))
            # Hora a GMT +1

            embed = discord.Embed(
                title="Salida de servicio",
                description=f"```{usuario.nick} ha salido de servicio.```",
                color=discord.Color.red()
            )
            embed.add_field(name="Usuario", value=f"```{usuario.nick}```", inline=False)
            embed.add_field(name="Hora de cierre", value=f"```{hora_fichaje_cerrado}```", inline=False)
            embed.set_footer(text=f"ID: {usuario.id}")


            # Obtener solo el último mensaje del bot
            mensaje = [msg async for msg in interaction.channel.history(limit=20) if msg.author == interaction.client.user]
            if mensaje:
                await mensaje[0].delete()
                await interaction.channel.send(embed=embed)
                await interaction.channel.send(view=FichajeBotones())
            else:
                await interaction.channel.send(embed=embed)
                await interaction.channel.send(view=FichajeBotones())
            
        except Exception as e:
            await interaction.edit_original_response(f"Error al registrar el fichaje de cierre para {usuario.mention}: {e}")
            traceback.print_exception(type(e), e, e.__traceback__)
            return

class FichajeView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
    # Botón de registro
    @discord.ui.button(label="Entrar de servicio", style=discord.ButtonStyle.green, custom_id="fichajeinicialbuttonID")
    async def fichajeinicial(self, interaction: discord.Interaction, button: discord.ui.Button):
        try:
            await interaction.response.send_message("Registrando fichaje...", ephemeral=True)
            # Verificar que el fichaje no haya sido iniciado
            try:
                
                sheet = get_worksheet('Fichaje Yellow Jack')
                records = sheet.get_all_records()
                usuario = interaction.user
                fichaje_iniciado = any(record['ID'] == usuario.id and record['Estado'] == 'INICIADO' for record in records)
                if fichaje_iniciado:
                    await interaction.edit_original_response(f"{usuario.mention}, ya tienes un fichaje iniciado.")
                    return
            except Exception as e:
                await interaction.edit_original_response(f"Error al verificar el fichaje existente: {e}")
                traceback.print_exception(type(e), e, e.__traceback__)
                return
            usuario = interaction.user
            hora_fichaje_discord = int(time.time())
            hora_fichaje = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(hora_fichaje_discord))
            # Hora a GMT +1 
            hora_fichaje_gmt1 = datetime.utcfromtimestamp(hora_fichaje_discord + 3600).strftime('%Y-%m-%d %H:%M:%S')

            # ID del usuario para evitar duplicados
            id_usuario = str(usuario.id)

            # Obtener la hoja de cálculo y registrar los datos
            sheet.append_row(
            [usuario.nick, id_usuario, hora_fichaje_gmt1, "INICIADO", hora_fichaje_discord],
            value_input_option="RAW",
            insert_data_option="INSERT_ROWS"
            )

            # Enviar mensaje de confirmación
            await interaction.edit_original_response(content=f"{usuario.mention} ha sido registrado con éxito a las <t:{hora_fichaje_discord}:f>.")
            
        except Exception as e:
            await interaction.followup.send(f"Error al registrar el fichaje: {e}", ephemeral=True)
            traceback.print_exception(type(e), e, e.__traceback__)

    @discord.ui.button(label="Salir de servicio", style=discord.ButtonStyle.red, custom_id="fichajefinalbuttonID")
    async def fichajefinal(self, interaction: discord.Interaction, button: discord.ui.Button):
        try:
            await interaction.response.send_message("Finalizando fichaje...", ephemeral=True)
            # Verificar que el fichaje haya sido iniciado
            sheet = get_worksheet('Fichaje Yellow Jack')
            records = sheet.get_all_records()
            usuario = interaction.user
            fichaje_iniciado = any(record['ID'] == usuario.id and record['Estado'] == 'INICIADO' for record in records)
            if not fichaje_iniciado:
                await interaction.edit_original_response(content=f"{usuario.mention} no tienes un fichaje iniciado para finalizar.")
                return
            usuario = interaction.user
            hora_fichaje_cerrado_discord = int(time.time())
            canal_log = discord.utils.get(interaction.guild.channels, id=1322849351285997578)
            hora_fichaje_cerrado = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(hora_fichaje_cerrado_discord))
            # Hora a GMT +1 
            hora_fichaje_cerrado_gmt1 = datetime.utcfromtimestamp(hora_fichaje_cerrado_discord + 3600).strftime('%Y-%m-%d %H:%M:%S')

            # Calculo de tiempo total trabajado
            inicio_fichaje = None
            for record in records:
                if record['ID'] == usuario.id and record['Estado'] == 'INICIADO':
                    inicio_fichaje = record['Hora Fichaje Discord']
                    break
            if inicio_fichaje:
                tiempo_trabajado_segundos = hora_fichaje_cerrado_discord - inicio_fichaje
                horas, resto = divmod(tiempo_trabajado_segundos, 3600)
                minutos, segundos = divmod(resto, 60)
                tiempo_trabajado_formateado = f"{horas}h {minutos}m {segundos}s"

            # Cambiar el anterior INICIADO a CONCLUIDO
            if inicio_fichaje:
                cell = sheet.find(str(inicio_fichaje))
                if cell:
                    row_number = cell.row
                    sheet.update_cell(row_number, 4, "CONCLUIDO")
            
            # Edita la fila con los datos de cierre para añadir la hora de cierre y el tiempo trabajado
            try:
                cell = sheet.find(str(inicio_fichaje))
                if cell:
                    row_number = cell.row
                    sheet.update_cell(row_number, 7, hora_fichaje_cerrado_gmt1)
                    sheet.update_cell(row_number, 6, tiempo_trabajado_formateado)
                else:
                    await interaction.edit_original_response(content=f"No se encontró un fichaje de inicio para {usuario.mention} al actualizar el cierre.")
                    return
            except Exception as e:
                await interaction.edit_original_response(content=f"Error al registrar el fichaje de cierre para {usuario.mention}: {e}")
                traceback.print_exception(type(e), e, e.__traceback__)
                return

            # Enviar mensaje de confirmación
            await interaction.edit_original_response(content=f"{usuario.mention} ha finalizado su servicio a las <t:{hora_fichaje_cerrado_discord}:f>. {usuario.mention} has trabajado un total de {tiempo_trabajado_formateado}.")

            # Verificar si el canal de log está disponible
            if canal_log:
                await canal_log.send(f"{usuario.mention} Finalizó su servicio: <t:{hora_fichaje_cerrado_discord}:f>.")
            else:
                print("Canal de log no encontrado.")
        except APIError as apie:
            await interaction.followup.send(f"Ups, está algo saturado de peticiones, dame 5 segundos y vuelve a intentarlo: {apie}", ephemeral=True)
            traceback.print_exception(type(apie), apie, apie.__traceback__)
        except Exception as e:
            await interaction.followup.send(f"Error al finalizar el fichaje: {e}", ephemeral=True)
            traceback.print_exception(type(e), e, e.__traceback__)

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
            label="Asunto: ",
            placeholder="asunto del ticket",
            required=True
        )
        self.add_item(self.tema_ticket)

        self.nombre_cliente = discord.ui.TextInput(
            label="Nombre:",
            placeholder="Nombre",
            required=True
        )
        self.add_item(self.nombre_cliente)

        self.telefono_cliente = discord.ui.TextInput(
            label="Número de telefono:",
            placeholder="Teléfono",
            required=False
        )
        self.add_item(self.telefono_cliente)

    async def on_submit(self, interaction: Interaction):
        try:
            categoriaTickets = discord.utils.get(interaction.guild.categories, id=1450563442904797345)

            await interaction.response.send_message("Abriendo ticket...", ephemeral=True)
            usuario = interaction.user
            hora_fichaje_discord = int(time.time())

            ticket = await interaction.guild.create_text_channel(name=f"ticket-{usuario.nick}", category=categoriaTickets)
            embed = discord.Embed(
                title="Ticket de soporte",
                description=f"Ticket creado por: **{usuario.mention}** por favor, espera a que se te atienda.",
                color=discord.Color.green()
            )
            embed.add_field(name="Nombre", value=f"```{self.nombre_cliente.value}```", inline=False)
            embed.add_field(name="Teléfono", value=f"```{self.telefono_cliente.value}```", inline=False)
            embed.add_field(name="Asunto", value=f"```{self.tema_ticket.value}```", inline=False)
            embed.set_footer(text=f"ID: {usuario.id}")

            await ticket.send(embed=embed, view=CerrarTicket())

            await interaction.edit_original_response(content=f"{usuario.mention} ha sido registrado con éxito a las <t:{hora_fichaje_discord}:f>.\n# {ticket.jump_url}")
            
            # Verificar si el canal de log está disponible
        except Exception as e:
            await interaction.followup.send(f"Error al registrar el fichaje: {e}", ephemeral=True)
            traceback.print_exception(type(e), e, e.__traceback__)


    async def on_error(self, interaction: discord.Interaction, error: Exception) -> None:
        await interaction.response.send_message('Oops! Un error.', ephemeral=True)
        traceback.print_exception(type(error), error, error.__traceback__)


class CerrarTicket(discord.ui.View):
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
            send_channel_id = 1450568482725826670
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
            label="Motivo IC:",
            placeholder="Motivo",
            required=True
        )
        self.add_item(self.motivo_ausencia)

        self.motivo_ooc = discord.ui.TextInput(
            label="Motivo OOC:",
            placeholder="...",
            required=True
        )
        self.add_item(self.motivo_ooc)

        self.duracion_ausencia = discord.ui.TextInput(
            label="Días / Semanas",
            placeholder="5 Días",
        )
        self.add_item(self.duracion_ausencia)


    async def on_submit(self, interaction: Interaction):
        canal_ausencias = interaction.channel

        embed = discord.Embed(
            title="Ausencia registrada",
            description=f"Ausencia de: **{interaction.user.mention}**.\n\n"
                        f"- Motivo IC: **{self.motivo_ausencia.value}**.\n"
                        f"- Motivo OOC: **{self.motivo_ooc.value}**.\n"
                        f"- Duración: **{self.duracion_ausencia.value}**.\n"
        )

        # Link del mensaje
        mensaje = [msg async for msg in canal_ausencias.history(limit=1)]
        await interaction.response.send_message(f"Ausencia registrada con éxito.", ephemeral=True)

        # Borrar botón anterior y enviar uno nuevo
        await mensaje[0].delete()
        mensajeR = await canal_ausencias.send(embed=embed)

        embedAusencia = discord.Embed(
                title="Registra tu ausencia",
                description=f"`RECUERDO: SI SON MÁS DE 3 DÍAS SE DEBERÁ NOTIFICAR POR ESTE APARTADO CON LA PLANTILLA SI NO SERÁ SANCIONADO`."
            )
        boton = BotonAusencia()
        await interaction.channel.send(embed=embedAusencia, view=boton)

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
        ts = int(time.time())
        self.discord_timestamp = f"<t:{ts}:F>"

        self.state_id = discord.ui.TextInput(
            label="Noº ID",
            placeholder="7454",
            required=True,
            style=discord.TextStyle.short,
            min_length=4,
            max_length=4
        )
        self.add_item(self.state_id)

        self.total = discord.ui.TextInput(
            label="Total",
            placeholder="Total a pagar (ej. 123)",
            style=discord.TextStyle.short,
            required=True
        )
        self.add_item(self.total)

        self.descuento = discord.ui.TextInput(
            label="Descuento aplicado",
            placeholder="Descuento (ej. 10, dejar en blanco si no aplica)",
            style=discord.TextStyle.short,
            required=False
        )
        self.add_item(self.descuento)

        self.productos = discord.ui.TextInput(
            label="Productos",
            style=discord.TextStyle.paragraph,
            placeholder="Lista de productos y cantidades",
            required=True
        )
        self.add_item(self.productos)


    async def on_submit(self, interaction: discord.Interaction):
        try:
            if self.descuento.value:
                # Validar que el descuento sea un número válido
                try:
                    descuento_valor = float(self.descuento.value)
                    cantidadDescontada = int(float(self.total.value) * float(self.descuento.value) / 100)
                    totalFinal = int(float(self.total.value) - cantidadDescontada)
                    if descuento_valor < 0 or descuento_valor > 100:
                        raise ValueError("El descuento debe estar entre 0 y 100.")
                except ValueError:
                    await interaction.response.send_message("El valor de descuento no es válido. Por favor, ingresa un porcentaje entre 0 y 100.", ephemeral=True)
                    return
                except Exception as e:
                    await interaction.response.send_message(f"Error al procesar el descuento: {e}", ephemeral=True)
                    return
            
            vendedor = interaction.user.display_name
            # ID del canal donde quieres registrar las ventas (ajusta según tu servidor)
            ventas_channel = interaction.channel

            embed = discord.Embed(
                title=f"```Registro de Venta | {interaction.user.display_name}```",
                description= f"Fecha y Hora: {self.discord_timestamp}",
                color=discord.Color.yellow()                
            )
            embed.add_field(name="`State ID`", value=self.state_id.value, inline=False)
            embed.add_field(name="`Productos`", value=self.productos.value, inline=False)
            if self.descuento.value:
                embed.add_field(name="`Descuento`", value=f"{self.descuento.value}% = {cantidadDescontada}", inline=False)
                embed.add_field(name="`Total`", value=f"{self.total.value} - {self.descuento.value}% = {totalFinal}", inline=False)
                
            else:
                embed.add_field(name="`Total`", value=self.total.value, inline=False)

            mensaje = [msg async for msg in ventas_channel.history(limit=1)]
            await interaction.response.send_message(f"`Venta registrada con éxito.`", ephemeral=True)

            # Borrar botón anterior y enviar uno nuevo
            await mensaje[0].delete()
            mensajeR = await ventas_channel.send(embed=embed)

            embedVenta = discord.Embed(
                    title="Registra tu venta",
                    description=f"`Llena los datos del botón.`"
                )

            boton = BotonRegistrarVenta()
            await interaction.channel.send(embed=embedVenta, view=boton)

        except Exception as e:
            await interaction.response.send_message(f"Error al registrar la venta: {e}", ephemeral=True)
            traceback.print_exception(type(e), e, e.__traceback__)
    
    async def on_error(self, error, interaction):
        ventas_channel = interaction.channel
        await ventas_channel.send(f"Error al registrar la venta: {error}")
    
class BotonRegistrarVenta(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Registrar venta", style=discord.ButtonStyle.green, custom_id="registrarventasbuttonID")
    async def abrir_modal_venta(self, interaction: discord.Interaction, button: discord.ui.Button):
        modal = RegistrarVentaModal()
        await interaction.response.send_modal(modal)

class EmbedModal(discord.ui.Modal, title="Crear Embed"):
    def __init__(self):
        super().__init__()

        self.titulo_embed = discord.ui.TextInput(
            label="Título del Embed:",
            placeholder="Título",
            required=True
        )
        self.add_item(self.titulo_embed)

        self.contenido_embed = discord.ui.TextInput(
            label="Contenido del Embed:",
            placeholder="Contenido",
            required=True
        )
        self.add_item(self.contenido_embed)

        self.color_embed = discord.ui.TextInput(
            label="Color del Embed (en hexadecimal, ej. #FF5733):",
            placeholder="#FFFF00",
            required=False
        )

        self.footer_embed = discord.ui.TextInput(
            label="Pie de página del Embed (opcional):",
            placeholder="Pie de página",
            required=False
        )
        self.add_item(self.footer_embed)

    async def on_submit(self, interaction: Interaction):
        try:
            embed = discord.Embed(
                title=self.titulo_embed.value,
                description=self.contenido_embed.value,
                color=discord.Color.from_str(self.color_embed.value) if self.color_embed.value else discord.Color.blue()
            )
            if self.footer_embed.value:
                embed.set_footer(text=self.footer_embed.value)
            await interaction.response.send_message(embed=embed)

        except Exception as e:
            await interaction.response.send_message(f"Error al crear el embed: {e}, linea: {e.__traceback__.tb_lineno}", ephemeral=True)
            traceback.print_exception(type(e), e, e.__traceback__)
    
    async def on_error(self, interaction: discord.Interaction, error: Exception) -> None:
        await interaction.response.send_message('Oops! Un error.', ephemeral=True)
        traceback.print_exception(type(error), error, error.__traceback__)

