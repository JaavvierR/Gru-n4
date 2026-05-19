from conexion_supabase import obtener_cliente_supabase


def insertar_producto_prueba():
    supabase = obtener_cliente_supabase(use_secret_key=True)

    categoria = (
        supabase.table("categorias")
        .select("id")
        .eq("nombre", "Tecnologia")
        .limit(1)
        .execute()
    )

    categoria_id = categoria.data[0]["id"] if categoria.data else None

    producto = {
        "sku": "TEC-TEST-001",
        "nombre": "Producto de prueba desde Python",
        "descripcion": "Registro insertado para validar la conexion con Supabase",
        "categoria_id": categoria_id,
        "precio_unitario": 35.90,
        "stock_actual": 15,
        "stock_minimo": 5,
    }

    respuesta = supabase.table("productos").insert(producto).execute()

    print("Producto insertado correctamente:")
    print(respuesta.data)


if __name__ == "__main__":
    insertar_producto_prueba()
