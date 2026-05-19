from conexion_supabase import obtener_cliente_supabase


def probar_conexion():
    supabase = obtener_cliente_supabase(use_secret_key=True)

    respuesta = (
        supabase.table("productos")
        .select("id, sku, nombre, precio_unitario, stock_actual")
        .limit(10)
        .execute()
    )

    productos = respuesta.data

    print("Conexion exitosa con Supabase.")

    if not productos:
        print("No hay productos registrados todavia.")
        return

    print("Productos encontrados:")
    for producto in productos:
        print(
            f"- {producto['sku']} | {producto['nombre']} | "
            f"S/ {producto['precio_unitario']} | Stock: {producto['stock_actual']}"
        )


if __name__ == "__main__":
    probar_conexion()
