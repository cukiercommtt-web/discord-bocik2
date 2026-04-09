import discord
from discord.ext import commands

intents = discord.Intents.default()
intents.guilds = True
intents.members = True
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

# === KONFIGURACJA ===
CATEGORY_ID = 1490409161173762108
SUPPORT_ROLE_IDS = [1487714931221598279, 1487714841132007444]

# === PRZYCISK ZAMYKANIA ===
class CloseButton(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="❌ Zamknij ticket", style=discord.ButtonStyle.red)
    async def close(self, interaction: discord.Interaction, button: discord.ui.Button):
        if not any(role.id in SUPPORT_ROLE_IDS for role in interaction.user.roles):
            return await interaction.response.send_message("Nie masz uprawnień!", ephemeral=True)

        await interaction.response.send_message("Zamykanie ticketa...", ephemeral=True)
        await interaction.channel.delete()

# === TWORZENIE TICKETA ===
async def create_ticket(interaction, name, fields_text):
    guild = interaction.guild
    category = guild.get_channel(CATEGORY_ID)
    user = interaction.user

    overwrites = {
        guild.default_role: discord.PermissionOverwrite(read_messages=False),
        user: discord.PermissionOverwrite(read_messages=True, send_messages=True),
    }

    for role_id in SUPPORT_ROLE_IDS: 
        role = guild.get_role(role_id)
        if role:
            overwrites[role] = discord.PermissionOverwrite(read_messages=True, send_messages=True)

    channel = await guild.create_text_channel(
        name=f"ticket-{user.name}",
        category=category,
        overwrites=overwrites
    )

    embed = discord.Embed(
        title=f"{guild.name} • {name}",
        color=discord.Color.green()
    )

    embed.set_image(url="https://cdn.discordapp.com/attachments/1464192700323467267/1487734929230925824/file_00000000c1ec72438e3df4a635749a98.png")
    embed.set_thumbnail(url=user.display_avatar.url)

    embed.description = f"""
👤 **Informacje o użytkowniku:**
> Ping: {user.mention}  
> Nick: {user.name}  
> ID: {user.id}  

📋 **Zebrane informacje:**
{fields_text}
"""

    support_mentions = " ".join([f"<@&{r}>" for r in SUPPORT_ROLE_IDS])

    await channel.send(
        content=f"{user.mention} {support_mentions}",
        embed=embed,
        view=CloseButton()
    )

    await interaction.response.send_message(f"Ticket utworzony: {channel.mention}", ephemeral=True)

# === SELECT MENU ===
class TicketSelect(discord.ui.Select):
    def __init__(self):
        options = [
            discord.SelectOption(label="💸 Zakup"),
            discord.SelectOption(label="❗ Zgłoszenie"),
            discord.SelectOption(label="🎁 Odbiór nagrody"),
            discord.SelectOption(label="💱 Midleman"),
        ]
        super().__init__(placeholder="🚀 Rozwiń menu", options=options)

    async def callback(self, interaction: discord.Interaction):
        if self.values[0] == "💸 Zakup":
            await interaction.response.send_modal(ZakupModal())
        elif self.values[0] == "❗ Zgłoszenie":
            await interaction.response.send_modal(ZgloszenieModal())
        elif self.values[0] == "🎁 Odbiór nagrody":
            await interaction.response.send_modal(NagrodaModal())
        elif self.values[0] == "💱 Midleman":
            await interaction.response.send_modal(MidlemanModal())

class TicketView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(TicketSelect())

# === MODALE ===

class ZakupModal(discord.ui.Modal, title="Zakup"):
    produkt = discord.ui.TextInput(label="Co chcesz zakupić?", placeholder="Przykład: Garama 15zł")
    platnosc = discord.ui.TextInput(label="Jaką metodą płatności?", placeholder="Przykład: Blik")

    async def on_submit(self, interaction: discord.Interaction):
        desc = f"""
• Jaki produkt: {self.produkt}
• Metoda płatności: {self.platnosc}
"""
        await create_ticket(interaction, "💸 Zakup", desc)

class ZgloszenieModal(discord.ui.Modal, title="Zgłoszenie"):
    zgloszenie = discord.ui.TextInput(label="Co chcesz zgłosić?", placeholder="Przykład: Scamer z tt")

    async def on_submit(self, interaction: discord.Interaction):
        desc = f"""
• Rodzaj zgłoszenia: {self.zgloszenie}
"""
        await create_ticket(interaction, "❗ Zgłoszenie", desc)

class NagrodaModal(discord.ui.Modal, title="Odbiór nagrody"):
    nagroda = discord.ui.TextInput(label="Co wygrałeś(-aś)?", placeholder="Przykład: Dragon Cannelloni")
    wymogi = discord.ui.TextInput(label="Czy spełniłeś(-aś) wszystkie wymogi?", placeholder="Przykład: Tak/Nie")

    async def on_submit(self, interaction: discord.Interaction):
        desc = f"""
• Wygrana: {self.nagroda}
• Czy wypełniono wymogi: {self.wymogi}
"""
        await create_ticket(interaction, "🎁 Odbiór nagrody", desc)

class MidlemanModal(discord.ui.Modal, title="Midleman"):
    trade = discord.ui.TextInput(label="Jak duży jest trade?", placeholder="Przykład: Mały")
    za_co = discord.ui.TextInput(label="Za co się tradujecie?", placeholder="Przykład: Garama za 20zl")

    async def on_submit(self, interaction: discord.Interaction):
        desc = f"""
• Rozmiar trade: {self.trade}
• Jak wygląda trade: {self.za_co}
"""
        await create_ticket(interaction, "💱 Midleman", desc)

# === KOMENDA ===

@bot.command()
async def tickety(ctx):
    embed = discord.Embed(
        title="🚀 ᴄᴜᴋɪᴇʀ ᴄᴏᴍᴍᴜɴɪᴛʏ × Tickety",
        description="🎟️ Aby utworzyć ticketa wybierz jedną z opcji poniżej!",
        color=discord.Color.blue()
    )
    embed.set_image(url="https://cdn.discordapp.com/attachments/1464192700323467267/1487734929230925824/file_00000000c1ec72438e3df4a635749a98.png?ex=69d8105f&is=69d6bedf&hm=1db6a70a546bd33d46d16ec180a787359509de193109d048777e816129bd033a&")

    await ctx.send(embed=embed, view=TicketView())

# === START ===

import os
bot.run(os.getenv("TOKEN"))

import discord
from discord.ext import commands
from captcha.image import ImageCaptcha
import random
import string

intents = discord.Intents.default()
intents.message_content = True
intents.guilds = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

# === KONFIGURACJA ===
VERIFY_ROLE_ID = 1487714626316800091  # ID roli po weryfikacji

captcha_codes = {}

# === INFO ===
@bot.event
async def on_ready():
    print(f"Zalogowano jako {bot.user}")

# === PRZYCISK ===
class VerifyButton(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="✅ Weryfikacja", style=discord.ButtonStyle.green)
    async def verify(self, interaction: discord.Interaction, button: discord.ui.Button):
        code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=5))
        captcha_codes[interaction.user.id] = code

        image = ImageCaptcha()
        data = image.generate(code)

        file = discord.File(fp=data, filename="captcha.png")

        await interaction.response.send_message(
            "🔐 Wpisz kod z obrazka NA CZACIE (po prostu napisz go tutaj):",
            file=file,
            ephemeral=True
        )

# === SPRAWDZANIE WIADOMOŚCI ===
@bot.event
async def on_message(message):
    if message.author.bot:
        return

    user_id = message.author.id

    # jeśli user ma captcha
    if user_id in captcha_codes:
        if message.content.lower() == captcha_codes[user_id].lower():
            role = message.guild.get_role(VERIFY_ROLE_ID)
            await message.author.add_roles(role)

            del captcha_codes[user_id]

            await message.reply("✅ Zweryfikowano!")
        else:
            await message.reply("❌ Zły kod, spróbuj ponownie!")

    await bot.process_commands(message)

# === KOMENDA PANELU ===
@bot.command()
async def weryfikacja(ctx):
    embed = discord.Embed(
        title="🚀 ᴄᴜᴋɪᴇʀ ᴄᴏᴍᴍᴜɴɪᴛʏ × Weryfikacja",
        description="👤 Aby się zweryfikować kliknij przycisk poniżej",
        color=discord.Color.green()
    )

    await ctx.send(embed=embed, view=VerifyButton())

# === START ===
import os
bot.run(os.getenv("TOKEN"))

