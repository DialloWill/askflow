import discord
from discord import app_commands
from discord.ext import commands

from bot.storage import load_qa_pairs, add_qa_pair, remove_qa_pair, edit_qa_pair

MAX_QUESTION_LEN = 300
MAX_ANSWER_LEN = 1500


class FAQCommands(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="faq_add", description="Add a new FAQ entry")
    @app_commands.describe(question="The question users might ask", answer="The answer to give")
    @app_commands.checks.has_permissions(manage_guild=True)
    async def faq_add(self, interaction: discord.Interaction, question: str, answer: str):
        if len(question) > MAX_QUESTION_LEN or len(answer) > MAX_ANSWER_LEN:
            await interaction.response.send_message(
                f"Question or answer is too long. Keep questions under {MAX_QUESTION_LEN} "
                f"characters and answers under {MAX_ANSWER_LEN}.",
                ephemeral=True,
            )
            return

        add_qa_pair(question, answer)
        await interaction.response.send_message(
            f"Added:\n**Q:** {question}\n**A:** {answer}", ephemeral=True
        )

    @app_commands.command(name="faq_list", description="List all FAQ entries")
    async def faq_list(self, interaction: discord.Interaction):
        qa_pairs = load_qa_pairs()

        if not qa_pairs:
            await interaction.response.send_message("No FAQ entries yet.", ephemeral=True)
            return

        lines = [
            f"**{i + 1}.** Q: {pair['question']}\n   A: {pair['answer']}"
            for i, pair in enumerate(qa_pairs)
        ]
        message = "\n\n".join(lines)

        # Discord caps messages at 2000 chars — split if the list gets long
        if len(message) <= 2000:
            await interaction.response.send_message(message, ephemeral=True)
        else:
            await interaction.response.send_message(
                "FAQ list is long, sending in parts...", ephemeral=True
            )
            chunk = ""
            for line in lines:
                if len(chunk) + len(line) + 2 > 2000:
                    await interaction.followup.send(chunk, ephemeral=True)
                    chunk = ""
                chunk += line + "\n\n"
            if chunk:
                await interaction.followup.send(chunk, ephemeral=True)

    @app_commands.command(name="faq_remove", description="Remove an FAQ entry by number (see /faq_list)")
    @app_commands.describe(number="The entry number from /faq_list")
    @app_commands.checks.has_permissions(manage_guild=True)
    async def faq_remove(self, interaction: discord.Interaction, number: int):
        removed = remove_qa_pair(number - 1)  # convert 1-indexed input to 0-indexed
        if removed:
            await interaction.response.send_message(f"Removed entry {number}.", ephemeral=True)
        else:
            await interaction.response.send_message(
                f"No entry {number} found. Use /faq_list to see valid numbers.", ephemeral=True
            )

    @app_commands.command(name="faq_edit", description="Edit an FAQ entry by number (see /faq_list)")
    @app_commands.describe(
        number="The entry number from /faq_list",
        question="New question text (leave blank to keep current)",
        answer="New answer text (leave blank to keep current)",
    )
    @app_commands.checks.has_permissions(manage_guild=True)
    async def faq_edit(
        self,
        interaction: discord.Interaction,
        number: int,
        question: str = None,
        answer: str = None,
    ):
        if question is None and answer is None:
            await interaction.response.send_message(
                "Provide at least a new question or answer.", ephemeral=True
            )
            return

        if question is not None and len(question) > MAX_QUESTION_LEN:
            await interaction.response.send_message(
                f"Question is too long. Keep it under {MAX_QUESTION_LEN} characters.",
                ephemeral=True,
            )
            return

        if answer is not None and len(answer) > MAX_ANSWER_LEN:
            await interaction.response.send_message(
                f"Answer is too long. Keep it under {MAX_ANSWER_LEN} characters.",
                ephemeral=True,
            )
            return

        updated = edit_qa_pair(number - 1, question=question, answer=answer)
        if updated:
            await interaction.response.send_message(f"Updated entry {number}.", ephemeral=True)
        else:
            await interaction.response.send_message(
                f"No entry {number} found. Use /faq_list to see valid numbers.", ephemeral=True
            )
            
    async def cog_app_command_error(
        self, interaction: discord.Interaction, error: app_commands.AppCommandError
    ):
        if isinstance(error, app_commands.MissingPermissions):
            await interaction.response.send_message(
                "You don't have permission to manage FAQs. Ask a server admin or moderator.",
                ephemeral=True,
            )
        else:
            await interaction.response.send_message(
                "Something went wrong running that command.", ephemeral=True
            )
            raise error

async def setup(bot):
    await bot.add_cog(FAQCommands(bot))