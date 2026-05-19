IGV = 0.18


def calcular_subtotal(cantidad, precio_unitario):
    return round(cantidad * precio_unitario, 2)


def calcular_igv(monto_neto):
    return round(monto_neto * IGV, 2)


def calcular_total(subtotal, descuento=0):
    monto_neto = subtotal - descuento
    igv = calcular_igv(monto_neto)
    total = monto_neto + igv
    return {
        "subtotal": round(subtotal, 2),
        "descuento": round(descuento, 2),
        "igv": igv,
        "total": round(total, 2),
    }
