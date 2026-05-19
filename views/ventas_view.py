import flet as ft

from utils import ui_style as ui
from services.cliente_service import listar_clientes
from services.producto_service import buscar_producto_por_sku
from services.venta_service import registrar_venta
from utils.calculos import calcular_total


def _crear_total_card(titulo, valor, destacado=False):
    return ft.Container(
        content=ft.Column(
            controls=[
                ft.Text(titulo, color=ui.MUTED, size=12),
                ft.Text(
                    valor,
                    color=ui.TEXT,
                    size=24 if destacado else 19,
                    weight=ft.FontWeight.BOLD,
                ),
            ],
            spacing=4,
        ),
        padding=14,
        width=180 if destacado else 155,
        bgcolor="#2b2b2b" if destacado else ui.SURFACE,
        border_radius=8,
    )


def crear_ventas_view():
    try:
        clientes = [cliente for cliente in listar_clientes() if cliente["estado"]]
    except Exception as error:
        return ft.Column(
            controls=[
                ui.page_title("Ventas"),
                ft.Text(f"No se pudo cargar el modulo de ventas: {error}", color=ui.DANGER),
            ],
            spacing=12,
        )

    carrito = []

    cliente = ft.Dropdown(
        label="Cliente",
        width=360,
        options=[
            ft.dropdown.Option(item["id"], f"{item['numero_documento']} - {item['nombre_razon_social']}")
            for item in clientes
        ],
    )
    metodo_pago = ft.Dropdown(
        label="Metodo de pago",
        width=200,
        value="efectivo",
        options=[
            ft.dropdown.Option("efectivo", "Efectivo"),
            ft.dropdown.Option("debito", "Debito"),
            ft.dropdown.Option("credito", "Credito"),
            ft.dropdown.Option("transferencia", "Transferencia"),
        ],
    )
    sku = ft.TextField(label="SKU producto", width=200)
    cantidad = ft.TextField(label="Cantidad", width=120, keyboard_type=ft.KeyboardType.NUMBER, value="1")
    descuento = ft.TextField(label="Descuento total", width=160, keyboard_type=ft.KeyboardType.NUMBER, value="0")
    mensaje = ui.status_text()
    subtotal_texto = ft.Text("S/ 0.00", color=ui.TEXT, size=19, weight=ft.FontWeight.BOLD)
    descuento_texto = ft.Text("S/ 0.00", color=ui.TEXT, size=19, weight=ft.FontWeight.BOLD)
    igv_texto = ft.Text("S/ 0.00", color=ui.TEXT, size=19, weight=ft.FontWeight.BOLD)
    total_texto = ft.Text("S/ 0.00", color=ui.TEXT, size=24, weight=ft.FontWeight.BOLD)
    resumen_totales = ft.Row(
        controls=[
            ft.Container(
                content=ft.Column(
                    controls=[ft.Text("Subtotal", color=ui.MUTED, size=12), subtotal_texto],
                    spacing=4,
                ),
                padding=14,
                width=155,
                bgcolor=ui.SURFACE,
                border_radius=8,
            ),
            ft.Container(
                content=ft.Column(
                    controls=[ft.Text("Descuento", color=ui.MUTED, size=12), descuento_texto],
                    spacing=4,
                ),
                padding=14,
                width=155,
                bgcolor=ui.SURFACE,
                border_radius=8,
            ),
            ft.Container(
                content=ft.Column(
                    controls=[ft.Text("IGV 18%", color=ui.MUTED, size=12), igv_texto],
                    spacing=4,
                ),
                padding=14,
                width=155,
                bgcolor=ui.SURFACE,
                border_radius=8,
            ),
            ft.Container(
                content=ft.Column(
                    controls=[ft.Text("Total", color=ui.MUTED, size=12), total_texto],
                    spacing=4,
                ),
                padding=14,
                width=180,
                bgcolor="#2b2b2b",
                border_radius=8,
            ),
        ],
        spacing=10,
        wrap=True,
    )
    carrito_lista = ft.Column(spacing=10)
    def mostrar_mensaje(texto, color=ft.Colors.GREEN):
        mensaje.value = texto
        mensaje.color = color

    def obtener_descuento():
        valor = descuento.value.strip() or "0"
        descuento_valor = float(valor)
        if descuento_valor < 0:
            raise ValueError("El descuento no puede ser negativo.")
        return descuento_valor

    def recalcular_resumen():
        subtotal = round(sum(item["cantidad"] * item["precio_unitario"] for item in carrito), 2)
        if obtener_descuento() > subtotal and carrito:
            raise ValueError("El descuento no puede ser mayor al subtotal.")
        totales = calcular_total(subtotal, obtener_descuento())
        subtotal_texto.value = f"S/ {totales['subtotal']:.2f}"
        descuento_texto.value = f"S/ {totales['descuento']:.2f}"
        igv_texto.value = f"S/ {totales['igv']:.2f}"
        total_texto.value = f"S/ {totales['total']:.2f}"

    def construir_carrito():
        if not carrito:
            carrito_lista.controls = [
                ft.Container(
                    content=ft.Column(
                        controls=[
                            ft.Icon(ft.Icons.SHOPPING_CART_OUTLINED, size=42, color="#475569"),
                            ft.Text("Aun no has agregado productos al carrito.", color=ui.MUTED),
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=8,
                    ),
                    alignment=ft.Alignment(0, 0),
                    height=230,
                )
            ]
            return

        carrito_lista.controls = [
            ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Row(
                            controls=[
                                ft.Column(
                                    controls=[
                                        ft.Text(item["sku"], color=ui.MUTED, size=12),
                                        ft.Text(item["nombre"], color=ui.TEXT, weight=ft.FontWeight.BOLD),
                                    ],
                                    spacing=2,
                                    expand=True,
                                ),
                                ft.IconButton(
                                    icon=ft.Icons.DELETE_OUTLINE,
                                    icon_color=ui.MUTED,
                                    tooltip="Quitar",
                                    on_click=lambda evento, posicion=indice: quitar_item(evento, posicion),
                                ),
                            ],
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        ),
                        ft.Row(
                            controls=[
                                ft.Text(f"Cantidad: {item['cantidad']}", color=ui.MUTED),
                                ft.Text(f"Precio: S/ {item['precio_unitario']:.2f}", color=ui.MUTED),
                            ],
                            spacing=16,
                            wrap=True,
                        ),
                        ft.Row(
                            controls=[
                                ft.Text("Subtotal", color=ui.MUTED),
                                ft.Text(
                                    f"S/ {(item['cantidad'] * item['precio_unitario']):.2f}",
                                    color=ui.TEXT,
                                    weight=ft.FontWeight.BOLD,
                                ),
                            ],
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        ),
                    ],
                    spacing=8,
                ),
                padding=12,
                bgcolor=ui.SURFACE,
                border_radius=8,
            )
            for indice, item in enumerate(carrito)
        ]
    def quitar_item(evento, posicion):
        carrito.pop(posicion)
        construir_carrito()
        recalcular_resumen()
        mostrar_mensaje("Producto retirado del carrito.")
        evento.page.update()

    def agregar_producto(evento):
        try:
            sku_buscado = sku.value.strip().upper()
            cantidad_valor = int(cantidad.value)
            if cantidad_valor <= 0:
                raise ValueError("La cantidad debe ser mayor a cero.")

            producto = buscar_producto_por_sku(sku_buscado)
            if not producto:
                raise ValueError("No se encontro un producto con ese SKU.")
            if not producto["estado"]:
                raise ValueError("El producto esta inactivo.")

            cantidad_en_carrito = sum(
                item["cantidad"] for item in carrito if item["producto_id"] == producto["id"]
            )
            if cantidad_en_carrito + cantidad_valor > producto["stock_actual"]:
                raise ValueError(f"Stock insuficiente. Disponible: {producto['stock_actual']}.")

            item_existente = next(
                (item for item in carrito if item["producto_id"] == producto["id"]),
                None,
            )
            if item_existente:
                item_existente["cantidad"] += cantidad_valor
            else:
                carrito.append(
                    {
                        "producto_id": producto["id"],
                        "sku": producto["sku"],
                        "nombre": producto["nombre"],
                        "cantidad": cantidad_valor,
                        "precio_unitario": float(producto["precio_unitario"]),
                    }
                )

            sku.value = ""
            cantidad.value = "1"
            construir_carrito()
            recalcular_resumen()
            mostrar_mensaje("Producto agregado al carrito.")
            evento.page.update()
        except ValueError as error:
            mostrar_mensaje(str(error), ui.DANGER)
            evento.page.update()
        except Exception as error:
            mostrar_mensaje(f"No se pudo agregar el producto: {error}", ui.DANGER)
            evento.page.update()

    def limpiar_venta(evento=None):
        carrito.clear()
        cliente.value = None
        metodo_pago.value = "efectivo"
        sku.value = ""
        cantidad.value = "1"
        descuento.value = "0"
        construir_carrito()
        recalcular_resumen()
        mostrar_mensaje("Venta limpia.")
        if evento:
            evento.page.update()

    def confirmar_venta(evento):
        try:
            descuento_valor = obtener_descuento()
            venta = registrar_venta(cliente.value, carrito, metodo_pago.value, descuento_valor)

            limpiar_venta()
            comprobante = venta.get("comprobante", {})
            mostrar_mensaje(
                f"Venta registrada: {venta['codigo_venta']}. "
                f"Comprobante {comprobante.get('serie', '')}-{comprobante.get('numero', '')} generado."
            )
            evento.page.update()
        except ValueError as error:
            mostrar_mensaje(str(error), ui.DANGER)
            evento.page.update()
        except Exception as error:
            mostrar_mensaje(f"No se pudo registrar la venta: {error}", ui.DANGER)
            evento.page.update()

    def actualizar_descuento(evento):
        try:
            recalcular_resumen()
            evento.page.update()
        except ValueError as error:
            mostrar_mensaje(str(error), ui.DANGER)
            evento.page.update()

    descuento.on_change = actualizar_descuento
    construir_carrito()
    recalcular_resumen()

    venta_formulario = ui.panel(
        ft.Column(
            controls=[
                ui.section_title("Nueva venta"),
                ft.Row(controls=[cliente, metodo_pago, descuento], spacing=12, wrap=True),
                ft.Row(
                    controls=[
                        sku,
                        cantidad,
                        ft.ElevatedButton(
                            "Agregar",
                            icon=ft.Icons.ADD_SHOPPING_CART,
                            on_click=agregar_producto,
                        ),
                        ft.OutlinedButton("Limpiar", icon=ft.Icons.CLEAR, on_click=limpiar_venta),
                    ],
                    spacing=10,
                    wrap=True,
                ),
            ],
            spacing=12,
        )
    )

    resumen_panel = ui.panel(
        ft.Column(
            controls=[
                ui.section_title("Resumen de venta"),
                resumen_totales,
                ft.ElevatedButton(
                    "Confirmar venta",
                    icon=ft.Icons.CHECK_CIRCLE,
                    on_click=confirmar_venta,
                    width=220,
                ),
                mensaje,
            ],
            spacing=14,
        )
    )

    carrito_panel = ft.Container(
        content=ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Row(
                            controls=[
                                ft.Icon(ft.Icons.SHOPPING_CART_OUTLINED, color=ui.MUTED, size=20),
                                ui.section_title("Carrito"),
                            ],
                            spacing=8,
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                carrito_lista,
            ],
            spacing=14,
        ),
        padding=16,
        expand=True,
        height=320,
        bgcolor=ui.SURFACE_ALT,
        border_radius=8,
    )

    return ft.Column(
        controls=[
            ui.page_title("Ventas"),
            ft.Row(
                controls=[
                    ft.Column(
                        controls=[
                            venta_formulario,
                            resumen_panel,
                        ],
                        spacing=16,
                        width=430,
                    ),
                    carrito_panel,
                ],
                spacing=16,
                vertical_alignment=ft.CrossAxisAlignment.START,
            ),
        ],
        spacing=14,
        scroll=ft.ScrollMode.AUTO,
    )
