import os
import xml.etree.ElementTree as ET
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from conexion_supabase import obtener_cliente_supabase


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COMPROBANTES_DIR = os.path.join(BASE_DIR, "comprobantes")
PDF_DIR = os.path.join(COMPROBANTES_DIR, "pdf")
XML_DIR = os.path.join(COMPROBANTES_DIR, "xml")

EMPRESA = {
    "ruc": "20123456789",
    "nombre_comercial": "GRUPO N4",
    "razon_social": "GRUPO N4 S.A.C.",
    "direccion": "AV. PRINCIPAL 123",
    "distrito": "LIMA",
    "provincia": "LIMA",
    "departamento": "LIMA",
    "correo": "admin@grupon4.com",
    "telefono": "01-234455",
}


def _asegurar_directorios():
    os.makedirs(PDF_DIR, exist_ok=True)
    os.makedirs(XML_DIR, exist_ok=True)


def _formato_monto(valor):
    return f"{float(valor):.2f}"


def _fecha_hora(fecha_texto):
    fecha = datetime.fromisoformat(fecha_texto.replace("Z", "+00:00"))
    return fecha.date().isoformat(), fecha.time().replace(microsecond=0).isoformat()


def _tipo_comprobante(cliente):
    if cliente["tipo_documento"] == "RUC":
        return "factura", "F001", "01", "6"
    return "boleta", "B001", "03", "1"


def _numero_comprobante():
    return datetime.now().strftime("%Y%m%d%H%M%S")


def obtener_datos_comprobante(venta_id):
    supabase = obtener_cliente_supabase(use_secret_key=True)
    respuesta = (
        supabase.table("ventas")
        .select(
            "*, clientes(*), detalle_ventas(*, productos(sku, nombre, descripcion))"
        )
        .eq("id", venta_id)
        .limit(1)
        .execute()
    )
    if not respuesta.data:
        raise ValueError("No se encontro la venta para generar comprobante.")
    return respuesta.data[0]


def generar_comprobante_pdf(venta, serie, numero):
    _asegurar_directorios()
    cliente = venta["clientes"]
    nombre_archivo = f"{serie}-{numero}.pdf"
    ruta_pdf = os.path.join(PDF_DIR, nombre_archivo)
    estilos = getSampleStyleSheet()
    historia = []

    historia.append(Paragraph(EMPRESA["razon_social"], estilos["Title"]))
    historia.append(Paragraph(f"RUC: {EMPRESA['ruc']}", estilos["Normal"]))
    historia.append(Paragraph(EMPRESA["direccion"], estilos["Normal"]))
    historia.append(Spacer(1, 12))
    historia.append(Paragraph(f"COMPROBANTE: {serie}-{numero}", estilos["Heading2"]))
    historia.append(Paragraph(f"Venta: {venta['codigo_venta']}", estilos["Normal"]))
    historia.append(Paragraph(f"Cliente: {cliente['nombre_razon_social']}", estilos["Normal"]))
    historia.append(
        Paragraph(
            f"{cliente['tipo_documento']}: {cliente['numero_documento']}",
            estilos["Normal"],
        )
    )
    historia.append(Paragraph(f"Direccion: {cliente.get('direccion') or '-'}", estilos["Normal"]))
    historia.append(Spacer(1, 12))

    datos_tabla = [["SKU", "Producto", "Cantidad", "Precio", "Subtotal"]]
    for detalle in venta["detalle_ventas"]:
        producto = detalle["productos"]
        datos_tabla.append(
            [
                producto["sku"],
                producto["nombre"],
                str(detalle["cantidad"]),
                f"S/ {_formato_monto(detalle['precio_unitario'])}",
                f"S/ {_formato_monto(detalle['subtotal'])}",
            ]
        )

    tabla = Table(datos_tabla, colWidths=[75, 190, 70, 80, 80])
    tabla.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("ALIGN", (2, 1), (-1, -1), "RIGHT"),
            ]
        )
    )
    historia.append(tabla)
    historia.append(Spacer(1, 12))
    historia.append(Paragraph(f"Subtotal: S/ {_formato_monto(venta['subtotal'])}", estilos["Normal"]))
    historia.append(Paragraph(f"Descuento: S/ {_formato_monto(venta['descuento'])}", estilos["Normal"]))
    historia.append(Paragraph(f"IGV 18%: S/ {_formato_monto(venta['igv'])}", estilos["Normal"]))
    historia.append(Paragraph(f"Total: S/ {_formato_monto(venta['total'])}", estilos["Heading2"]))

    documento = SimpleDocTemplate(ruta_pdf, pagesize=A4)
    documento.build(historia)
    return ruta_pdf


def generar_comprobante_xml(venta, serie, numero, tipo_codigo, cliente_scheme):
    _asegurar_directorios()
    cliente = venta["clientes"]
    fecha, hora = _fecha_hora(venta["fecha_venta"])
    nombre_archivo = f"{serie}-{numero}.xml"
    ruta_xml = os.path.join(XML_DIR, nombre_archivo)

    ns = {
        "": "urn:oasis:names:specification:ubl:schema:xsd:Invoice-2",
        "cac": "urn:oasis:names:specification:ubl:schema:xsd:CommonAggregateComponents-2",
        "cbc": "urn:oasis:names:specification:ubl:schema:xsd:CommonBasicComponents-2",
        "ext": "urn:oasis:names:specification:ubl:schema:xsd:CommonExtensionComponents-2",
    }
    for prefijo, uri in ns.items():
        ET.register_namespace(prefijo, uri)

    def tag(prefijo, nombre):
        uri = ns[prefijo]
        return f"{{{uri}}}{nombre}"

    invoice = ET.Element(tag("", "Invoice"))
    extensiones = ET.SubElement(invoice, tag("ext", "UBLExtensions"))
    extension = ET.SubElement(extensiones, tag("ext", "UBLExtension"))
    ET.SubElement(extension, tag("ext", "ExtensionContent"))
    ET.SubElement(invoice, tag("cbc", "UBLVersionID")).text = "2.1"
    ET.SubElement(invoice, tag("cbc", "CustomizationID")).text = "2.0"
    ET.SubElement(invoice, tag("cbc", "ID")).text = f"{serie}-{numero}"
    ET.SubElement(invoice, tag("cbc", "IssueDate")).text = fecha
    ET.SubElement(invoice, tag("cbc", "IssueTime")).text = hora
    tipo = ET.SubElement(invoice, tag("cbc", "InvoiceTypeCode"), {"listID": "0101"})
    tipo.text = tipo_codigo
    ET.SubElement(invoice, tag("cbc", "Note"), {"languageLocaleID": "1000"}).text = (
        f"TOTAL S/ {_formato_monto(venta['total'])}"
    )
    ET.SubElement(invoice, tag("cbc", "DocumentCurrencyCode")).text = "PEN"

    supplier = ET.SubElement(invoice, tag("cac", "AccountingSupplierParty"))
    supplier_party = ET.SubElement(supplier, tag("cac", "Party"))
    supplier_id = ET.SubElement(supplier_party, tag("cac", "PartyIdentification"))
    ET.SubElement(supplier_id, tag("cbc", "ID"), {"schemeID": "6"}).text = EMPRESA["ruc"]
    supplier_name = ET.SubElement(supplier_party, tag("cac", "PartyName"))
    ET.SubElement(supplier_name, tag("cbc", "Name")).text = EMPRESA["nombre_comercial"]
    supplier_legal = ET.SubElement(supplier_party, tag("cac", "PartyLegalEntity"))
    ET.SubElement(supplier_legal, tag("cbc", "RegistrationName")).text = EMPRESA["razon_social"]

    customer = ET.SubElement(invoice, tag("cac", "AccountingCustomerParty"))
    customer_party = ET.SubElement(customer, tag("cac", "Party"))
    customer_id = ET.SubElement(customer_party, tag("cac", "PartyIdentification"))
    ET.SubElement(customer_id, tag("cbc", "ID"), {"schemeID": cliente_scheme}).text = cliente[
        "numero_documento"
    ]
    customer_legal = ET.SubElement(customer_party, tag("cac", "PartyLegalEntity"))
    ET.SubElement(customer_legal, tag("cbc", "RegistrationName")).text = cliente[
        "nombre_razon_social"
    ]

    tax_total = ET.SubElement(invoice, tag("cac", "TaxTotal"))
    ET.SubElement(tax_total, tag("cbc", "TaxAmount"), {"currencyID": "PEN"}).text = _formato_monto(
        venta["igv"]
    )
    subtotal_tax = ET.SubElement(tax_total, tag("cac", "TaxSubtotal"))
    ET.SubElement(
        subtotal_tax, tag("cbc", "TaxableAmount"), {"currencyID": "PEN"}
    ).text = _formato_monto(float(venta["subtotal"]) - float(venta["descuento"]))
    ET.SubElement(subtotal_tax, tag("cbc", "TaxAmount"), {"currencyID": "PEN"}).text = _formato_monto(
        venta["igv"]
    )
    tax_category = ET.SubElement(subtotal_tax, tag("cac", "TaxCategory"))
    tax_scheme = ET.SubElement(tax_category, tag("cac", "TaxScheme"))
    ET.SubElement(tax_scheme, tag("cbc", "ID")).text = "1000"
    ET.SubElement(tax_scheme, tag("cbc", "Name")).text = "IGV"
    ET.SubElement(tax_scheme, tag("cbc", "TaxTypeCode")).text = "VAT"

    monetary = ET.SubElement(invoice, tag("cac", "LegalMonetaryTotal"))
    ET.SubElement(
        monetary, tag("cbc", "LineExtensionAmount"), {"currencyID": "PEN"}
    ).text = _formato_monto(venta["subtotal"])
    ET.SubElement(
        monetary, tag("cbc", "TaxInclusiveAmount"), {"currencyID": "PEN"}
    ).text = _formato_monto(venta["total"])
    ET.SubElement(monetary, tag("cbc", "PayableAmount"), {"currencyID": "PEN"}).text = _formato_monto(
        venta["total"]
    )

    for indice, detalle in enumerate(venta["detalle_ventas"], start=1):
        producto = detalle["productos"]
        linea = ET.SubElement(invoice, tag("cac", "InvoiceLine"))
        ET.SubElement(linea, tag("cbc", "ID")).text = str(indice)
        ET.SubElement(linea, tag("cbc", "InvoicedQuantity"), {"unitCode": "NIU"}).text = str(
            detalle["cantidad"]
        )
        ET.SubElement(
            linea, tag("cbc", "LineExtensionAmount"), {"currencyID": "PEN"}
        ).text = _formato_monto(detalle["subtotal"])
        item = ET.SubElement(linea, tag("cac", "Item"))
        ET.SubElement(item, tag("cbc", "Description")).text = producto["nombre"]
        seller = ET.SubElement(item, tag("cac", "SellersItemIdentification"))
        ET.SubElement(seller, tag("cbc", "ID")).text = producto["sku"]
        price = ET.SubElement(linea, tag("cac", "Price"))
        ET.SubElement(price, tag("cbc", "PriceAmount"), {"currencyID": "PEN"}).text = _formato_monto(
            detalle["precio_unitario"]
        )

    arbol = ET.ElementTree(invoice)
    arbol.write(ruta_xml, encoding="utf-8", xml_declaration=True)
    return ruta_xml


def registrar_comprobante(venta_id):
    venta = obtener_datos_comprobante(venta_id)
    cliente = venta["clientes"]
    tipo_comprobante, serie, tipo_codigo, cliente_scheme = _tipo_comprobante(cliente)
    numero = _numero_comprobante()
    ruta_pdf = generar_comprobante_pdf(venta, serie, numero)
    ruta_xml = generar_comprobante_xml(venta, serie, numero, tipo_codigo, cliente_scheme)

    supabase = obtener_cliente_supabase(use_secret_key=True)
    comprobante = {
        "venta_id": venta_id,
        "tipo_comprobante": tipo_comprobante,
        "serie": serie,
        "numero": numero,
        "ruta_pdf": ruta_pdf,
        "ruta_xml": ruta_xml,
        "estado": "generado",
    }
    respuesta = supabase.table("comprobantes").insert(comprobante).execute()
    return respuesta.data[0] if respuesta.data else comprobante
