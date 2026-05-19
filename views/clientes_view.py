import flet as ft

from utils import ui_style as ui
from services.cliente_service import (
    actualizar_cliente,
    buscar_cliente_por_documento,
    crear_cliente,
    desactivar_cliente,
    listar_clientes,
)


def crear_clientes_view():
    try:
        clientes = listar_clientes()
    except Exception as error:
        return ft.Column(
            controls=[
                ui.page_title("Clientes"),
                ft.Text(f"No se pudieron cargar los clientes: {error}", color=ui.DANGER),
            ],
            spacing=12,
        )

    cliente_seleccionado = {"id": None}

    tipo_documento = ft.Dropdown(
        label="Tipo documento",
        width=180,
        options=[
            ft.dropdown.Option("DNI", "DNI"),
            ft.dropdown.Option("RUC", "RUC"),
        ],
    )
    numero_documento = ft.TextField(label="Numero documento", width=220)
    nombre_razon_social = ft.TextField(label="Nombre / Razon social", width=320)
    direccion = ft.TextField(label="Direccion", width=520)
    correo = ft.TextField(label="Correo", width=280)
    telefono = ft.TextField(label="Telefono", width=180)
    tipo_cliente = ft.Dropdown(
        label="Tipo cliente",
        width=180,
        options=[
            ft.dropdown.Option("regular", "Regular"),
            ft.dropdown.Option("frecuente", "Frecuente"),
            ft.dropdown.Option("empresa", "Empresa"),
        ],
        value="regular",
    )
    clientes_filtrados = list(clientes)
    buscar_documento = ft.TextField(label="Filtrar por DNI/RUC o nombre", width=290)
    mensaje = ui.status_text()
    contador = ui.muted_text(f"Clientes registrados: {len(clientes)}")
    tabla = ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("Documento")),
            ft.DataColumn(ft.Text("Nombre / Razon social")),
            ft.DataColumn(ft.Text("Correo")),
            ft.DataColumn(ft.Text("Telefono")),
            ft.DataColumn(ft.Text("Tipo")),
            ft.DataColumn(ft.Text("Estado")),
            ft.DataColumn(ft.Text("Acciones")),
        ],
        rows=[],
    )

    def mostrar_mensaje(texto, color=ft.Colors.GREEN):
        mensaje.value = texto
        mensaje.color = color

    def limpiar_formulario(_=None):
        cliente_seleccionado["id"] = None
        tipo_documento.value = None
        numero_documento.value = ""
        nombre_razon_social.value = ""
        direccion.value = ""
        correo.value = ""
        telefono.value = ""
        tipo_cliente.value = "regular"
        numero_documento.disabled = False
        tipo_documento.disabled = False
        mostrar_mensaje("Formulario limpio.")

    def cargar_en_formulario(cliente):
        cliente_seleccionado["id"] = cliente["id"]
        tipo_documento.value = cliente["tipo_documento"]
        numero_documento.value = cliente["numero_documento"]
        nombre_razon_social.value = cliente["nombre_razon_social"]
        direccion.value = cliente.get("direccion") or ""
        correo.value = cliente.get("correo") or ""
        telefono.value = cliente.get("telefono") or ""
        tipo_cliente.value = cliente.get("tipo_cliente") or "regular"
        numero_documento.disabled = True
        tipo_documento.disabled = True
        mostrar_mensaje(f"Editando cliente {cliente['numero_documento']}.")

    def validar_formulario():
        tipo_doc = tipo_documento.value
        documento = numero_documento.value.strip()

        if tipo_doc not in ("DNI", "RUC"):
            raise ValueError("Selecciona DNI o RUC.")
        if not documento.isdigit():
            raise ValueError("El numero de documento debe contener solo digitos.")
        if tipo_doc == "DNI" and len(documento) != 8:
            raise ValueError("El DNI debe tener 8 digitos.")
        if tipo_doc == "RUC" and len(documento) != 11:
            raise ValueError("El RUC debe tener 11 digitos.")
        if not nombre_razon_social.value.strip():
            raise ValueError("El nombre o razon social es obligatorio.")
        if correo.value.strip() and "@" not in correo.value:
            raise ValueError("El correo no tiene un formato valido.")

        return {
            "tipo_documento": tipo_doc,
            "numero_documento": documento,
            "nombre_razon_social": nombre_razon_social.value.strip(),
            "direccion": direccion.value.strip() or None,
            "correo": correo.value.strip() or None,
            "telefono": telefono.value.strip() or None,
            "tipo_cliente": tipo_cliente.value,
            "estado": True,
        }

    def actualizar_contador():
        total = len(clientes)
        filtrados = len(clientes_filtrados)
        if buscar_documento.value.strip():
            contador.value = f"Clientes encontrados: {filtrados} de {total}"
        else:
            contador.value = f"Clientes registrados: {total}"

    def construir_filas():
        tabla.rows = [
            ft.DataRow(
                cells=[
                    ft.DataCell(ft.Text(f"{cliente['tipo_documento']} {cliente['numero_documento']}")),
                    ft.DataCell(ft.Text(cliente["nombre_razon_social"])),
                    ft.DataCell(ft.Text(cliente.get("correo") or "-")),
                    ft.DataCell(ft.Text(cliente.get("telefono") or "-")),
                    ft.DataCell(ft.Text(cliente.get("tipo_cliente") or "regular")),
                    ft.DataCell(ft.Text("Activo" if cliente["estado"] else "Inactivo")),
                    ft.DataCell(
                        ft.Row(
                            controls=[
                                ft.IconButton(
                                    icon=ft.Icons.EDIT,
                                    tooltip="Editar",
                                    on_click=lambda _, item=cliente: cargar_y_actualizar(item),
                                ),
                                ft.IconButton(
                                    icon=ft.Icons.DELETE_OUTLINE,
                                    tooltip="Desactivar",
                                    on_click=lambda _, item=cliente: desactivar_y_actualizar(item),
                                ),
                            ],
                            spacing=0,
                        )
                    ),
                ]
            )
            for cliente in clientes_filtrados
        ]

    def refrescar_tabla():
        clientes.clear()
        clientes.extend(listar_clientes())
        aplicar_filtro()

    def aplicar_filtro():
        texto = buscar_documento.value.strip().lower()
        clientes_filtrados.clear()
        if texto:
            clientes_filtrados.extend(
                [
                    cliente
                    for cliente in clientes
                    if texto in cliente["numero_documento"].lower()
                    or texto in cliente["nombre_razon_social"].lower()
                    or texto in cliente["tipo_documento"].lower()
                ]
            )
        else:
            clientes_filtrados.extend(clientes)
        actualizar_contador()
        construir_filas()

    def cargar_y_actualizar(cliente):
        cliente_completo = buscar_cliente_por_documento(cliente["numero_documento"])
        cargar_en_formulario(cliente_completo)
        tipo_documento.update()
        numero_documento.update()
        nombre_razon_social.update()
        direccion.update()
        correo.update()
        telefono.update()
        tipo_cliente.update()
        mensaje.update()

    def guardar_cliente(evento):
        try:
            datos = validar_formulario()

            if cliente_seleccionado["id"]:
                datos.pop("tipo_documento")
                datos.pop("numero_documento")
                actualizar_cliente(cliente_seleccionado["id"], datos)
                mostrar_mensaje("Cliente actualizado correctamente.")
            else:
                if buscar_cliente_por_documento(datos["numero_documento"]):
                    raise ValueError("Ya existe un cliente con ese documento.")
                crear_cliente(datos)
                mostrar_mensaje("Cliente registrado correctamente.")

            refrescar_tabla()
            limpiar_formulario()
            evento.page.update()
        except ValueError as error:
            mostrar_mensaje(str(error), ui.DANGER)
            evento.page.update()
        except Exception as error:
            mostrar_mensaje(f"No se pudo guardar el cliente: {error}", ui.DANGER)
            evento.page.update()

    def filtrar_clientes(evento):
        aplicar_filtro()
        mostrar_mensaje("Filtro aplicado." if buscar_documento.value.strip() else "Mostrando todos los clientes.")
        evento.page.update()

    def limpiar_filtro(evento):
        buscar_documento.value = ""
        aplicar_filtro()
        mostrar_mensaje("Filtro limpiado.")
        evento.page.update()

    def desactivar_y_actualizar(cliente):
        try:
            desactivar_cliente(cliente["id"])
            refrescar_tabla()
            mostrar_mensaje(f"Cliente {cliente['numero_documento']} desactivado.")
            tabla.update()
            contador.update()
            mensaje.update()
        except Exception as error:
            mostrar_mensaje(f"No se pudo desactivar el cliente: {error}", ui.DANGER)
            mensaje.update()

    aplicar_filtro()

    return ft.Column(
        controls=[
            ui.page_title("Clientes"),
            contador,
            ft.Row(
                controls=[
                    buscar_documento,
                    ft.IconButton(icon=ft.Icons.SEARCH, tooltip="Filtrar clientes", on_click=filtrar_clientes),
                    ft.IconButton(icon=ft.Icons.CLEAR, tooltip="Limpiar filtro", on_click=limpiar_filtro),
                ],
                spacing=8,
                wrap=True,
            ),
            ui.panel(
                ft.Column(
                    controls=[
                        ft.Row(
                            controls=[tipo_documento, numero_documento, nombre_razon_social],
                            spacing=12,
                            wrap=True,
                        ),
                        ft.Row(controls=[direccion, correo], spacing=12, wrap=True),
                        ft.Row(controls=[telefono, tipo_cliente], spacing=12, wrap=True),
                        ft.Row(
                            controls=[
                                ft.ElevatedButton(
                                    "Guardar",
                                    icon=ft.Icons.SAVE,
                                    on_click=guardar_cliente,
                                ),
                                ft.OutlinedButton(
                                    "Nuevo",
                                    icon=ft.Icons.ADD,
                                    on_click=limpiar_formulario,
                                ),
                            ],
                            spacing=10,
                        ),
                        mensaje,
                    ],
                    spacing=10,
                )
            ),
            ui.panel(ft.Row(controls=[tabla], scroll=ft.ScrollMode.AUTO)),
        ],
        spacing=14,
        scroll=ft.ScrollMode.AUTO,
    )
