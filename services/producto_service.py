from conexion_supabase import obtener_cliente_supabase


def listar_productos():
    supabase = obtener_cliente_supabase(use_secret_key=True)
    respuesta = (
        supabase.table("productos")
        .select("id, sku, nombre, descripcion, precio_unitario, stock_actual, stock_minimo, estado")
        .order("nombre")
        .execute()
    )
    return respuesta.data


def crear_producto(producto):
    supabase = obtener_cliente_supabase(use_secret_key=True)
    respuesta = supabase.table("productos").insert(producto).execute()
    return respuesta.data[0] if respuesta.data else None


def buscar_producto_por_sku(sku):
    supabase = obtener_cliente_supabase(use_secret_key=True)
    respuesta = (
        supabase.table("productos")
        .select("*")
        .eq("sku", sku)
        .limit(1)
        .execute()
    )
    return respuesta.data[0] if respuesta.data else None


def actualizar_producto(producto_id, cambios):
    supabase = obtener_cliente_supabase(use_secret_key=True)
    respuesta = (
        supabase.table("productos")
        .update(cambios)
        .eq("id", producto_id)
        .execute()
    )
    return respuesta.data[0] if respuesta.data else None


def desactivar_producto(producto_id):
    return actualizar_producto(producto_id, {"estado": False})
