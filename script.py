from PIL import Image, ImageDraw, ImageFont
from datetime import datetime
import pytz
import os

# ===============================
# Posiciones en la plantilla
# ===============================
POS_NOMBRE = (84, 1130)   # Debajo de "Para"
POS_MONTO  = (84, 1282)   # Debajo de "¿Cuánto?"
POS_NUMERO = (84, 1428)   # Debajo de "Número Nequi"
POS_FECHA  = (84, 1576)   # Debajo de "Fecha"
POS_HORA_SUP = (48, 30)   # Esquina superior izquierda (hora del celular)

# Diccionario de meses en español
MESES = {
    "01": "enero", "02": "febrero", "03": "marzo",
    "04": "abril", "05": "mayo", "06": "junio",
    "07": "julio", "08": "agosto", "09": "septiembre",
    "10": "octubre", "11": "noviembre", "12": "diciembre"
}

# ===============================
# Función para dar formato COP
# ===============================
def formato_cop(valor):
    valor = float(valor)
    return f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

# ===============================
# Función para dar formato al número Nequi
# ===============================
def formato_numero(numero):
    numero = numero.replace(" ", "")
    if len(numero) == 10:
        return f"{numero[:3]} {numero[3:6]} {numero[6:]}"
    return numero

# ===============================
# Función para capitalizar nombres
# ===============================
def formato_nombre(nombre):
    return nombre.title()

# ===============================
# Función para generar comprobante
# ===============================
def generar_comprobante(nombre, monto, numero):
    plantilla = Image.open("plantilla.png").convert("RGBA")
    draw = ImageDraw.Draw(plantilla)

    # Cargar fuentes
    font = ImageFont.truetype("Roboto-Regular.ttf", 42)
    font_hora = ImageFont.truetype("Roboto-Regular.ttf", 39)

    # Hora Bogotá
    bogota = pytz.timezone("America/Bogota")
    ahora = datetime.now(bogota)

    # Hora superior (24h)
    hora_superior = ahora.strftime("%H:%M")

    # Fecha con mes en español
    dia = ahora.strftime("%d")
    mes = MESES[ahora.strftime("%m")]
    anio = ahora.strftime("%Y")

    # Hora inferior en 12h con AM/PM
    hora_inferior = ahora.strftime("%I:%M %p")

    fecha_actual = f"{dia} de {mes} del {anio} a las {hora_inferior}"

    # Formatos
    monto_formateado = formato_cop(monto)
    numero_formateado = formato_numero(numero)
    nombre_formateado = formato_nombre(nombre)

    # Colocar los datos en la plantilla
    draw.text(POS_NOMBRE, nombre_formateado, font=font, fill="black")
    draw.text(POS_MONTO, f"${monto_formateado}", font=font, fill="black")
    draw.text(POS_NUMERO, numero_formateado, font=font, fill="black")
    draw.text(POS_FECHA, fecha_actual, font=font, fill="black")

    # Hora en la parte superior izquierda (24h)
    draw.text(POS_HORA_SUP, hora_superior, font=font_hora, fill="white")

    # Guardar archivo con nombre dinámico
    salida = f"voucher_{numero}.png"
    plantilla.save(salida)
    return salida

# ===============================
# Modo interactivo
# ===============================
if __name__ == "__main__":
    os.system("clear")
    print("\033[1;36m" + "="*40)
    print("      🧾 GENERADOR DE COMPROBANTES")
    print("="*40 + "\033[0m")

    nombre = input("👉 Escribe el nombre: \033[1;33m")
    print("\033[0m", end="")

    monto = input("👉 Escribe el monto: \033[1;33m")
    print("\033[0m", end="")

    numero = input("👉 Escribe el número Nequi: \033[1;33m")
    print("\033[0m", end="")

    print("\n\033[1;34mGenerando comprobante...\033[0m\n")
    archivo = generar_comprobante(nombre, monto, numero)

    print(f"\033[1;32m✅ Comprobante creado correctamente: {archivo}\033[0m")
    print("\033[1;36m¡Listo! Revisa la imagen en tu carpeta de Termux.\033[0m")