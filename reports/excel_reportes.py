import os
from datetime import datetime

from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

from services.reporte_service import (
    obtener_productos_mas_vendidos,
    obtener_stock_bajo_para_reporte,
    obtener_ventas_para_reporte,
)


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXPORTS_DIR = os.path.join(BASE_DIR, "exports")


def _asegurar_directorio():
    os.makedirs(EXPORTS_DIR, exist_ok=True)


def _nombre_archivo(prefijo):
    fecha = datetime.now().strftime("%Y%m%d_%H%M%S")
    return os.path.join(EXPORTS_DIR, f"{prefijo}_{fecha}.xlsx")


def _preparar_hoja(hoja, titulo):
    hoja.title = titulo
    hoja.freeze_panes = "A2"
    for celda in hoja[1]:
        celda.font = Font(bold=True, color="FFFFFF")
        celda.fill = PatternFill("solid", fgColor="1F4E78")


def _ajustar_columnas(hoja):
    for columna in hoja.columns:
        maximo = 0
        letra = get_column_letter(columna[0].column)
        for celda in columna:
            maximo = max(maximo, len(str(celda.value or "")))
        hoja.column_dimensions[letra].width = min(maximo + 2, 45)


def exportar_ventas_excel():
    _asegurar_directorio()
    ruta = _nombre_archivo("reporte_ventas")
    ventas = obtener_ventas_para_reporte()
    libro = Workbook()
    hoja = libro.active
    hoja.append(
        [
            "Codigo",
            "Fecha",
            "Cliente",
            "Documento",
            "Subtotal",
            "Descuento",
            "IGV",
            "Total",
            "Metodo pago",
            "Estado",
        ]
    )

    for venta in ventas:
        cliente = venta.get("clientes") or {}
        hoja.append(
            [
                venta["codigo_venta"],
                venta["fecha_venta"],
                cliente.get("nombre_razon_social", "-"),
                cliente.get("numero_documento", "-"),
                float(venta["subtotal"]),
                float(venta["descuento"]),
                float(venta["igv"]),
                float(venta["total"]),
                venta["metodo_pago"],
                venta["estado"],
            ]
        )

    _preparar_hoja(hoja, "Ventas")
    _ajustar_columnas(hoja)
    libro.save(ruta)
    return ruta


def exportar_stock_bajo_excel():
    _asegurar_directorio()
    ruta = _nombre_archivo("reporte_stock_bajo")
    productos = obtener_stock_bajo_para_reporte()
    libro = Workbook()
    hoja = libro.active
    hoja.append(["SKU", "Producto", "Stock actual", "Stock minimo", "Precio unitario"])

    for producto in productos:
        hoja.append(
            [
                producto["sku"],
                producto["nombre"],
                producto["stock_actual"],
                producto["stock_minimo"],
                float(producto["precio_unitario"]),
            ]
        )

    _preparar_hoja(hoja, "Stock bajo")
    _ajustar_columnas(hoja)
    libro.save(ruta)
    return ruta


def exportar_productos_mas_vendidos_excel():
    _asegurar_directorio()
    ruta = _nombre_archivo("reporte_productos_mas_vendidos")
    productos = obtener_productos_mas_vendidos()
    libro = Workbook()
    hoja = libro.active
    hoja.append(["SKU", "Producto", "Cantidad vendida", "Importe vendido"])

    for producto in productos:
        hoja.append(
            [
                producto["sku"],
                producto["nombre"],
                producto["cantidad"],
                round(producto["total"], 2),
            ]
        )

    _preparar_hoja(hoja, "Mas vendidos")
    _ajustar_columnas(hoja)
    libro.save(ruta)
    return ruta
