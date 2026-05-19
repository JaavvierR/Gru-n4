import flet as ft


BG = "#050505"
SURFACE = "#111111"
SURFACE_ALT = "#242424"
BORDER = "#303030"
TEXT = "#f5f5f5"
MUTED = "#a3a3a3"
ACCENT = "#ffffff"
SUCCESS = "#d4d4d4"
DANGER = "#ef4444"
WARNING = "#f5f5f5"


def page_title(texto):
    return ft.Text(texto, size=24, weight=ft.FontWeight.BOLD, color=TEXT)


def section_title(texto):
    return ft.Text(texto, size=20, weight=ft.FontWeight.BOLD, color=TEXT)


def muted_text(texto):
    return ft.Text(texto, color=MUTED)


def status_text(texto="", color=SUCCESS):
    return ft.Text(texto, color=color, weight=ft.FontWeight.W_500)


def panel(contenido, padding=16):
    return ft.Container(
        content=contenido,
        padding=padding,
        bgcolor=SURFACE_ALT,
        border_radius=8,
    )


def nav_button(texto, icono, on_click):
    return ft.ElevatedButton(
        texto,
        icon=icono,
        on_click=on_click,
        style=ft.ButtonStyle(
            bgcolor=SURFACE_ALT,
            color=TEXT,
        ),
    )
