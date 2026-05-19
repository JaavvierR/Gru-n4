from datetime import datetime
from random import randint

from conexion_supabase import obtener_cliente_supabase
from reports.comprobante_pdf import registrar_comprobante
from utils.calculos import calcular_total


def listar_ventas():
    supabase = obtener_cliente_supabase(use_secret_key=True)
    respuesta = (
        supabase.table("ventas")
        .select(
            "id, codigo_venta, fecha_venta, subtotal, descuento, igv, total, "
            "metodo_pago, estado, clientes(nombre_razon_social)"
        )
        .order("fecha_venta", desc=True)
        .execute()
    )
    return respuesta.data


def generar_codigo_venta():
    fecha = datetime.now().strftime("%Y%m%d%H%M%S")
    return f"V-{fecha}-{randint(100, 999)}"


def registrar_venta(cliente_id, items, metodo_pago, descuento=0):
    if not cliente_id:
        raise ValueError("Selecciona un cliente.")
    if not items:
        raise ValueError("Agrega al menos un producto a la venta.")

    supabase = obtener_cliente_supabase(use_secret_key=True)

    subtotal = round(sum(item["cantidad"] * item["precio_unitario"] for item in items), 2)
    if descuento > subtotal:
        raise ValueError("El descuento no puede ser mayor al subtotal.")

    totales = calcular_total(subtotal, descuento)
    codigo_venta = generar_codigo_venta()

    productos_actualizados = []
    for item in items:
        producto_respuesta = (
            supabase.table("productos")
            .select("id, sku, nombre, stock_actual, stock_minimo, estado")
            .eq("id", item["producto_id"])
            .limit(1)
            .execute()
        )
        if not producto_respuesta.data:
            raise ValueError(f"El producto {item['sku']} ya no existe.")

        producto = producto_respuesta.data[0]
        if not producto["estado"]:
            raise ValueError(f"El producto {producto['sku']} esta inactivo.")
        if item["cantidad"] > producto["stock_actual"]:
            raise ValueError(
                f"Stock insuficiente para {producto['sku']}. "
                f"Disponible: {producto['stock_actual']}."
            )

        nuevo_stock = producto["stock_actual"] - item["cantidad"]
        productos_actualizados.append(
            {
                "id": producto["id"],
                "sku": producto["sku"],
                "nombre": producto["nombre"],
                "stock_actual": producto["stock_actual"],
                "stock_minimo": producto["stock_minimo"],
                "nuevo_stock": nuevo_stock,
            }
        )

    venta = {
        "codigo_venta": codigo_venta,
        "cliente_id": cliente_id,
        "subtotal": totales["subtotal"],
        "descuento": totales["descuento"],
        "igv": totales["igv"],
        "total": totales["total"],
        "metodo_pago": metodo_pago,
        "estado": "pendiente_envio",
    }
    venta_creada = supabase.table("ventas").insert(venta).execute().data[0]

    detalles = [
        {
            "venta_id": venta_creada["id"],
            "producto_id": item["producto_id"],
            "cantidad": item["cantidad"],
            "precio_unitario": item["precio_unitario"],
            "descuento": 0,
            "subtotal": round(item["cantidad"] * item["precio_unitario"], 2),
        }
        for item in items
    ]
    supabase.table("detalle_ventas").insert(detalles).execute()

    pago = {
        "venta_id": venta_creada["id"],
        "metodo_pago": metodo_pago,
        "monto": totales["total"],
        "estado": "aprobado",
        "codigo_operacion": f"OP-{codigo_venta}",
    }
    supabase.table("pagos").insert(pago).execute()

    for producto in productos_actualizados:
        supabase.table("productos").update({"stock_actual": producto["nuevo_stock"]}).eq(
            "id", producto["id"]
        ).execute()

        if producto["nuevo_stock"] <= producto["stock_minimo"]:
            alerta = {
                "producto_id": producto["id"],
                "stock_actual": producto["nuevo_stock"],
                "stock_minimo": producto["stock_minimo"],
                "mensaje": (
                    f"El producto {producto['sku']} quedo con stock bajo "
                    f"({producto['nuevo_stock']})."
                ),
            }
            supabase.table("alertas_stock").insert(alerta).execute()

    venta_creada["comprobante"] = registrar_comprobante(venta_creada["id"])
    return venta_creada
