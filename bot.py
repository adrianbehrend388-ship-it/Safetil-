import discord
from discord.ext import commands
import random
import json
import os

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix='!', intents=intents)

DATA_FILE = 'safetile_data.json'

def load_data():
    if not os.path.exists(DATA_FILE):
        return {}
    with open(DATA_FILE, 'r') as f:
        return json.load(f)

def save_data(data):
    with open(DATA_FILE, 'w') as f:
        json.dump(data, f)

def get_balance(user_id):
    data = load_data()
    return data.get(str(user_id), 1000)  # Start mit 1000 Chips

def update_balance(user_id, amount):
    data = load_data()
    data[str(user_id)] = get_balance(user_id) + amount
    save_data(data)

@bot.event
async def on_ready():
    print(f'{bot.user} ist online. Safetile läuft.')

@bot.command()
async def balance(ctx):
    bal = get_balance(ctx.author.id)
    await ctx.send(f'💰 {ctx.author.mention} Du hast **{bal} Chips**')

@bot.command()
async def coinflip(ctx, bet: int, choice: str):
    bal = get_balance(ctx.author.id)
    if bet > bal:
        await ctx.send('❌ Bro du bist broke.')
        return
    if choice.lower() not in ['kopf', 'zahl']:
        await ctx.send('❌ Wähl `kopf` oder `zahl`')
        return
    
    result = random.choice(['kopf', 'zahl'])
    if choice.lower() == result:
        update_balance(ctx.author.id, bet)
        await ctx.send(f'🎉 {result.upper()}! Du gewinnst **{bet} Chips**')
    else:
        update_balance(ctx.author.id, -bet)
        await ctx.send(f'💀 {result.upper()}! Du verlierst **{bet} Chips**')

@bot.command()
async def dice(ctx, bet: int, guess: int):
    bal = get_balance(ctx.author.id)
    if bet > bal:
        await ctx.send('❌ Nicht genug Chips.')
        return
    if guess < 1 or guess > 6:
        await ctx.send('❌ Zahl zwischen 1-6 akhi')
        return
    
    roll = random.randint(1, 6)
    if guess == roll:
        win = bet * 5
        update_balance(ctx.author.id, win)
        await ctx.send(f'🎲 {roll}! JACKPOT! **+{win} Chips**')
    else:
        update_balance(ctx.author.id, -bet)
        await ctx.send(f'🎲 {roll}! Falsch. **-{bet} Chips**')
