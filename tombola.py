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

def split_arg_into_num_list(target):
    numbers_out = []
    valids_out = []
    target = target.strip()
    for elem in target.split():
        text = elem.strip()
        if text == "":
            continue
        number, valid = intTryParse(text)
        numbers_out += [number]
        valids_out += [valid]
        if not valid:
            break

    is_valid = False
    if len(valids_out) > 0:
        is_valid = True
    for i in range(len(valids_out)):
        if not valids_out[i]:
            is_valid = False
            break

    return numbers_out, valids_out, is_valid

def create_string_all_tombola_num():
    global tombola_loaded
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
    return string_to_send

def create_string_all_tombola_long():
    global tombola_loaded
    string_to_send = "```\nNumeri estratti:\n"
    tombola_list = sorted(list(tombola_loaded))
    for i in range(len(tombola_list)):
        string_to_send += str(tombola_list[i]) + " "

    string_to_send = string_to_send[:-1]
    string_to_send += "\n```"
    return string_to_send

def create_string_specific_tombola_num(numbers, valids):
    global tombola_loaded
    string_to_send = "```\n"
    for i in range(len(numbers)):
        number = numbers[i]
        is_valid = valids[i]
        if is_valid and ((number < tombola_min) or (number > tombola_max)):
            string_to_send += "Numero non valido! " + str(number)
            is_valid = False
        if is_valid:
            if number in tombola_loaded:
                string_to_send += "V - Il numero " + str(number) + " è già stato estratto!"
            else:
                string_to_send += "X - Il numero " + str(number) + " non è ancora stato estratto!"
        string_to_send += "\n"
    string_to_send += "```"
    return string_to_send

def setBotData(bot):

    @bot.command(name='tombola')
    async def tombola_func(context, *, target = ""):
        global tombola_loaded
        tombola_list = sorted(list(tombola_loaded))
        if len(tombola_list) < 1:
            await context.send("Nessun numero ancora estratto!")
        else:

            numbers, valids, fully_valid = split_arg_into_num_list(target)

            if not fully_valid:
                string_to_send = create_string_all_tombola_num()
            else:
                string_to_send = create_string_specific_tombola_num(numbers, valids)
            await context.send("<@" + str(context.author.id) + ">" + "\n" + string_to_send)

    @bot.command(name='tombola_long')
    async def tombola_func(context, *, target = ""):
        global tombola_loaded
        tombola_list = sorted(list(tombola_loaded))
        if len(tombola_list) < 1:
            await context.send("Nessun numero ancora estratto!")
        else:
            string_to_send = create_string_all_tombola_long()
            await context.send("<@" + str(context.author.id) + ">" + "\n" + string_to_send)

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
    async def tombola_add_func(context, *, target = ""):
        if target == "":
            return
        if context.author.guild_permissions.manage_messages:
            global tombola_loaded

            numbers, valids, fully_valid = split_arg_into_num_list(target)
            string_to_send = "Errore nel testo inserito (non un numero)! " + target

            if fully_valid:
                string_to_send = ""
                for i in range(len(numbers)):
                    number = numbers[i]
                    is_valid = valids[i]
                    if is_valid and ((number < tombola_min) or (number > tombola_max)):
                        string_to_send += "Numero non valido! " + str(number)
                        is_valid = False
                    if is_valid and (number in tombola_loaded):
                        string_to_send += "Numero già estratto! " + str(number)
                        is_valid = False
                    if is_valid:
                        string_to_send += "Numero inserito: " + str(number)
                        tombola_loaded.add(number)
                    string_to_send += "\n"
                string_to_send = string_to_send[:-1]

            await context.send(string_to_send)

    @bot.command(name='tombola_rm')
    async def tombola_rm_func(context, *, target = ""):
        if target == "":
            return
        if context.author.guild_permissions.manage_messages:
            global tombola_loaded

            numbers, valids, fully_valid = split_arg_into_num_list(target)
            string_to_send = "Errore nel testo inserito (non un numero)! " + target

            if fully_valid:
                string_to_send = ""
                for i in range(len(numbers)):
                    number = numbers[i]
                    is_valid = valids[i]
                    if is_valid and ((number < tombola_min) or (number > tombola_max)):
                        string_to_send += "Numero non valido! " + str(number)
                        is_valid = False
                    if is_valid and (number not in tombola_loaded):
                        string_to_send += "Numero non estratto! " + str(number)
                        is_valid = False
                    if is_valid:
                        string_to_send += "Numero rimosso: " + str(number)
                        tombola_loaded.remove(number)
                    string_to_send += "\n"
                string_to_send = string_to_send[:-1]

            await context.send(string_to_send)

