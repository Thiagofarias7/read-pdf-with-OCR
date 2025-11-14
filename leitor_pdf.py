import fitz  
import pytesseract
from PIL import Image, ImageEnhance, ImageFilter

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas


pytesseract.pytesseract.tesseract_cmd = r"C:/seu_caminho_para_o_tesseract"

def extrair_texto_pdf(caminho_pdf):
    texto_final = ""

    with fitz.open(caminho_pdf) as pdf:
        print(f"Aplicando OCR, pois o PDF parece ser escaneado...")

        for i, pagina in enumerate(pdf, start=1):
            pix = pagina.get_pixmap(dpi=800)
            img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)

            img = img.convert('L')  # escala de cinza
            img = ImageEnhance.Contrast(img).enhance(2)  # aumenta contraste
            img = img.filter(ImageFilter.SHARPEN)  # aumenta nitidez
            

            texto_ocr = pytesseract.image_to_string(img, lang='por+eng')

            print(f"--- Página {i} ---")
            print(texto_ocr[:500])  
            texto_final += f"\n--- Página {i} ---\n" + texto_ocr + "\n"

    return texto_final


if __name__ == "__main__":
    arquivo = "nome_do_arquivo.pdf"
    texto = extrair_texto_pdf(arquivo)

    print("\n======= TEXTO FINAL =======\n")
    print(texto)
saida_pdf = "resultado.pdf"
pdf = canvas.Canvas(saida_pdf, pagesize=A4)
largura, altura = A4

import re

paginas_texto = re.split(r"--- Página\s+\d+\s+---", texto)
if not paginas_texto[0].strip():
    paginas_texto = paginas_texto[1:]


print(f"Detectadas {len(paginas_texto)} páginas de texto para o PDF...")


for i, conteudo in enumerate(paginas_texto, start=1):
    if not conteudo.strip():
        continue

    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(50, altura - 50, f"Página {i}")
    pdf.setFont("Helvetica", 11)

    y = altura - 80
    for linha in conteudo.splitlines():
        pdf.drawString(50, y, linha[:110])  # limita comprimento por linha
        y -= 14
        if y < 50:  # quebra de página
            pdf.showPage()
            y = altura - 50
            pdf.setFont("Helvetica-Bold", 14)
            pdf.drawString(50, altura - 50, f"Página {i} (cont.)")
            pdf.setFont("Helvetica", 11)

    pdf.showPage()

pdf.save()

print(f"✅ Texto salvo como PDF: {saida_pdf}")
