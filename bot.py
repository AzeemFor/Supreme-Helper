import discord
from discord.ext import commands
import asyncio
import json
import os

# ----- Prefix Handling -----
try:
    with open("prefixes.json", "r") as f:
        prefixes = json.load(f)
except FileNotFoundError:
    prefixes = {}

def get_prefix(bot, message):
    guild_id = str(message.guild.id)
    return prefixes.get(guild_id, "!")  # default prefix

intents = discord.Intents.all()
bot = commands.Bot(command_prefix=get_prefix, intents=intents, help_command=None)

# ----- Check for Administrator -----
def is_admin():
    async def predicate(ctx):
        return ctx.author.guild_permissions.administrator
    return commands.check(predicate)

# ----- Prefix Command -----
@bot.command()
@is_admin()
async def prefix(ctx, new_prefix):
    prefixes[str(ctx.guild.id)] = new_prefix
    with open("prefixes.json", "w") as f:
        json.dump(prefixes, f)
    embed = discord.Embed(
        title="Prefix Changed",
        description=f"The prefix has been changed to `{new_prefix}`",
        color=discord.Color.green()
    )
    await ctx.send(embed=embed)

# ----- Ban Command -----
@bot.command()
@is_admin()
async def ban(ctx, member: discord.Member, *, reason=None):
    await member.ban(reason=reason)
    embed = discord.Embed(
        title="Member Banned",
        description=f"{member.mention} has been banned.",
        color=discord.Color.red()
    )
    if reason:
        embed.add_field(name="Reason", value=reason, inline=False)
    await ctx.send(embed=embed)

# ----- Kick Command -----
@bot.command()
@is_admin()
async def kick(ctx, member: discord.Member):
    await member.kick()
    embed = discord.Embed(
        title="Member Kicked",
        description=f"{member.mention} has been kicked.",
        color=discord.Color.orange()
    )
    await ctx.send(embed=embed)

# ----- Mute Functions -----
async def mute_member(member, duration=None):
    mute_role = discord.utils.get(member.guild.roles, name="Muted")
    if not mute_role:
        mute_role = await member.guild.create_role(name="Muted")
        for channel in member.guild.channels:
            await channel.set_permissions(mute_role, send_messages=False, speak=False)
    await member.add_roles(mute_role)
    if duration:
        await asyncio.sleep(duration)
        await member.remove_roles(mute_role)

# ----- Mute Command -----
@bot.command()
@is_admin()
async def mute(ctx, member: discord.Member, duration: int = None):
    await mute_member(member, duration)
    embed = discord.Embed(
        title="Member Muted",
        description=f"{member.mention} has been muted.",
        color=discord.Color.dark_gold()
    )
    embed.add_field(name="Duration", value=f"{duration} seconds" if duration else "Until unmuted", inline=False)
    await ctx.send(embed=embed)

# ----- MuteForever Command -----
@bot.command()
@is_admin()
async def muteforever(ctx, member: discord.Member):
    await mute_member(member)
    embed = discord.Embed(
        title="Member Muted Forever",
        description=f"{member.mention} has been muted in all channels until unmuted.",
        color=discord.Color.dark_gold()
    )
    await ctx.send(embed=embed)

# ----- Unmute Command -----
@bot.command()
@is_admin()
async def unmute(ctx, member: discord.Member):
    mute_role = discord.utils.get(ctx.guild.roles, name="Muted")
    if mute_role in member.roles:
        await member.remove_roles(mute_role)
        embed = discord.Embed(
            title="Member Unmuted",
            description=f"{member.mention} has been unmuted.",
            color=discord.Color.green()
        )
    else:
        embed = discord.Embed(
            title="Unmute Failed",
            description=f"{member.mention} is not muted.",
            color=discord.Color.red()
        )
    await ctx.send(embed=embed)

# ----- Role Management -----
@bot.command()
@is_admin()
async def addrole(ctx, member: discord.Member, *, role: discord.Role):
    await member.add_roles(role)
    embed = discord.Embed(
        title="Role Added",
        description=f"{member.mention} has been given the role `{role.name}`",
        color=discord.Color.green()
    )
    await ctx.send(embed=embed)

@bot.command()
@is_admin()
async def removerole(ctx, member: discord.Member, *, role: discord.Role):
    await member.remove_roles(role)
    embed = discord.Embed(
        title="Role Removed",
        description=f"{role.name} has been removed from {member.mention}",
        color=discord.Color.orange()
    )
    await ctx.send(embed=embed)

# ----- Announce Command -----
@bot.command()
@is_admin()
async def announce(ctx, channel: discord.TextChannel, *, message):
    await channel.send(message)
    embed = discord.Embed(
        title="Announcement Sent",
        description=f"Message sent to {channel.mention}",
        color=discord.Color.blue()
    )
    await ctx.send(embed=embed)

# ----- Help Command -----
@bot.command()
async def help(ctx):
    prefix = get_prefix(bot, ctx.message)
    embed = discord.Embed(
        title="Bot Commands",
        description=f"Use `{prefix}command` to run a command.\n*Commands marked with 🔒 require ADMINISTRATOR*",
        color=discord.Color.blue()
    )
    
    embed.add_field(name=f"{prefix}prefix [new symbol] 🔒", value="Change the server prefix", inline=False)
    embed.add_field(name=f"{prefix}ban [user] [reason] 🔒", value="Ban a member", inline=False)
    embed.add_field(name=f"{prefix}kick [user] 🔒", value="Kick a member", inline=False)
    embed.add_field(name=f"{prefix}mute [user] [duration] 🔒", value="Mute a member temporarily", inline=False)
    embed.add_field(name=f"{prefix}muteforever [user] 🔒", value="Mute a member forever", inline=False)
    embed.add_field(name=f"{prefix}unmute [user] 🔒", value="Unmute a member", inline=False)
    embed.add_field(name=f"{prefix}addrole [user] [role] 🔒", value="Give a role to a member", inline=False)
    embed.add_field(name=f"{prefix}removerole [user] [role] 🔒", value="Remove a role from a member", inline=False)
    embed.add_field(name=f"{prefix}announce [channel] [message] 🔒", value="Send an announcement to a channel", inline=False)

    await ctx.send(embed=embed)

# ----- Run the Bot -----
bot.run(os.environ['DISCORD_TOKEN'])