import flet as ft

from utils import ui_style as ui
from services.dashboard_service import obtener_resumen_dashboard


def _crear_indicador(titulo, valor, color):
    return ft.Container(
        content=ft.Column(
            controls=[
                ft.Text(titulo, size=13, color=ui.MUTED),
                ft.Text(str(valor), size=24, weight=ft.FontWeight.BOLD, color=color),
            ],
            spacing=4,
        ),
        padding=16,
        width=210,
        bgcolor=ui.SURFACE_ALT,
        border_radius=8,
    )


def _crear_grafico_barras(productos):
    if not productos:
        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Icon(ft.Icons.BAR_CHART, size=42, color="#475569"),
                    ft.Text("Aun no hay ventas suficientes para graficar.", color=ui.MUTED),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=8,
            ),
            height=150,
            alignment=ft.Alignment(0, 0),
        )

    maximo = max(producto["cantidad"] for producto in productos) or 1
    barras = []
    for producto in productos:
        ancho = max(36, int((producto["cantidad"] / maximo) * 220))
        nombre = producto["nombre"]
        if len(nombre) > 28:
            nombre = f"{nombre[:25]}..."
        barras.append(
            ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Text(nombre, color=ui.TEXT, width=165),
                            ft.Text(str(producto["cantidad"]), color=ui.MUTED, width=36),
                        ],
                        spacing=8,
                    ),
                    ft.Container(
                        width=ancho,
                        height=12,
                        bgcolor="#f5f5f5",
                        border_radius=8,
                    ),
                ],
                spacing=4,
            )
        )

    return ft.Column(controls=barras, spacing=12)


def crear_dashboard_view():
    try:
        resumen = obtener_resumen_dashboard()
    except Exception as error:
        return ft.Column(
            controls=[
                ui.page_title("Dashboard"),
                ft.Text(f"No se pudo cargar el dashboard: {error}", color=ui.DANGER),
            ],
            spacing=12,
        )

    tabla_stock_bajo = ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("SKU")),
            ft.DataColumn(ft.Text("Producto")),
            ft.DataColumn(ft.Text("Stock")),
            ft.DataColumn(ft.Text("Minimo")),
        ],
        rows=[
            ft.DataRow(
                cells=[
                    ft.DataCell(ft.Text(producto["sku"])),
                    ft.DataCell(ft.Text(producto["nombre"])),
                    ft.DataCell(ft.Text(str(producto["stock_actual"]))),
                    ft.DataCell(ft.Text(str(producto["stock_minimo"]))),
                ]
            )
            for producto in resumen["stock_bajo"]
        ],
    )

    tabla_ultimas_ventas = ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("Codigo")),
            ft.DataColumn(ft.Text("Cliente")),
            ft.DataColumn(ft.Text("Total")),
            ft.DataColumn(ft.Text("Pago")),
            ft.DataColumn(ft.Text("Estado")),
        ],
        rows=[
            ft.DataRow(
                cells=[
                    ft.DataCell(ft.Text(venta["codigo_venta"])),
                    ft.DataCell(ft.Text((venta.get("clientes") or {}).get("nombre_razon_social", "-"))),
                    ft.DataCell(ft.Text(f"S/ {float(venta['total']):.2f}")),
                    ft.DataCell(ft.Text(venta["metodo_pago"])),
                    ft.DataCell(ft.Text(venta["estado"])),
                ]
            )
            for venta in resumen["ultimas_ventas"]
        ],
    )

    return ft.Column(
        controls=[
            ui.page_title("Dashboard"),
            ui.muted_text("Resumen operativo del sistema."),
            ft.Row(
                controls=[
                    _crear_indicador("Ventas registradas", resumen["total_ventas"], ui.ACCENT),
                    _crear_indicador(
                        "Ingresos totales",
                        f"S/ {resumen['ingresos_totales']:.2f}",
                        ui.SUCCESS,
                    ),
                    _crear_indicador("Productos activos", resumen["productos_activos"], "#a78bfa"),
                    _crear_indicador("Clientes activos", resumen["clientes_activos"], "#2dd4bf"),
                    _crear_indicador(
                        "Comprobantes",
                        resumen["comprobantes_generados"],
                        ui.WARNING,
                    ),
                ],
                spacing=12,
                wrap=True,
            ),
            ft.Divider(color=ui.BORDER),
            ft.Row(
                controls=[
                    ft.Container(
                        content=ft.Column(
                            controls=[
                                ui.section_title("Productos con stock bajo"),
                                ui.muted_text("Productos cuyo stock actual esta en el minimo o por debajo."),
                                ft.Row(controls=[tabla_stock_bajo], scroll=ft.ScrollMode.AUTO),
                            ],
                            spacing=10,
                        ),
                        padding=16,
                        bgcolor=ui.SURFACE_ALT,
                        border_radius=8,
                        width=520,
                        height=240,
                    ),
                    ft.Container(
                        content=ft.Column(
                            controls=[
                                ui.section_title("Productos mas vendidos"),
                                ui.muted_text("Cantidad total vendida por producto."),
                                _crear_grafico_barras(resumen["productos_mas_vendidos"]),
                            ],
                            spacing=12,
                        ),
                        padding=16,
                        bgcolor=ui.SURFACE_ALT,
                        border_radius=8,
                        width=430,
                        height=240,
                    ),
                ],
                spacing=16,
                vertical_alignment=ft.CrossAxisAlignment.START,
            ),
            ft.Divider(color=ui.BORDER),
            ui.section_title("Ultimas ventas"),
            ui.panel(ft.Row(controls=[tabla_ultimas_ventas], scroll=ft.ScrollMode.AUTO)),
        ],
        spacing=14,
        scroll=ft.ScrollMode.AUTO,
    )
