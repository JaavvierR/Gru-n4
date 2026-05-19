from collections import defaultdict

from conexion_supabase import obtener_cliente_supabase


def obtener_resumen_dashboard():
    supabase = obtener_cliente_supabase(use_secret_key=True)

    ventas = (
        supabase.table("ventas")
        .select("id, codigo_venta, fecha_venta, total, metodo_pago, estado, clientes(nombre_razon_social)")
        .order("fecha_venta", desc=True)
        .execute()
        .data
    )
    productos = (
        supabase.table("productos")
        .select("id, sku, nombre, stock_actual, stock_minimo, estado")
        .order("nombre")
        .execute()
        .data
    )
    clientes = supabase.table("clientes").select("id, estado").execute().data
    comprobantes = supabase.table("comprobantes").select("id, tipo_comprobante").execute().data
    detalles = (
        supabase.table("detalle_ventas")
        .select("cantidad, productos(sku, nombre)")
        .execute()
        .data
    )

    productos_activos = [producto for producto in productos if producto["estado"]]
    productos_stock_bajo = [
        producto
        for producto in productos_activos
        if producto["stock_actual"] <= producto["stock_minimo"]
    ]
    ventas_validas = [venta for venta in ventas if venta["estado"] != "cancelado"]
    ingresos_totales = round(sum(float(venta["total"]) for venta in ventas_validas), 2)
    vendidos = defaultdict(lambda: {"sku": "", "nombre": "", "cantidad": 0})

    for detalle in detalles:
        producto = detalle.get("productos") or {}
        sku = producto.get("sku", "SIN-SKU")
        vendidos[sku]["sku"] = sku
        vendidos[sku]["nombre"] = producto.get("nombre", "Producto")
        vendidos[sku]["cantidad"] += int(detalle["cantidad"])

    productos_mas_vendidos = sorted(
        vendidos.values(),
        key=lambda producto: producto["cantidad"],
        reverse=True,
    )[:5]

    return {
        "total_ventas": len(ventas_validas),
        "ingresos_totales": ingresos_totales,
        "productos_activos": len(productos_activos),
        "clientes_activos": len([cliente for cliente in clientes if cliente["estado"]]),
        "comprobantes_generados": len(comprobantes),
        "stock_bajo": productos_stock_bajo,
        "ultimas_ventas": ventas[:8],
        "productos_mas_vendidos": productos_mas_vendidos,
    }
