import os
import discord
from dotenv import load_dotenv
from discord.ext import commands
from discord.ext.commands import has_permissions, CheckFailure
from timedCollection import *
from aiohttp import ClientOSError

tombola_loaded = set()
tombola_min = 1
tombola_max = 90

def setBotData(bot):

    @bot.command(name='tombola')
    async def tombola_func(context):
        global tombola_loaded
        tombola_list = sorted(list(tombola_loaded))
        if len(tombola_list) < 1:
            await context.send("Nessun numero ancora estratto!")
        else:
            string_to_send = "```\nNumeri estratti:\n"
            max_iter = (tombola_max - tombola_min + 1 + 9) // 10
            for i in range(max_iter):
                present = False
                for j in range(10):
                    number = tombola_min + (i * 10) + j
                    if number in tombola_loaded:
                        if present:
                            string_to_send += " - "
                        present = True
                        string_to_send += str(number)
                if not present:
                    string_to_send += "_"
                string_to_send += "\n"
            string_to_send += "```"
            await context.send(string_to_send)

    @bot.command(name='tombola_clear')
    async def tombola_clear_func(context):
        if context.author.guild_permissions.manage_messages:
            global tombola_loaded
            tombola_list = sorted(list(tombola_loaded))
            if len(tombola_list) < 1:
                await context.send("Nessun numero ancora estratto! Lista pulita!")
            else:
                tombola_loaded = set()
                await context.send("Pulita la lista!")

    @bot.command(name='tombola_add')
    async def tombola_add_func(context, target = ""):
        if target == "":
            return
        if context.author.guild_permissions.manage_messages:
            global tombola_loaded

            number, valid = intTryParse(target)
            string_to_send = "Errore nel testo inserito (non un numero)! " + target

            if valid:
                if (number < tombola_min) or (number > tombola_max):
                    string_to_send = "Numero non valido! " + target
                    valid = False
                if number in tombola_loaded:
                    string_to_send = "Numero già estratto! " + target
                    valid = False
            if valid:
                string_to_send = "Numero inserito: " + target
                tombola_loaded.add(number)

            await context.send(string_to_send)

    @bot.command(name='tombola_rm')
    async def tombola_rm_func(context, target = ""):
        if target == "":
            return
        if context.author.guild_permissions.manage_messages:
            global tombola_loaded

            number, valid = intTryParse(target)
            string_to_send = "Errore nel testo inserito (non un numero)! " + target

            if valid:
                if (number < tombola_min) or (number > tombola_max):
                    string_to_send = "Numero non valido! " + target
                    valid = False
                if number not in tombola_loaded:
                    string_to_send = "Numero non estratto! " + target
                    valid = False
            if valid:
                string_to_send = "Numero rimosso: " + target
                tombola_loaded.remove(number)

            await context.send(string_to_send)

