from fpdf import FPDF
from datetime import datetime
import os

def generar_ticket_pdf(folio, carrito, cliente, metodo_pago):
    # 1. Obtener la ruta absoluta (completa) de tu proyecto
    directorio_base = os.path.abspath(os.getcwd())
    carpeta_tickets = os.path.join(directorio_base, "tickets")

    # Crear carpeta para tickets si no existe
    if not os.path.exists(carpeta_tickets):
        os.makedirs(carpeta_tickets)

    pdf = FPDF(format=(80, 150))
    pdf.add_page()
    pdf.set_auto_page_break(auto=True, margin=5)

    # --- Encabezado ---
    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 8, "InvSys", ln=True, align="C")
    pdf.set_font("Arial", "", 8)
    pdf.cell(0, 5, f"Fecha: {datetime.now().strftime('%d/%m/%Y %H:%M')}", ln=True, align="C")
    pdf.cell(0, 5, f"Folio: # {folio}", ln=True, align="C")
    pdf.cell(0, 5, f"Cliente: {cliente}", ln=True, align="C")
    pdf.ln(5)

    # --- Cabecera de la tabla ---
    pdf.set_font("Arial", "B", 8)
    pdf.cell(35, 5, "Producto", border="B")
    pdf.cell(10, 5, "Cant", border="B", align="C")
    pdf.cell(15, 5, "Precio", border="B", align="R")
    pdf.ln(6)

    # --- Desglose de productos ---
    total = 0
    pdf.set_font("Arial", "", 8)
    for item in carrito:
        nombre = str(item['nombre'])[:18]
        cant = item['cantidad']
        precio = item['precio_unit']
        subtotal = cant * precio
        total += subtotal
        
        pdf.cell(35, 5, nombre)
        pdf.cell(10, 5, str(cant), align="C")
        pdf.cell(15, 5, f"${precio:.2f}", align="R")
        pdf.ln(5)

    # --- Totales ---
    pdf.ln(3)
    pdf.set_font("Arial", "B", 9)
    pdf.cell(45, 7, "TOTAL:", align="R")
    pdf.cell(15, 7, f"${total:.2f}", align="R")
    pdf.ln(7)
    
    # --- Pie de página ---
    pdf.set_font("Arial", "I", 8)
    pdf.cell(0, 5, f"Método de pago: {metodo_pago}", ln=True, align="C")
    pdf.cell(0, 10, "¡Gracias por su compra!", ln=True, align="C")

    # 2. Guardar usando la ruta absoluta
    nombre_archivo = f"ticket_{folio}.pdf"
    ruta_absoluta_pdf = os.path.join(carpeta_tickets, nombre_archivo)
    
    pdf.output(ruta_absoluta_pdf)
    
    # Devolver la ruta completa para que Windows la encuentre sin problemas
    return ruta_absoluta_pdf