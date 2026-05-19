from conexion_supabase import obtener_cliente_supabase


def listar_categorias():
    supabase = obtener_cliente_supabase(use_secret_key=True)
    respuesta = (
        supabase.table("categorias")
        .select("id, nombre")
        .eq("estado", True)
        .order("nombre")
        .execute()
    )
    return respuesta.data
