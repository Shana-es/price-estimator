#!/usr/bin/env python3
"""
Telegram Price Estimator Bot

Flow:
- /start or /help: show instructions
- /estimate: start a conversation:
    1) ask for total price
    2) ask for number of products
    3) compute main_price = total / count
       added_30 = main_price * 0.30
       final_price = main_price + added_30
    4) reply with breakdown

Requires: python-telegram-bot (v20+)
Install: pip install python-telegram-bot
"""

import logging
import os
from typing import Tuple

from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
    ConversationHandler,
    MessageHandler,
    filters,
)

# Conversation states
TOTAL, COUNT = range(2)

# Configure logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)


def parse_float(s: str) -> float:
    """
    Try to parse a float from a string, allowing commas as thousand separators.
    Raises ValueError if invalid.
    """
    s_clean = s.strip().replace(",", "")
    return float(s_clean)


def parse_int(s: str) -> int:
    s_clean = s.strip()
    return int(float(s_clean))  # allow "4.0" -> 4


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "Hi! I'm a Price Estimator bot.\n\n"
        "Use /estimate to estimate the per-item price and add 30% to it.\n"
        "You can cancel at any time with /cancel."
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await start(update, context)


async def estimate_start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.message.reply_text(
        "Please send the TOTAL price for all products (e.g. 1234.56).\n"
        "You can use commas as thousand separators, like 1,234.56."
    )
    return TOTAL


async def receive_total(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    text = update.message.text or ""
    try:
        total = parse_float(text)
        if total < 0:
            raise ValueError("Total must be non-negative")
    except Exception:
        await update.message.reply_text(
            "I couldn't read that as a valid total price. Please send a number like 1234.56."
        )
        return TOTAL

    context.user_data["total"] = total
    await update.message.reply_text("Got it. Now send the NUMBER of products (integer > 0).")
    return COUNT


async def receive_count(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    text = update.message.text or ""
    try:
        count = parse_int(text)
        if count <= 0:
            raise ValueError("Count must be > 0")
    except Exception:
        await update.message.reply_text(
            "I couldn't read that as a valid number of products. Please send an integer greater than 0."
        )
        return COUNT

    total = context.user_data.get("total")
    if total is None:
        await update.message.reply_text(
            "Unexpected error: total price not found. Please restart with /estimate."
        )
        return ConversationHandler.END

    main_price = total / count
    added_30 = main_price * 0.30
    final_price = main_price + added_30

    # Format to two decimals
    def fmt(x: float) -> str:
        return f"{x:,.2f}"

    reply = (
        f"Results:\n"
        f"- Total price: {fmt(total)}\n"
        f"- Number of products: {count}\n\n"
        f"- Main price (per item) = total / count = {fmt(main_price)}\n"
        f"- 30% of main price = {fmt(added_30)}\n"
        f"- Final price per item (main + 30%) = {fmt(final_price)}"
    )

    await update.message.reply_text(reply)
    return ConversationHandler.END


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    await update.message.reply_text("Operation cancelled. Use /estimate to start again.")
    return ConversationHandler.END


def main() -> None:
    token = os.getenv("TELEGRAM_TOKEN", "YOUR_TELEGRAM_BOT_TOKEN_HERE")
    if token == "YOUR_TELEGRAM_BOT_TOKEN_HERE":
        logger.warning(
            "No TELEGRAM_TOKEN found in environment. Edit the script or set TELEGRAM_TOKEN env var."
        )

    app = ApplicationBuilder().token(token).build()

    conv_handler = ConversationHandler(
        entry_points=[CommandHandler("estimate", estimate_start)],
        states={
            TOTAL: [MessageHandler(filters.TEXT & ~filters.Command, receive_total)],
            COUNT: [MessageHandler(filters.TEXT & ~filters.Command, receive_count)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
        conversation_timeout=300,  # seconds
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(conv_handler)
    app.add_handler(CommandHandler("cancel", cancel))

    logger.info("Bot starting...")
    app.run_polling()


if __name__ == "__main__":
    main()
