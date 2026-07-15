# Price Estimator Telegram Bot

This repository contains a simple Telegram bot written in Python that estimates the per-item price of a product bundle and adds 30% to the per-item price.

Features
- Conversation-based bot using python-telegram-bot (v20+)
- Commands:
  - /start or /help — show instructions
  - /estimate — begin estimation (asks for total price, then number of products)
  - /cancel — cancel the conversation

Files included
- price_estimator_bot.py — main bot script
- requirements.txt — Python dependencies
- Procfile — for Heroku (worker)
- Dockerfile — to build a container image
- price-estimator-bot.service — example systemd unit for VPS deployment
- .gitignore — common ignores

Getting started (local)
1. Create a bot with BotFather on Telegram and get the bot token.
2. Set the token in your environment:
   - Linux/macOS: export TELEGRAM_TOKEN="123456:ABC-DEF..."
   - Windows (PowerShell): $env:TELEGRAM_TOKEN = "123456:ABC-DEF..."
3. Install dependencies:
   pip install -r requirements.txt
4. Run the bot:
   python price_estimator_bot.py

Deployment
- Heroku: use the included Procfile and set TELEGRAM_TOKEN in Config Vars; scale the worker to 1.
- Render / Railway: create a Background Worker, set the build command to `pip install -r requirements.txt` and start command to `python price_estimator_bot.py`.
- Docker: build and run the container.
- systemd: copy the example unit file and update paths/user.

Security
- Do not commit your TELEGRAM_TOKEN. Use environment variables or secret managers on hosting platforms.

If you want, I can:
- Configure this repository with a webhook-based bot instead of polling.
- Open a PR with changes or set up GitHub Actions to build a Docker image.

