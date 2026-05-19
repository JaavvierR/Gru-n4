import flet as ft

from utils import ui_style as ui
from reports.excel_reportes import (
    exportar_productos_mas_vendidos_excel,
    exportar_stock_bajo_excel,
    exportar_ventas_excel,
)


def crear_reportes_view():
    mensaje = ui.status_text()

    def ejecutar_reporte(evento, funcion):
        try:
            ruta = funcion()
            mensaje.value = f"Reporte generado: {ruta}"
            mensaje.color = ui.SUCCESS
        except Exception as error:
            mensaje.value = f"No se pudo generar el reporte: {error}"
            mensaje.color = ui.DANGER
        evento.page.update()

    return ft.Column(
        controls=[
            ui.page_title("Reportes"),
            ui.muted_text("Exportacion de informacion administrativa en Excel."),
            ui.panel(
                ft.Row(
                    controls=[
                        ft.ElevatedButton(
                            "Ventas",
                            icon=ft.Icons.TABLE_CHART,
                            on_click=lambda evento: ejecutar_reporte(evento, exportar_ventas_excel),
                        ),
                        ft.ElevatedButton(
                            "Stock bajo",
                            icon=ft.Icons.WARNING_AMBER,
                            on_click=lambda evento: ejecutar_reporte(evento, exportar_stock_bajo_excel),
                        ),
                        ft.ElevatedButton(
                            "Mas vendidos",
                            icon=ft.Icons.BAR_CHART,
                            on_click=lambda evento: ejecutar_reporte(
                                evento,
                                exportar_productos_mas_vendidos_excel,
                            ),
                        ),
                    ],
                    spacing=10,
                    wrap=True,
                )
            ),
            mensaje,
        ],
        spacing=14,
        horizontal_alignment=ft.CrossAxisAlignment.START,
    )
