from collections import defaultdict

from conexion_supabase import obtener_cliente_supabase


def obtener_ventas_para_reporte():
    supabase = obtener_cliente_supabase(use_secret_key=True)
    return (
        supabase.table("ventas")
        .select(
            "codigo_venta, fecha_venta, subtotal, descuento, igv, total, "
            "metodo_pago, estado, clientes(nombre_razon_social, numero_documento)"
        )
        .order("fecha_venta", desc=True)
        .execute()
        .data
    )


def obtener_stock_bajo_para_reporte():
    supabase = obtener_cliente_supabase(use_secret_key=True)
    productos = (
        supabase.table("productos")
        .select("sku, nombre, stock_actual, stock_minimo, precio_unitario, estado")
        .order("nombre")
        .execute()
        .data
    )
    return [
        producto
        for producto in productos
        if producto["estado"] and producto["stock_actual"] <= producto["stock_minimo"]
    ]


def obtener_productos_mas_vendidos():
    supabase = obtener_cliente_supabase(use_secret_key=True)
    detalles = (
        supabase.table("detalle_ventas")
        .select("cantidad, subtotal, productos(sku, nombre)")
        .execute()
        .data
    )

    acumulado = defaultdict(lambda: {"sku": "", "nombre": "", "cantidad": 0, "total": 0.0})
    for detalle in detalles:
        producto = detalle["productos"]
        sku = producto["sku"]
        acumulado[sku]["sku"] = sku
        acumulado[sku]["nombre"] = producto["nombre"]
        acumulado[sku]["cantidad"] += int(detalle["cantidad"])
        acumulado[sku]["total"] += float(detalle["subtotal"])

    return sorted(acumulado.values(), key=lambda item: item["cantidad"], reverse=True)
