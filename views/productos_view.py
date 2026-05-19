import flet as ft

from utils import ui_style as ui
from services.categoria_service import listar_categorias
from services.producto_service import (
    actualizar_producto,
    buscar_producto_por_sku,
    crear_producto,
    desactivar_producto,
    listar_productos,
)


def _crear_mensaje(texto="", color=ft.Colors.GREEN):
    return ui.status_text(texto, color)


def crear_productos_view():
    try:
        productos = listar_productos()
        categorias = listar_categorias()
    except Exception as error:
        return ft.Column(
            controls=[
                ui.page_title("Productos"),
                ft.Text(f"No se pudieron cargar los productos: {error}", color=ui.DANGER),
            ],
            spacing=12,
        )

    producto_seleccionado = {"id": None}
    sku = ft.TextField(label="SKU", width=180)
    nombre = ft.TextField(label="Nombre", width=260)
    descripcion = ft.TextField(label="Descripcion", multiline=True, min_lines=2, max_lines=3)
    categoria = ft.Dropdown(
        label="Categoria",
        width=220,
        options=[ft.dropdown.Option(cat["id"], cat["nombre"]) for cat in categorias],
    )
    precio = ft.TextField(label="Precio unitario", width=160, keyboard_type=ft.KeyboardType.NUMBER)
    stock = ft.TextField(label="Stock actual", width=140, keyboard_type=ft.KeyboardType.NUMBER)
    stock_minimo = ft.TextField(label="Stock minimo", width=140, keyboard_type=ft.KeyboardType.NUMBER)
    productos_filtrados = list(productos)
    buscar_sku = ft.TextField(label="Filtrar por SKU o nombre", width=260)
    mensaje = _crear_mensaje()
    contador = ui.muted_text(f"Productos registrados: {len(productos)}")
    tabla = ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("SKU")),
            ft.DataColumn(ft.Text("Nombre")),
            ft.DataColumn(ft.Text("Precio")),
            ft.DataColumn(ft.Text("Stock")),
            ft.DataColumn(ft.Text("Estado")),
            ft.DataColumn(ft.Text("Acciones")),
        ],
        rows=[],
    )

    def mostrar_mensaje(texto, color=ft.Colors.GREEN):
        mensaje.value = texto
        mensaje.color = color

    def limpiar_formulario(_=None):
        producto_seleccionado["id"] = None
        sku.value = ""
        nombre.value = ""
        descripcion.value = ""
        categoria.value = None
        precio.value = ""
        stock.value = ""
        stock_minimo.value = ""
        mostrar_mensaje("Formulario limpio.")
        sku.disabled = False
        sku.focus()

    def cargar_en_formulario(producto):
        producto_seleccionado["id"] = producto["id"]
        sku.value = producto["sku"]
        nombre.value = producto["nombre"]
        descripcion.value = producto.get("descripcion") or ""
        categoria.value = producto.get("categoria_id")
        precio.value = str(producto["precio_unitario"])
        stock.value = str(producto["stock_actual"])
        stock_minimo.value = str(producto["stock_minimo"])
        sku.disabled = True
        mostrar_mensaje(f"Editando producto {producto['sku']}.")

    def validar_formulario():
        if not sku.value.strip():
            raise ValueError("El SKU es obligatorio.")
        if not nombre.value.strip():
            raise ValueError("El nombre es obligatorio.")

        precio_valor = float(precio.value)
        stock_valor = int(stock.value)
        stock_minimo_valor = int(stock_minimo.value)

        if precio_valor < 0:
            raise ValueError("El precio no puede ser negativo.")
        if stock_valor < 0 or stock_minimo_valor < 0:
            raise ValueError("El stock no puede ser negativo.")

        return {
            "sku": sku.value.strip().upper(),
            "nombre": nombre.value.strip(),
            "descripcion": descripcion.value.strip() or None,
            "categoria_id": categoria.value,
            "precio_unitario": precio_valor,
            "stock_actual": stock_valor,
            "stock_minimo": stock_minimo_valor,
            "estado": True,
        }

    def actualizar_contador():
        total = len(productos)
        filtrados = len(productos_filtrados)
        if buscar_sku.value.strip():
            contador.value = f"Productos encontrados: {filtrados} de {total}"
        else:
            contador.value = f"Productos registrados: {total}"

    def construir_filas():
        tabla.rows = [
            ft.DataRow(
                cells=[
                    ft.DataCell(ft.Text(producto["sku"])),
                    ft.DataCell(ft.Text(producto["nombre"])),
                    ft.DataCell(ft.Text(f"S/ {float(producto['precio_unitario']):.2f}")),
                    ft.DataCell(ft.Text(str(producto["stock_actual"]))),
                    ft.DataCell(ft.Text("Activo" if producto["estado"] else "Inactivo")),
                    ft.DataCell(
                        ft.Row(
                            controls=[
                                ft.IconButton(
                                    icon=ft.Icons.EDIT,
                                    tooltip="Editar",
                                    on_click=lambda _, item=producto: cargar_y_actualizar(item),
                                ),
                                ft.IconButton(
                                    icon=ft.Icons.DELETE_OUTLINE,
                                    tooltip="Desactivar",
                                    on_click=lambda _, item=producto: desactivar_y_actualizar(item),
                                ),
                            ],
                            spacing=0,
                        )
                    ),
                ]
            )
            for producto in productos_filtrados
        ]

    def refrescar_tabla():
        productos.clear()
        productos.extend(listar_productos())
        aplicar_filtro()

    def aplicar_filtro():
        texto = buscar_sku.value.strip().lower()
        productos_filtrados.clear()
        if texto:
            productos_filtrados.extend(
                [
                    producto
                    for producto in productos
                    if texto in producto["sku"].lower()
                    or texto in producto["nombre"].lower()
                ]
            )
        else:
            productos_filtrados.extend(productos)
        actualizar_contador()
        construir_filas()

    def cargar_y_actualizar(producto):
        producto_completo = buscar_producto_por_sku(producto["sku"])
        cargar_en_formulario(producto_completo)
        tabla.update()
        mensaje.update()
        sku.update()
        nombre.update()
        descripcion.update()
        categoria.update()
        precio.update()
        stock.update()
        stock_minimo.update()

    def guardar_producto(evento):
        try:
            datos = validar_formulario()

            if producto_seleccionado["id"]:
                datos.pop("sku")
                actualizar_producto(producto_seleccionado["id"], datos)
                mostrar_mensaje("Producto actualizado correctamente.")
            else:
                if buscar_producto_por_sku(datos["sku"]):
                    raise ValueError("Ya existe un producto con ese SKU.")
                crear_producto(datos)
                mostrar_mensaje("Producto registrado correctamente.")

            refrescar_tabla()
            limpiar_formulario()
            evento.page.update()
        except ValueError as error:
            mostrar_mensaje(str(error), ui.DANGER)
            evento.page.update()
        except Exception as error:
            mostrar_mensaje(f"No se pudo guardar el producto: {error}", ui.DANGER)
            evento.page.update()

    def filtrar_productos(evento):
        aplicar_filtro()
        mostrar_mensaje("Filtro aplicado." if buscar_sku.value.strip() else "Mostrando todos los productos.")
        evento.page.update()

    def limpiar_filtro(evento):
        buscar_sku.value = ""
        aplicar_filtro()
        mostrar_mensaje("Filtro limpiado.")
        evento.page.update()

    def desactivar_y_actualizar(producto):
        try:
            desactivar_producto(producto["id"])
            refrescar_tabla()
            mostrar_mensaje(f"Producto {producto['sku']} desactivado.")
            tabla.update()
            contador.update()
            mensaje.update()
        except Exception as error:
            mostrar_mensaje(f"No se pudo desactivar el producto: {error}", ui.DANGER)
            mensaje.update()

    aplicar_filtro()

    return ft.Column(
        controls=[
            ui.page_title("Productos"),
            contador,
            ft.Row(
                controls=[
                    buscar_sku,
                    ft.IconButton(icon=ft.Icons.SEARCH, tooltip="Filtrar productos", on_click=filtrar_productos),
                    ft.IconButton(icon=ft.Icons.CLEAR, tooltip="Limpiar filtro", on_click=limpiar_filtro),
                ],
                spacing=8,
                wrap=True,
            ),
            ui.panel(
                ft.Column(
                    controls=[
                        ft.Row(controls=[sku, nombre, categoria], spacing=12, wrap=True),
                        descripcion,
                        ft.Row(controls=[precio, stock, stock_minimo], spacing=12, wrap=True),
                        ft.Row(
                            controls=[
                                ft.ElevatedButton(
                                    "Guardar",
                                    icon=ft.Icons.SAVE,
                                    on_click=guardar_producto,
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
