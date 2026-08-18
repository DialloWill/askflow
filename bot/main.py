import logging

import discord
from discord.ext import commands

from bot.config import DISCORD_BOT_TOKEN
from bot.matcher import match_question
from bot.storage import load_qa_pairs

# Flip to logging.DEBUG when you need to see matcher.py's DEBUG output
# (top candidate, score, threshold, LLM match result).
logging.basicConfig(
    level=logging.DEBUG,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)

logger = logging.getLogger(__name__)

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)


@bot.event
async def setup_hook():
    # Load the FAQ admin commands (slash commands) and sync them with Discord.
    # setup_hook runs once, before on_ready, before the bot connects to the gateway.
    await bot.load_extension("bot.commands")
    synced = await bot.tree.sync()
    logger.info("Synced %d slash command(s)", len(synced))


@bot.event
async def on_ready():
    print(f"AskFlow is online as {bot.user}")


@bot.event
async def on_message(message):
    # Ignore the bot's own messages to avoid infinite loops
    if message.author == bot.user:
        return

    qa_pairs = load_qa_pairs()
    answer = match_question(message.content, qa_pairs)

    if answer:
        await message.channel.send(answer)

    # Required so other commands (like slash commands) can still work
    await bot.process_commands(message)


if __name__ == "__main__":
    bot.run(DISCORD_BOT_TOKEN)