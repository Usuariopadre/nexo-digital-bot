import logging
import os
import re
import secrets

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

CHANNEL = "@NexoDigitalES"


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.effective_message:
        await update.effective_message.reply_text(
            "¡Hola! Soy Estrella, el bot de Nexo Digital. ✨\n\n"
            "Estoy aquí para ayudarte. 🚀"
        )


async def my_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    message = update.effective_message
    if user and message:
        await message.reply_text(f"Tu ID de Telegram es: {user.id}")


async def publish(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    message = update.effective_message
    admin_id = os.getenv("ADMIN_ID", "").strip()

    if not user or not message:
        return

    if not admin_id or str(user.id) != admin_id:
        await message.reply_text("No tienes permiso para publicar.")
        return

    if not context.args:
        await message.reply_text("Escribe el contenido después de /publicar.")
        return

    try:
        await context.bot.send_message(chat_id=CHANNEL, text=" ".join(context.args))
        await message.reply_text("¡Publicado correctamente! 🚀")
    except Exception:
        logger.exception("Error publicando en el canal")
        await message.reply_text("No he podido publicar. Comprueba mis permisos.")


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message = update.effective_message
    chat = update.effective_chat
    if not message or not message.text or not chat:
        return

    # En grupos, Estrella solo responde si la mencionan o contestan a uno de sus mensajes.
    if chat.type in ("group", "supergroup"):
        username = context.bot_data.get("bot_username", "")
        mentioned = bool(
            username
            and re.search(
                rf"(?<!\w)@{re.escape(username)}(?!\w)",
                message.text,
                re.IGNORECASE,
            )
        )
        replied = message.reply_to_message
        is_reply_to_bot = bool(
            replied
            and replied.from_user
            and replied.from_user.id == context.bot.id
        )
        if not mentioned and not is_reply_to_bot:
            return

    text = message.text.lower()
    if any(word in text for word in ("hola", "buenas", "hey")):
        answer = "¡Holaaa! ✨ ¿Qué tal? ¿En qué puedo ayudarte?"
    elif "quién eres" in text or "quien eres" in text:
        answer = "Soy Estrella, el asistente de Nexo Digital. ¡Estoy aquí para ayudarte! 🚀"
    elif "nexo digital" in text:
        answer = "¡Nexo Digital! Tu espacio de tecnología, inteligencia artificial e innovación. 💙"
    elif "gracias" in text:
        answer = "¡De nada! Para eso estoy. 😊"
    else:
        answer = "¡Te he leído! 😊 Todavía estoy aprendiendo. Cuéntame un poco más."

    await message.reply_text(answer)


async def post_init(application: Application):
    bot = await application.bot.get_me()
    application.bot_data["bot_username"] = bot.username or ""
    logger.info("Bot conectado: @%s", bot.username)


def main():
    token = os.getenv("BOT_TOKEN", "").strip()
    external_url = os.getenv("RENDER_EXTERNAL_URL", "").strip().rstrip("/")
    port = int(os.getenv("PORT", "10000"))

    if not token:
        raise RuntimeError("Falta configurar la variable BOT_TOKEN en el alojamiento.")
    if not external_url:
        raise RuntimeError("Falta la variable RENDER_EXTERNAL_URL de Render.")

    # Se puede definir WEBHOOK_SECRET en el panel del alojamiento.
    # Si no se define, se genera uno para esta ejecución.
    webhook_secret = os.getenv("WEBHOOK_SECRET", "").strip() or secrets.token_urlsafe(32)

    app = (
        Application.builder()
        .token(token)
        .post_init(post_init)
        .build()
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("miid", my_id))
    app.add_handler(CommandHandler("publicar", publish))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    app.run_webhook(
        listen="0.0.0.0",
        port=port,
        url_path="telegram",
        webhook_url=f"{external_url}/telegram",
        secret_token=webhook_secret,
        allowed_updates=Update.ALL_TYPES,
    )


if __name__ == "__main__":
    main()
