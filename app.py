import flet as ft

from utils import ui_style as ui
from views.clientes_view import crear_clientes_view
from views.dashboard_view import crear_dashboard_view
from views.productos_view import crear_productos_view
from views.reportes_view import crear_reportes_view
from views.ventas_view import crear_ventas_view


def main(page: ft.Page):
    page.title = "Sistema de Ventas e Inventario"
    page.window.width = 1100
    page.window.height = 720
    page.padding = 0
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = ui.BG

    estado = {"vista": "dashboard", "sidebar_expandido": True}
    vista_animada = ft.AnimatedSwitcher(
        content=ft.Container(),
        duration=220,
        reverse_duration=160,
        switch_in_curve=ft.AnimationCurve.EASE_OUT,
        switch_out_curve=ft.AnimationCurve.EASE_IN,
        transition=ft.AnimatedSwitcherTransition.FADE,
        expand=True,
    )
    contenido = ft.Container(expand=True, padding=22, bgcolor="#070707", content=vista_animada)
    sidebar = ft.Container(
        bgcolor=ui.SURFACE,
        padding=14,
        width=260,
        animate=ft.Animation(260, ft.AnimationCurve.EASE_OUT),
        animate_size=ft.Animation(260, ft.AnimationCurve.EASE_OUT),
    )

    vistas = {
        "dashboard": crear_dashboard_view,
        "productos": crear_productos_view,
        "clientes": crear_clientes_view,
        "ventas": crear_ventas_view,
        "reportes": crear_reportes_view,
    }

    opciones_menu = [
        ("dashboard", "Dashboard", ft.Icons.DASHBOARD),
        ("productos", "Productos", ft.Icons.INVENTORY_2),
        ("clientes", "Clientes", ft.Icons.PEOPLE),
        ("ventas", "Ventas", ft.Icons.POINT_OF_SALE),
        ("reportes", "Reportes", ft.Icons.TABLE_CHART),
    ]

    def mostrar_vista(nombre):
        estado["vista"] = nombre
        vista_animada.content = ft.Container(
            content=vistas[nombre](),
            key=nombre,
            expand=True,
            alignment=ft.Alignment(-1, -1),
        )
        construir_sidebar()
        page.update()

    def alternar_sidebar(_):
        estado["sidebar_expandido"] = not estado["sidebar_expandido"]
        construir_sidebar()
        page.update()

    def crear_item_menu(clave, texto, icono):
        activo = estado["vista"] == clave
        expandido = estado["sidebar_expandido"]
        return ft.Container(
            content=ft.Row(
                controls=[
                    ft.Icon(icono, size=20, color=ui.TEXT if activo else ui.MUTED),
                    ft.Text(
                        texto,
                        color=ui.TEXT if activo else ui.MUTED,
                        weight=ft.FontWeight.BOLD if activo else ft.FontWeight.NORMAL,
                        visible=expandido,
                    ),
                ],
                spacing=12,
                alignment=ft.MainAxisAlignment.START if expandido else ft.MainAxisAlignment.CENTER,
            ),
            padding=12,
            border_radius=8,
            bgcolor=ui.SURFACE_ALT if activo else ui.SURFACE,
            on_click=lambda _: mostrar_vista(clave),
            tooltip=texto,
        )

    def construir_sidebar():
        expandido = estado["sidebar_expandido"]
        sidebar.width = 260 if expandido else 64
        sidebar.padding = 14 if expandido else 8

        logo = ft.Container(
            content=ft.Icon(ft.Icons.HOME, color=ui.TEXT, size=22),
            bgcolor="#1d4ed8",
            border_radius=8,
            padding=9,
            tooltip="Ir al Dashboard",
            on_click=lambda _: mostrar_vista("dashboard"),
        )

        if expandido:
            encabezado = ft.Container(
                content=ft.Row(
                    controls=[
                        logo,
                        ft.Column(
                            controls=[
                                ft.Text("Grupo N4", color=ui.TEXT, weight=ft.FontWeight.BOLD),
                                ft.Text("Ventas e inventario", color=ui.MUTED, size=12),
                            ],
                            spacing=0,
                            expand=True,
                        ),
                        ft.IconButton(
                            icon=ft.Icons.CHEVRON_LEFT,
                            icon_color=ui.MUTED,
                            tooltip="Contraer",
                            on_click=alternar_sidebar,
                        ),
                    ],
                    spacing=10,
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                padding=8,
                bgcolor=ui.SURFACE_ALT,
                border_radius=8,
            )
        else:
            encabezado = ft.Column(
                controls=[
                    logo,
                    ft.IconButton(
                        icon=ft.Icons.CHEVRON_RIGHT,
                        icon_color=ui.MUTED,
                        tooltip="Expandir",
                        on_click=alternar_sidebar,
                    ),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=8,
            )

        controles = [
            encabezado,
            ft.Divider(color=ui.BORDER),
        ]

        if expandido:
            controles.append(ft.Text("Plataforma", color=ui.MUTED, size=12, weight=ft.FontWeight.BOLD))

        controles.extend([crear_item_menu(clave, texto, icono) for clave, texto, icono in opciones_menu])

        sidebar.content = ft.Column(
            controls=controles,
            spacing=8,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER if not expandido else ft.CrossAxisAlignment.STRETCH,
        )

    construir_sidebar()

    page.add(
        ft.Row(
            controls=[
                sidebar,
                contenido,
            ],
            spacing=0,
            expand=True,
        )
    )
    mostrar_vista("dashboard")


if __name__ == "__main__":
    ft.app(target=main)
