import os
import logging
import re

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

CHANNEL = "@NexoDigitalES"
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.effective_message.reply_text(
        "¡Hola! Soy Estrella, el bot de Nexo Digital. ✨\n\n"
        "Estoy aquí para ayudarte. 🚀"
    )


async def my_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user

    if user:
        await update.effective_message.reply_text(
            f"Tu ID de Telegram es: {user.id}"
        )


async def publish(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    message = update.effective_message
    admin_id = os.getenv("ADMIN_ID")

    if not user or not message:
        return

    if not admin_id or str(user.id) != admin_id.strip():
        await message.reply_text("No tienes permiso para publicar.")
        return

    if not context.args:
        await message.reply_text(
            "Escribe el contenido después de /publicar."
        )
        return

    text = " ".join(context.args)

    try:
        await context.bot.send_message(
            chat_id=CHANNEL,
            text=text,
        )
        await message.reply_text("¡Publicado correctamente! 🚀")

    except Exception:
        logger.exception("Error publicando")
        await message.reply_text(
            "No he podido publicar. Comprueba mis permisos."
        )


async def handle_message(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    message = update.effective_message

    if not message or not message.text:
        return

    if update.effective_chat.type in ("group", "supergroup"):
        username = context.bot_data.get("bot_username", "")

        mentioned = bool(
            username and re.search(
                rf"(?<!\w)@{re.escape(username)}(?!\w)",
                message.text,
                re.IGNORECASE,
            )
        )

        replied = message.reply_to_message
        is_reply = (
            replied is not None
            and replied.from_user is not None
            and replied.from_user.id == context.bot.id
        )

        if not mentioned and not is_reply:
            return

    text = message.text.lower()

    if any(word in text for word in ("hola", "buenas", "hey")):
        answer = "¡Holaaa! ✨ ¿Qué tal? ¿En qué puedo ayudarte?"
    elif "quién eres" in text or "quien eres" in text:
        answer = (
            "Soy Estrella, el asistente de Nexo Digital. "
            "¡Estoy aquí para ayudarte! 🚀"
        )
    elif "nexo digital" in text:
        answer = (
            "¡Nexo Digital! Tu espacio de tecnología, "
            "inteligencia artificial e innovación. 💙"
        )
    elif "gracias" in text:
        answer = "¡De nada! Para eso estoy. 😊"
    else:
        answer = (
            "¡Te he leído! 😊 Todavía estoy aprendiendo. "
            "Cuéntame un poco más."
        )

    await message.reply_text(answer)


async def post_init(application: Application):
    bot = await application.bot.get_me()
    application.bot_data["bot_username"] = bot.username or ""

    logger.info("Bot conectado: @%s", bot.username)


def main():
    token = os.getenv("BOT_TOKEN")

    if not token:
        raise RuntimeError("Falta configurar BOT_TOKEN.")

    app = (
        Application.builder()
        .token(token)
        .post_init(post_init)
        .build()
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("miid", my_id))
    app.add_handler(CommandHandler("publicar", publish))

    app.add_handler(
        MessageHandler(
            filters.TEXT & ~filters.COMMAND,
            handle_message,
        )
    )

    app.run_polling()


if __name__ == "__main__":
    main()