import os
import discord
import random
from discord.ext import commands

# إعدادات البوت
intents = discord.Intents.default()
intents.message_content = True
intents.presences = True
intents.members = True

bot = commands.Bot(command_prefix='!', intents=intents)

# معرفات الرتب
BOOSTER_ROLE_ID = 1523325683294670945 
PREMIUM_ROLE_ID = 1523498644702101644

def get_accounts(service):
    try:
        with open(f"{service}.txt", "r") as f:
            return [line.strip() for line in f.readlines() if line.strip()]
    except FileNotFoundError:
        return []

def has_status(member):
    for activity in member.activities:
        if isinstance(activity, discord.CustomActivity):
            if activity.name and "Blaze Cloud On Top" in activity.name:
                return True
    return False

# --- أوامر المودرن ---

@bot.command()
async def status(ctx):
    is_active = has_status(ctx.author)
    embed = discord.Embed(
        title="✨ حالة التحقق",
        description=f"**الاسم:** {ctx.author.mention}\n**الحالة:** {'✅ مُفعل' if is_active else '❌ غير مُفعل'}",
        color=discord.Color.green() if is_active else discord.Color.red()
    )
    embed.set_thumbnail(url=ctx.author.display_avatar.url)
    embed.set_footer(text="نظام Blaze Cloud المطور")
    await ctx.send(embed=embed)

@bot.command()
async def gen(ctx, service: str = None):
    if not service:
        embed = discord.Embed(title="⚠️ خطأ", description="يرجى تحديد الخدمة: `!gen [minecraft/hytale/steam]`", color=discord.Color.orange())
        return await ctx.send(embed=embed)

    if not has_status(ctx.author):
        embed = discord.Embed(title="🚫 وصول مرفوض", description="يجب وضع `Blaze Cloud On Top` في الـ Status للوصول!", color=discord.Color.red())
        return await ctx.send(embed=embed)

    service = service.lower()
    user_roles = [role.id for role in ctx.author.roles]

    # التحقق من الرتب
    if (service == "steam" and PREMIUM_ROLE_ID not in user_roles) or \
       (service == "hytale" and BOOSTER_ROLE_ID not in user_roles):
        return await ctx.send("🔒 الرتبة المطلوبة غير متوفرة لديك!")

    accounts = get_accounts(service)
    if not accounts:
        return await ctx.send("📉 عذراً، المخزون فارغ!")

    account = accounts.pop(0) if service == "minecraft" else random.choice(accounts)
    if service == "minecraft":
        with open("minecraft.txt", "w") as f: f.write("\n".join(accounts))

    embed = discord.Embed(title=f"🎉 تم بنجاح!", description=f"إليك حساب **{service.upper()}** الخاص بك:", color=discord.Color.purple())
    embed.add_field(name="🔑 الحساب:", value=f"`{account}`", inline=False)
    
    try:
        await ctx.author.send(embed=embed)
        await ctx.send(f"✅ تم إرسال الحساب في الخاص يا {ctx.author.mention}")
    except discord.Forbidden:
        await ctx.send("⚠️ **يرجى فتح الخاص (Open your DMs)!**")

@bot.command()
async def stock(ctx):
    mc = len(get_accounts("minecraft"))
    embed = discord.Embed(title="📊 حالة المخزون المحدثة", color=discord.Color.blue())
    embed.add_field(name="⛏️ Minecraft", value=f"**{mc}** حساب", inline=True)
    embed.add_field(name="⚔️ Hytale", value="**Unlimited**", inline=True)
    embed.add_field(name="🎮 Steam", value="**Unlimited**", inline=True)
    await ctx.send(embed=embed)

# تأكد من هذا السطر تحديداً
token = os.environ.get('TOKEN')
if not token:
    print("خطأ: لم يتم العثور على التوكن!")
else:
    bot.run(token)