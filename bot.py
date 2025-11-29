from telegram import Update
from telegram.ext import ApplicationBuilder, MessageHandler, filters, ContextTypes, CommandHandler
from script import generar_comprobante
import psycopg2
import os

# =========================
#   CONFIGURACIÓN
# =========================
TOKEN = os.getenv("BOT_TOKEN")  # Usa variable de entorno en Railway
ADMIN_ID = 5770838874           # ← Tu user_id como admin
DATABASE_URL = os.getenv("DATABASE_URL")

# =========================
#   CONEXIÓN DB
# =========================
def get_conn():
    return psycopg2.connect(DATABASE_URL, sslmode="require")

def init_db():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id_usuario BIGINT PRIMARY KEY,
            creditos INT DEFAULT 0
        )
    """)
    conn.commit()
    cur.close()
    conn.close()

def registrar_usuario(user_id):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("INSERT INTO usuarios (id_usuario, creditos) VALUES (%s, 0) ON CONFLICT DO NOTHING", (user_id,))
    conn.commit()
    cur.close()
    conn.close()

def obtener_creditos(user_id):
    registrar_usuario(user_id)
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT creditos FROM usuarios WHERE id_usuario=%s", (user_id,))
    result = cur.fetchone()
    cur.close()
    conn.close()
    return result[0] if result else 0

def sumar_creditos(user_id, cantidad):
    registrar_usuario(user_id)
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("UPDATE usuarios SET creditos = creditos + %s WHERE id_usuario=%s", (cantidad, user_id))
    conn.commit()
    cur.close()
    conn.close()

def restar_credito(user_id):
    registrar_usuario(user_id)
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("UPDATE usuarios SET creditos = creditos - 1 WHERE id_usuario=%s", (user_id,))
    conn.commit()
    cur.close()
    conn.close()

# =========================
#   COMANDOS
# =========================
async def dar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_user.id != ADMIN_ID:
        return await update.message.reply_text("❌ No tienes permiso para usar este comando.")

    if len(context.args) < 2:
        return await update.message.reply_text("Uso correcto: /dar <user_id> <creditos>")

    try:
        user_id = int(context.args[0])
        creditos = int(context.args[1])
        sumar_creditos(user_id, creditos)
        await update.message.reply_text(f"✅ Se dieron {creditos} créditos al usuario {user_id}.")
    except ValueError:
        await update.message.reply_text("⚠️ Los parámetros deben ser números válidos.")

async def info(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    saldo = obtener_creditos(user_id)
    mensaje = (
        f"📋 Información de tu cuenta:\n\n"
        f"🆔 ID: {user_id}\n"
        f"💳 Créditos: {saldo}"
    )
    await update.message.reply_text(mensaje)

# =========================
#   GENERAR PRODUCTO
# =========================
async def generar(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    saldo = obtener_creditos(user_id)

    if saldo <= 0:
        return await update.message.reply_text("⚠️ No tienes créditos. Pídele al admin que te asigne más.")

    try:
        datos = update.message.text.strip().split("/")
        if len(datos) != 3:
            return await update.message.reply_text("❌ Formato incorrecto. Usa: nombre/monto/número. Sin espacios ni signos.")

        nombre, monto, numero = datos
        archivo = generar_comprobante(nombre, monto, numero)

        # Resta 1 crédito
        restar_credito(user_id)
        saldo_restante = obtener_creditos(user_id)

        with open(archivo, "rb") as img:
            await update.message.reply_photo(
                photo=img,
                caption=f"✅ Comprobante generado.\nGastaste 1 crédito, te quedan {saldo_restante}."
            )

        os.remove(archivo)  # Limpieza opcional
    except Exception as e:
        await update.message.reply_text(f"⚠️ Error: {e}")

# =========================
#   MAIN
# =========================
def main():
    init_db()
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("dar", dar))
    app.add_handler(CommandHandler("info", info))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, generar))

    print("🤖 Bot en ejecución...")
    app.run_polling()

if __name__ == "__main__":
    main()