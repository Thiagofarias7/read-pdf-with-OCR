import fitz  # PyMuPDF
import pytesseract
from PIL import Image, ImageEnhance, ImageFilter

#import fitz  # PyMuPDF
#import pytesseract
#from PIL import Image, ImageEnhance, ImageFilter
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas


# Caminho para o executável do Tesseract
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

def extrair_texto_pdf(caminho_pdf):
    texto_final = ""

    # Abre o PDF
    with fitz.open(caminho_pdf) as pdf:
        print(f"Aplicando OCR, pois o PDF parece ser escaneado...")

        for i, pagina in enumerate(pdf, start=1):
            # Converte a página em imagem (pixmap)
            pix = pagina.get_pixmap(dpi=800)
            img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)

            # Pré-processamento pra melhorar OCR
            img = img.convert('L')  # escala de cinza
            img = ImageEnhance.Contrast(img).enhance(2)  # aumenta contraste
            img = img.filter(ImageFilter.SHARPEN)  # aumenta nitidez
            
           # img.save(f"pagina_{i}.jpg")

            # Aplica OCR
            texto_ocr = pytesseract.image_to_string(img, lang='por+eng')

            print(f"--- Página {i} ---")
            print(texto_ocr[:500])  # mostra um pedaço do texto extraído

            texto_final += f"\n--- Página {i} ---\n" + texto_ocr + "\n"

    return texto_final


# 🔹 EXECUÇÃO
if __name__ == "__main__":
    arquivo = "ID61.pdf"  # troque aqui pelo nome do seu PDF
    texto = extrair_texto_pdf(arquivo)

    print("\n======= TEXTO FINAL =======\n")
    print(texto)
saida_pdf = "resultado.pdf"
pdf = canvas.Canvas(saida_pdf, pagesize=A4)
largura, altura = A4

# Divide o texto em páginas (usando seus marcadores de página)
import re

# divide o texto em páginas usando o marcador "--- Página X ---"
paginas_texto = re.split(r"--- Página\s+\d+\s+---", texto)
# remove o primeiro item vazio (antes da página 1)
if not paginas_texto[0].strip():
    paginas_texto = paginas_texto[1:]


print(f"Detectadas {len(paginas_texto)} páginas de texto para o PDF...")


for i, conteudo in enumerate(paginas_texto, start=1):
    if not conteudo.strip():
        continue

    pdf.setFont("Helvetica-Bold", 14)
    pdf.drawString(50, altura - 50, f"Página {i}")
    pdf.setFont("Helvetica", 11)

    # Divide o texto em linhas para caber na página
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