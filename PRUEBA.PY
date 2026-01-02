import discord
from discord.ext import commands
import random
import json
import os

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

DATA_FILE = "usuarios.json"

# Pistolas estilo vaqueros
PISTOLAS = {
    "revólver": {"precio": 0, "daño": (10, 20)},
    "colt": {"precio": 100, "daño": (20, 30)},
    "winchester": {"precio": 250, "daño": (30, 40)}
}

def cargar_datos():
    if not os.path.exists(DATA_FILE):
        return {}
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def guardar_datos(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)

def obtener_usuario(user_id):
    data = cargar_datos()
    if str(user_id) not in data:
        data[str(user_id)] = {
            "dinero": 50,
            "pistola": "revólver"
        }
        guardar_datos(data)
    return data

@bot.event
async def on_ready():
    print(f"🤠 Bot conectado como {bot.user}")

@bot.command()
async def perfil(ctx):
    data = obtener_usuario(ctx.author.id)
    user = data[str(ctx.author.id)]
    await ctx.send(
        f"🤠 **Perfil de {ctx.author.name}**\n"
        f"💰 Dinero: {user['dinero']}\n"
        f"🔫 Pistola: {user['pistola']}"
    )

@bot.command()
async def tienda(ctx):
    mensaje = "🛒 **Tienda de Pistolas Vaqueras**\n"
    for nombre, info in PISTOLAS.items():
        mensaje += f"🔫 **{nombre.capitalize()}** - 💰 {info['precio']}\n"
    await ctx.send(mensaje)

@bot.command()
async def comprar(ctx, pistola):
    pistola = pistola.lower()
    if pistola not in PISTOLAS:
        return await ctx.send("❌ Esa pistola no existe")

    data = obtener_usuario(ctx.author.id)
    user = data[str(ctx.author.id)]

    precio = PISTOLAS[pistola]["precio"]
    if user["dinero"] < precio:
        return await ctx.send("💸 No tienes suficiente dinero")

    user["dinero"] -= precio
    user["pistola"] = pistola
    guardar_datos(data)

    await ctx.send(f"✅ Compraste la pistola **{pistola}** 🔫")

@bot.command()
async def duelo(ctx, rival: discord.Member):
    if rival.bot:
        return await ctx.send("🤖 No puedes retar bots")

    data = obtener_usuario(ctx.author.id)
    obtener_usuario(rival.id)

    jugador1 = data[str(ctx.author.id)]
    jugador2 = data[str(rival.id)]

    daño1 = random.randint(*PISTOLAS[jugador1["pistola"]]["daño"])
    daño2 = random.randint(*PISTOLAS[jugador2["pistola"]]["daño"])

    mensaje = (
        f"🤠 **DUELO VAQUERO** 🤠\n\n"
        f"{ctx.author.name} dispara con **{jugador1['pistola']}** 🔫 ({daño1} daño)\n"
        f"{rival.name} dispara con **{jugador2['pistola']}** 🔫 ({daño2} daño)\n\n"
    )

    if daño1 > daño2:
        jugador1["dinero"] += 50
        mensaje += f"🏆 **Gana {ctx.author.name}** (+50💰)"
    elif daño2 > daño1:
        jugador2["dinero"] += 50
        mensaje += f"🏆 **Gana {rival.name}** (+50💰)"
    else:
        mensaje += "🤝 **Empate legendario**"

    guardar_datos(data)
    await ctx.send(mensaje)

# 👉 PON AQUÍ TU TOKEN
bot.run(os.getenv("TOKEN"))
