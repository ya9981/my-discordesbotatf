import discord
from discord.ext import commands
import asyncio
from collections import defaultdict
import datetime
import random

intents = discord.Intents.all()
bot = commands.Bot(command_prefix="/", intents=intents)
user_messages = defaultdict(list)

# دمجنا كل أحداث on_ready في مكان واحد لتجنب التكرار
@bot.event
async def on_ready():
    await bot.tree.sync() 
    await bot.change_presence(activity=discord.Game(name="Mr_rk"))
    print(f"✅ تم تشغيل البوت ومزامنة الأوامر: {bot.user}")

@bot.event
async def on_message(message):
    if message.author == bot.user:
        return

    # 🛑 [1] نظام منع السبام (Anti-Spam)
    now = datetime.datetime.now()
    user_id = message.author.id
    user_messages[user_id].append(now)
    user_messages[user_id] = [t for t in user_messages[user_id] if (now - t).total_seconds() < 4]
    
    if len(user_messages[user_id]) > 3:
        try:
            await message.delete()
            duration = datetime.timedelta(minutes=1)
            await message.author.timeout(duration, reason="إرسال سبام وتكرار الرسائل بسرعة")
            await message.channel.send(f"{message.author.mention} تم إعطاؤك ميوت لمدة دقيقة بسبب السبام! 🤫 اركد شوي.")
            user_messages[user_id].clear()
            return  
        except discord.Forbidden:
            print("خطأ: البوت لا يملك صلاحية عزل الأعضاء لمنع السبام!")
        except Exception as e:
            print(f"حدث خطأ في نظام السبام: {e}")

    # 🛑 [2] نظام الكلمات الممنوعة
    bad_words = ["خرا", "منغولي", "حمار"]
    if any(word in message.content.lower() for word in bad_words):
        try:
            await message.delete()
            duration = datetime.timedelta(minutes=5)
            await message.author.timeout(duration, reason="استخدام كلمات ممنوعة")
            await message.channel.send(f"{message.author.mention} ممنوع السب يا غالي! تم حذفها وعزلك 5 دقائق. ❌")
            return
        except discord.Forbidden:
            print("خطأ: صلاحية الميوت مفقودة في نظام المسبات!")
        except Exception as e:
            print(f"حدث خطأ: {e}")

    if message.content.lower() == "السلام عليكم":
        await message.reply("وعليكم السلام ورحمة الله وبركاته! 👋")

    if message.content.lower() == "hi":
        await message.reply("yoo")

    if message.content.lower() == "كيفك":
        await message.reply("أنا بوت أعمل بأعلى كفاءة! 🤖")

    if message.content.lower() == "تعديل":
        msg = await message.channel.send("...جاري معالجة البيانات")
        await asyncio.sleep(2) 
        await msg.edit(content="✨ تم التعديل بنجاح وبسرعة ✨")

from discord import app_commands

@bot.tree.command(name="say", description="يجعل البوت يكرر كلامك")
@app_commands.describe(text="الكلام الذي تريد من البوت قوله")
async def say(interaction: discord.Interaction, text: str):
    await interaction.response.send_message(text)

    await bot.process_commands(text)

@bot.tree.command(name="time", description="الوقت الحالي في السيرفر")
async def time(interaction: discord.Interaction):
    
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    await interaction.response.send_message(f"⏰ الوقت الحالي في السيرفر هو: {now}")
from discord import app_commands

@bot.tree.command(name="clear", description="مسح عدد معين من الرسائل")
@app_commands.checks.has_permissions(manage_messages=True)
async def clear(interaction: discord.Interaction, amount: int):
    # مسح الرسائل (نضيف 1 لمسح أمر الـ slash نفسه أيضاً)
    await interaction.channel.purge(limit=amount )
    
    # الرد على المستخدم
    await interaction.response.send_message(f"✅ تم مسح {amount} رسالة بنجاح!", delete_after=5)

@bot.tree.command(name="userinfo", description="يعرض معلومات عن العضو")
async def userinfo(interaction: discord.Interaction, member: discord.Member = None):
    member = member or interaction.user
    embed = discord.Embed(title=f"معلومات عن {member.name}", color=discord.Color.blue())
    embed.add_field(name="الآيدي:", value=member.id, inline=True)
    embed.add_field(name="تاريخ الانضمام:", value=member.joined_at.strftime("%Y-%m-%d"), inline=True)
    await interaction.response.send_message(embed=embed)

@bot.tree.command(name="roll", description="رمي نرد عشوائي")
async def roll(interaction: discord.Interaction):
    number = random.randint(1, 6)
    await interaction.response.send_message(f"🎲 طلع لك الرقم: {number}")

@bot.tree.command(name="ping", description="عرض بينج البوت الحالي")
async def ping(interaction: discord.Interaction):
    latency_ms = round(bot.latency * 1000)
    await interaction.response.send_message(f"🏓 Pong! البينج الحالي للبوت: **{latency_ms}ms**")

bot.run("token")