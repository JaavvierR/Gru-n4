from conexion_supabase import obtener_cliente_supabase


def listar_clientes():
    supabase = obtener_cliente_supabase(use_secret_key=True)
    respuesta = (
        supabase.table("clientes")
        .select(
            "id, tipo_documento, numero_documento, nombre_razon_social, direccion, "
            "correo, telefono, tipo_cliente, estado"
        )
        .order("nombre_razon_social")
        .execute()
    )
    return respuesta.data


def crear_cliente(cliente):
    supabase = obtener_cliente_supabase(use_secret_key=True)
    respuesta = supabase.table("clientes").insert(cliente).execute()
    return respuesta.data[0] if respuesta.data else None


def buscar_cliente_por_documento(numero_documento):
    supabase = obtener_cliente_supabase(use_secret_key=True)
    respuesta = (
        supabase.table("clientes")
        .select("*")
        .eq("numero_documento", numero_documento)
        .limit(1)
        .execute()
    )
    return respuesta.data[0] if respuesta.data else None


def actualizar_cliente(cliente_id, cambios):
    supabase = obtener_cliente_supabase(use_secret_key=True)
    respuesta = (
        supabase.table("clientes")
        .update(cambios)
        .eq("id", cliente_id)
        .execute()
    )
    return respuesta.data[0] if respuesta.data else None


def desactivar_cliente(cliente_id):
    return actualizar_cliente(cliente_id, {"estado": False})
