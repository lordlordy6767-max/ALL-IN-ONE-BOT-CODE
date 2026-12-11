import discord
from discord.ext import commands
import json, random, os, asyncio
from datetime import timedelta
from discord import app_commands

intents = discord.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents, help_command=None)

def load(file):
    if not os.path.exists(file):
        return {}
    with open(file) as f:
        return json.load(f)

def save(file, data):
    with open(file, "w") as f:
        json.dump(data, f, indent=4)

economy = load("economy.json")
warns = load("warns.json")
config = load("config.json")

def get_bal(user_id):
    user_id = str(user_id)
    if user_id not in economy:
        economy[user_id] = {"coins": 0, "level": 1, "xp": 0}
        save("economy.json", economy)
    return economy[user_id]

@bot.event
async def on_ready():
    try:
        synced = await bot.tree.sync()
        print(f"Synced {len(synced)} slash commands")
    except Exception as e:
        print(e)
    print(f"Logged in as {bot.user}")
    await bot.change_presence(activity=discord.Game(name="/help | All In One"))

@bot.event
async def on_message(message):
    if message.author.bot or not message.guild:
        return
    u = get_bal(message.author.id)
    u["xp"] += 5
    if u["xp"] >= u["level"] * 100:
        u["xp"] = 0
        u["level"] += 1
        await message.channel.send(f"🎉 {message.author.mention} leveled up to **Level {u['level']}**!")
    save("economy.json", economy)
    await bot.process_commands(message)

# ========== WELCOME - CUSTOM MESSAGE ==========
@bot.event
async def on_member_join(member):
    gid = str(member.guild.id)
    if gid in config and "welcome_channel" in config[gid]:
        ch = bot.get_channel(config[gid]["welcome_channel"])
        if ch:
            custom = config[gid].get("welcome_message", "👋 Welcome {user} to {server}! You are member #{count}")
            text = custom.replace("{user}", member.mention).replace("{server}", member.guild.name).replace("{count}", str(member.guild.member_count))
            await ch.send(text)
    if gid in config and "autorole" in config[gid]:
        role = member.guild.get_role(config[gid]["autorole"])
        if role:
            try: await member.add_roles(role)
            except: pass

@bot.tree.command(name="setwelcome", description="Set welcome channel")
@app_commands.describe(channel="Welcome channel")
@app_commands.default_permissions(administrator=True)
async def setwelcome(interaction: discord.Interaction, channel: discord.TextChannel):
    gid = str(interaction.guild.id)
    config.setdefault(gid, {})["welcome_channel"] = channel.id
    save("config.json", config)
    await interaction.response.send_message(f"✅ Welcome channel set to {channel.mention}\nNow use `/setwelcomemessage` to set your message!")

@bot.tree.command(name="setwelcomemessage", description="Set your own custom welcome message")
@app_commands.describe(message="Use {user} {server} {count} - Example: Welcome {user} to {server}!")
@app_commands.default_permissions(administrator=True)
async def setwelcomemessage(interaction: discord.Interaction, message: str):
    gid = str(interaction.guild.id)
    config.setdefault(gid, {})["welcome_message"] = message
    save("config.json", config)
    await interaction.response.send_message(f"✅ Welcome message set to:\n`{message}`\n\nPlaceholders:\n`{{user}}` = mentions the new member\n`{{server}}` = server name\n`{{count}}` = member count")

@bot.tree.command(name="setautorole", description="Set auto role")
@app_commands.describe(role="Role to give on join")
@app_commands.default_permissions(administrator=True)
async def setautorole(interaction: discord.Interaction, role: discord.Role):
    gid = str(interaction.guild.id)
    config.setdefault(gid, {})["autorole"] = role.id
    save("config.json", config)
    await interaction.response.send_message(f"✅ Auto-role set to {role.mention}")

# ========== HELP ==========
@bot.tree.command(name="help", description="Show all commands")
async def help_cmd(interaction: discord.Interaction):
    embed = discord.Embed(title="🤖 All In One Bot - Commands", description="All commands are slash commands - just type `/`", color=0x00ff00)
    embed.add_field(name="🛡️ Moderation", value="`/kick` `/ban` `/unban` `/mute` `/unmute` `/warn` `/warnings` `/clear` `/slowmode` `/lock` `/unlock`", inline=False)
    embed.add_field(name="👋 Welcome", value="`/setwelcome` `/setwelcomemessage` `/setautorole`", inline=False)
    embed.add_field(name="💰 Economy", value="`/balance` `/daily` `/work` `/gamble` `/slots` `/pay` `/leaderboard`", inline=False)
    embed.add_field(name="🎉 Fun", value="`/coinflip` `/dice` `/8ball` `/poll` `/giveaway`", inline=False)
    embed.add_field(name="ℹ️ Info", value="`/help` `/ping`", inline=False)
    embed.set_footer(text="All In One Bot | Made by Xcodez")
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="ping", description="Check bot ping")
async def ping(interaction: discord.Interaction):
    await interaction.response.send_message(f"Pong! {round(bot.latency*1000)}ms")

# ========== MODERATION ==========
@bot.tree.command(name="kick", description="Kick a member")
@app_commands.describe(member="Member to kick", reason="Reason")
@app_commands.default_permissions(kick_members=True)
async def kick(interaction: discord.Interaction, member: discord.Member, reason: str = "No reason"):
    await member.kick(reason=reason)
    await interaction.response.send_message(f"👢 {member.mention} kicked | {reason}")

@bot.tree.command(name="ban", description="Ban a member")
@app_commands.describe(member="Member to ban", reason="Reason")
@app_commands.default_permissions(ban_members=True)
async def ban(interaction: discord.Interaction, member: discord.Member, reason: str = "No reason"):
    await member.ban(reason=reason)
    await interaction.response.send_message(f"🔨 {member.mention} banned | {reason}")

@bot.tree.command(name="unban", description="Unban a user by ID")
@app_commands.describe(user_id="User ID to unban")
@app_commands.default_permissions(ban_members=True)
async def unban(interaction: discord.Interaction, user_id: str):
    user = await bot.fetch_user(int(user_id))
    await interaction.guild.unban(user)
    await interaction.response.send_message(f"✅ Unbanned {user}")

@bot.tree.command(name="clear", description="Clear messages")
@app_commands.describe(amount="How many to delete")
@app_commands.default_permissions(manage_messages=True)
async def clear(interaction: discord.Interaction, amount: int = 10):
    await interaction.response.defer()
    await interaction.channel.purge(limit=amount)
    await interaction.followup.send(f"🧹 Cleared {amount} messages", ephemeral=True)

@bot.tree.command(name="mute", description="Timeout a member")
@app_commands.describe(member="Member to mute", minutes="Minutes")
@app_commands.default_permissions(moderate_members=True)
async def mute(interaction: discord.Interaction, member: discord.Member, minutes: int = 10):
    await member.timeout(timedelta(minutes=minutes))
    await interaction.response.send_message(f"🔇 {member.mention} muted for {minutes}m")

@bot.tree.command(name="unmute", description="Unmute a member")
@app_commands.describe(member="Member to unmute")
@app_commands.default_permissions(moderate_members=True)
async def unmute(interaction: discord.Interaction, member: discord.Member):
    await member.timeout(None)
    await interaction.response.send_message(f"🔊 {member.mention} unmuted")

@bot.tree.command(name="warn", description="Warn a member")
@app_commands.describe(member="Member to warn", reason="Reason")
@app_commands.default_permissions(manage_messages=True)
async def warn(interaction: discord.Interaction, member: discord.Member, reason: str = "No reason"):
    uid = str(member.id)
    warns.setdefault(uid, []).append(reason)
    save("warns.json", warns)
    await interaction.response.send_message(f"⚠️ {member.mention} warned | {reason} | Total: {len(warns[uid])}")

@bot.tree.command(name="warnings", description="See warnings of a member")
@app_commands.describe(member="Member to check")
async def warnings(interaction: discord.Interaction, member: discord.Member):
    w = warns.get(str(member.id), [])
    if not w:
        return await interaction.response.send_message("No warnings.")
    await interaction.response.send_message(f"**Warnings for {member}:**\n" + "\n".join([f"{i+1}. {x}" for i, x in enumerate(w)]))

@bot.tree.command(name="slowmode", description="Set slowmode")
@app_commands.describe(seconds="Seconds")
@app_commands.default_permissions(manage_channels=True)
async def slowmode(interaction: discord.Interaction, seconds: int):
    await interaction.channel.edit(slowmode_delay=seconds)
    await interaction.response.send_message(f"🐢 Slowmode set to {seconds}s")

@bot.tree.command(name="lock", description="Lock this channel")
@app_commands.default_permissions(manage_channels=True)
async def lock(interaction: discord.Interaction):
    await interaction.channel.set_permissions(interaction.guild.default_role, send_messages=False)
    await interaction.response.send_message("🔒 Channel locked")

@bot.tree.command(name="unlock", description="Unlock this channel")
@app_commands.default_permissions(manage_channels=True)
async def unlock(interaction: discord.Interaction):
    await interaction.channel.set_permissions(interaction.guild.default_role, send_messages=True)
    await interaction.response.send_message("🔓 Channel unlocked")

# ========== ECONOMY ==========
@bot.tree.command(name="balance", description="Check your coins")
@app_commands.describe(member="Check someone else")
async def balance(interaction: discord.Interaction, member: discord.Member = None):
    m = member or interaction.user
    u = get_bal(m.id)
    await interaction.response.send_message(f"💰 {m.mention} has **{u['coins']}** coins | Level {u['level']} | XP {u['xp']}")

@bot.tree.command(name="daily", description="Claim daily coins")
async def daily(interaction: discord.Interaction):
    u = get_bal(interaction.user.id)
    amount = random.randint(100, 300)
    u["coins"] += amount
    save("economy.json", economy)
    await interaction.response.send_message(f"🎁 Daily reward! You got **{amount}** coins!")

@bot.tree.command(name="work", description="Work to earn coins")
async def work(interaction: discord.Interaction):
    u = get_bal(interaction.user.id)
    amount = random.randint(50, 150)
    jobs = ["programmer", "chef", "streamer", "designer", "driver"]
    u["coins"] += amount
    save("economy.json", economy)
    await interaction.response.send_message(f"💼 You worked as a {random.choice(jobs)} and earned **{amount}** coins!")

@bot.tree.command(name="gamble", description="Gamble your coins")
@app_commands.describe(amount="Amount to gamble")
async def gamble(interaction: discord.Interaction, amount: int):
    u = get_bal(interaction.user.id)
    if amount > u["coins"]:
        return await interaction.response.send_message("You don't have enough coins!")
    if random.random() < 0.5:
        u["coins"] += amount
        await interaction.response.send_message(f"🎉 You won! +{amount} coins")
    else:
        u["coins"] -= amount
        await interaction.response.send_message(f"💔 You lost! -{amount} coins")
    save("economy.json", economy)

@bot.tree.command(name="slots", description="Play slots")
@app_commands.describe(amount="Amount to bet")
async def slots(interaction: discord.Interaction, amount: int = 50):
    u = get_bal(interaction.user.id)
    if amount > u["coins"]:
        return await interaction.response.send_message("Not enough coins!")
    emojis = ["🍒", "🍋", "⭐", "💎", "7️⃣"]
    result = [random.choice(emojis) for _ in range(3)]
    msg = " ".join(result)
    if result[0] == result[1] == result[2]:
        win = amount * 3
        u["coins"] += win
        await interaction.response.send_message(f"{msg}\n🎰 JACKPOT! +{win} coins")
    else:
        u["coins"] -= amount
        await interaction.response.send_message(f"{msg}\n😢 Lost -{amount} coins")
    save("economy.json", economy)

@bot.tree.command(name="pay", description="Pay someone coins")
@app_commands.describe(member="Who to pay", amount="Amount")
async def pay(interaction: discord.Interaction, member: discord.Member, amount: int):
    sender = get_bal(interaction.user.id)
    receiver = get_bal(member.id)
    if amount > sender["coins"]:
        return await interaction.response.send_message("Not enough coins!")
    sender["coins"] -= amount
    receiver["coins"] += amount
    save("economy.json", economy)
    await interaction.response.send_message(f"💸 {interaction.user.mention} gave {amount} coins to {member.mention}")

@bot.tree.command(name="leaderboard", description="Top richest users")
async def leaderboard(interaction: discord.Interaction):
    sorted_users = sorted(economy.items(), key=lambda x: x[1]["coins"], reverse=True)[:10]
    text = ""
    for i, (uid, data) in enumerate(sorted_users, 1):
        try:
            user = await bot.fetch_user(int(uid))
            text += f"{i}. {user.name} - {data['coins']} coins\n"
        except: pass
    await interaction.response.send_message(f"🏆 **Leaderboard**\n{text or 'No data yet'}")

# ========== FUN ==========
@bot.tree.command(name="coinflip", description="Flip a coin")
async def coinflip(interaction: discord.Interaction):
    await interaction.response.send_message(f"🪙 {random.choice(['Heads!', 'Tails!'])}")

@bot.tree.command(name="dice", description="Roll a dice")
async def dice(interaction: discord.Interaction):
    await interaction.response.send_message(f"🎲 You rolled a **{random.randint(1,6)}**")

@bot.tree.command(name="8ball", description="Ask the magic 8ball")
@app_commands.describe(question="Your question")
async def eightball(interaction: discord.Interaction, question: str):
    answers = ["Yes!", "No!", "Maybe...", "Definitely!", "Ask again later", "100% yes", "Nah"]
    await interaction.response.send_message(f"🎱 Question: {question}\nAnswer: {random.choice(answers)}")

@bot.tree.command(name="poll", description="Create a poll")
@app_commands.describe(question="Poll question")
async def poll(interaction: discord.Interaction, question: str):
    await interaction.response.send_message(f"📊 **Poll:** {question}\nReact with ✅ or ❌")
    msg = await interaction.original_response()
    await msg.add_reaction("✅")
    await msg.add_reaction("❌")

@bot.tree.command(name="giveaway", description="Start a giveaway")
@app_commands.describe(seconds="How long", prize="Prize")
@app_commands.default_permissions(manage_messages=True)
async def giveaway(interaction: discord.Interaction, seconds: int, prize: str):
    await interaction.response.send_message(f"🎉 **GIVEAWAY** 🎉\nPrize: **{prize}**\nReact with 🎉 to enter! Ends in {seconds}s")
    msg = await interaction.original_response()
    await msg.add_reaction("🎉")
    await asyncio.sleep(seconds)
    msg = await interaction.channel.fetch_message(msg.id)
    users = [u async for u in msg.reactions[0].users() if not u.bot]
    if users:
        winner = random.choice(users)
        await interaction.channel.send(f"🎉 Winner of **{prize}** is {winner.mention}!")
    else:
        await interaction.channel.send("No one entered.")

bot.run("YOUR_BOT_TOKEN_HERE")