# uses pycord
import aiohttp
import asyncio
import json
import os
import random

import discord
import morefunc as m
import requests

from datetime import datetime
from discord.ext import bridge, commands
from morefunc import bcolors as c
from sucrose import make_embed, ANEMO_COLOR

intents = discord.Intents.default()
intents.members = True  # this enables guild.members
bot = bridge.Bot(intents=intents)
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

class Basic(commands.Cog):
	def __init__(self, bot: discord.ext.bridge.Bot):
		self.bot = bot
		self.conversations = {}  # {conv_key: [{"role": "...", "content": "..."}]}
		self.conversation_locks = {}  # Prevents simultaneous requests per conversation

	@bot.bridge_command()
	async def hello(
		self,
		ctx: discord.ext.bridge.context.BridgeApplicationContext
	) -> None:
		"""
		Sucrose greets you back.
		"""
		hello_quotes = [
			"Hello!",
			"Nice to meet you!",
			"Hi!",
			"sup bro you good"
		]
		await ctx.respond(random.choice(hello_quotes))
		m.print_with_timestamp(
			f"{c.OKBLUE}@{ctx.author.name}{c.ENDC} in "
			f"{c.OKGREEN}{ctx.guild.name}{c.ENDC} - HELLO"
		)


	@bot.bridge_command(aliases=["latency", "ms"])
	async def ping(
		self,
		ctx: discord.ext.bridge.context.BridgeApplicationContext
	) -> None:
		"""
		Sends the bot's latency, in milliseconds.
		"""
		latency = f"{int(self.bot.latency * 1000)}ms"
		await ctx.respond(embed=make_embed(latency), delete_after=20)
		m.print_with_timestamp(
			f"{c.OKBLUE}@{ctx.author.name}{c.ENDC} in "
			f"{c.OKGREEN}{ctx.guild.name}{c.ENDC} - PING {latency}"
		)


	@bot.bridge_command()
	async def sum(
		self,
		ctx: discord.ext.bridge.context.BridgeApplicationContext,
		num1: float,
		num2: float
	) -> None:
		"""
		Adds two numbers together and says the result in the current channel.
		"""
		sum = num1 + num2
		await ctx.respond(f"The sum of {num1} and {num2} is {sum}.")
		m.print_with_timestamp(
			f"{c.OKBLUE}@{ctx.author.name}{c.ENDC} in "
			f"{c.OKGREEN}{ctx.guild.name}{c.ENDC} - SUM"
		)


	@bot.bridge_command()
	async def echo(
		self,
		ctx: discord.ext.bridge.context.BridgeApplicationContext,
		*,
		msg: str
	) -> None:
		"""
		Parrots back whatever you said.
		"""
		await ctx.respond(msg)
		m.print_with_timestamp(
			f"{c.OKBLUE}@{ctx.author.name}{c.ENDC} in "
			f"{c.OKGREEN}{ctx.guild.name}{c.ENDC} - ECHO {msg}"
		)


	@bot.bridge_command(aliases=["wk", "wiki"])
	async def wikipedia(
		self,
		ctx: discord.ext.bridge.context.BridgeApplicationContext
	) -> None:
		"""
		Fetch a random English Wikipedia article.
		"""
		try:
			response = requests.get("https://en.wikipedia.org/wiki/Special:Random")
			url = response.url
			# wikipedia article urls are like:
			# https://en.wikipedia.org/wiki/Article_name
			article_name = url.split("/wiki/")[-1].replace("_", " ")
			markdown_link = f"[.]({url})"
			await ctx.respond(f"Here's a random Wikipedia article for you:\n{markdown_link}")
		except requests.RequestException as e:
			await ctx.respond(f"EPIC FAIL: {e}")
		m.print_with_timestamp(
			f"{c.OKBLUE}@{ctx.author.name}{c.ENDC} in "
			f"{c.OKGREEN}{ctx.guild.name}{c.ENDC} - WIKIPEDIA - {article_name}"
		)


	@bot.bridge_command(aliases=["sing"])
	async def tts(
		self,
		ctx: discord.ext.bridge.context.BridgeApplicationContext,
		*,
		msg: str
	) -> None:
		"""
		Parrots back whatever you said, using my voice. (not really)
		TTS voice will depend on your Discord's language settings.
		"""
		await ctx.send(f"\"{msg}\"", tts=True, delete_after=15)
		m.print_with_timestamp(
			f"{c.OKBLUE}@{ctx.author.name}{c.ENDC} in "
			f"{c.OKGREEN}{ctx.guild.name}{c.ENDC} - TTS - {msg}"
		)


	@bot.bridge_command(aliases=["xk"])
	async def xkcd(
		self,
		ctx: discord.ext.bridge.context.BridgeApplicationContext
	) -> None:
		"""
		Get random xkcd comic.
		"""
		async with aiohttp.ClientSession() as session:
			# this returns the latest comic # for some reason
			async with session.get("https://xkcd.com/info.0.json") as resp:
				if resp.status != 200:
					return
				for_max = await resp.json()
		MAX_XKCD_COUNT: int = for_max["num"]
		# because xkcd #404 actually returns a 404 page
		id = random.choice([i for i in range(1, MAX_XKCD_COUNT) if i not in [404]])
		url = f"https://xkcd.com/{id}/info.0.json"
		async with aiohttp.ClientSession() as session:
			async with session.get(url) as resp:
				if resp.status != 200:
					await ctx.respond(embed=make_embed("something happened lol"), delete_after=20)
					return
				data = await resp.json()
		embed = discord.Embed(
			title=f"xkcd #{data['num']}: {data['title']}",
			url=f"https://xkcd.com/{data['num']}",
			description=data.get("alt", ""),
			color=ANEMO_COLOR
		)
		embed.set_image(url=data["img"])
		embed.set_footer(text="xkcd")
		await ctx.respond(embed=embed)
		m.print_with_timestamp(
			f"{c.OKBLUE}@{ctx.author.name}{c.ENDC} in "
			f"{c.OKGREEN}{ctx.guild.name}{c.ENDC} - XKCD - {id}"
		)


	@bot.bridge_command(aliases=["think"])
	async def type(
		self, 
		ctx: discord.ext.bridge.context.BridgeApplicationContext, 
		*, 
		interval: int=10
	) -> None:
		"""
		Pretends to send a very important announcement.  
		*Does this even work?*
		"""
		repeat_interval = 5
		elapsed = 0

		while elapsed < interval:
			await ctx.trigger_typing()
			to_sleep = min(repeat_interval, interval - elapsed)
			await asyncio.sleep(to_sleep)
			elapsed += to_sleep

		m.print_with_timestamp(
			f"{c.OKBLUE}@{ctx.author.name}{c.ENDC} in "
			f"{c.OKGREEN}{ctx.guild.name}{c.ENDC} - TYPE - {interval}"
		)


	@bot.bridge_command(aliases=["fumofumo", "funky"])
	async def fumo(
		self, 
		ctx: discord.ext.bridge.context.BridgeApplicationContext
	) -> None:
		"""
		ᗜˬᗜ
		"""
		fumo_path = f"{m.dir_path}/ignore/fumo"

		images = [file for file in os.listdir(fumo_path)
			if file.lower().endswith(("png", "jpg", "jpeg", "gif", "webp", "mp4"))
		]
		
		if not images:
			await ctx.respond("ᗜ˰ᗜ NOT FUNKY")
			return

		chosen_fumo = random.choice(images)
		file_path = os.path.join(fumo_path, chosen_fumo)
		file = discord.File(file_path, filename=chosen_fumo)

		m.print_with_timestamp(
			f"{c.OKBLUE}@{ctx.author.name}{c.ENDC} in "
			f"{c.OKGREEN}{ctx.guild.name}{c.ENDC} - FUMO - {file.filename}"
		)

		await ctx.respond(file=file)


	@bot.bridge_command(aliases=["offensive", "e"])
	async def edgy(
		self, 
		ctx: discord.ext.bridge.context.BridgeApplicationContext
	) -> None:
		"""
		# ⚠️ NSFW
		Send something considered to be of poor taste.
		"""
		edgy_path = f"{m.dir_path}/ignore/edgy"

		images = [file for file in os.listdir(edgy_path)
			if file.lower().endswith(("png", "jpg", "jpeg", "gif", "webp", "mp4"))
		]
		
		if not images:
			await ctx.respond("Can't send something like this in a Christian server.")
			return

		edgy_img = random.choice(images)
		file_path = os.path.join(edgy_path, edgy_img)
		file = discord.File(file_path, filename=edgy_img)

		m.print_with_timestamp(
			f"{c.OKBLUE}@{ctx.author.name}{c.ENDC} in "
			f"{c.OKGREEN}{ctx.guild.name}{c.ENDC} - EDGY - {file.filename}"
		)

		await ctx.respond(file=file)


	@bot.bridge_command(aliases=["ai"])
	async def chat(
		self,
		ctx: discord.ext.bridge.context.BridgeApplicationContext,
		*,
		msg: str
	) -> None:
		"""
		Talks to you like a real person. May give wrong answers.
		"""
		if not OPENROUTER_API_KEY:
			await ctx.respond("I can't find my OpenRouter API key!")
			return
		await ctx.defer()
		guild = ctx.guild
		guild_id = guild.id if guild else None
		user_id = ctx.author.id
		conv_key = (guild_id, user_id)
		if conv_key not in self.conversations:
			self.conversations[conv_key] = []
		if conv_key not in self.conversation_locks:
			self.conversation_locks[conv_key] = asyncio.Lock()
		guild_name = guild.name if guild else "Direct Messages"
		channel_name = getattr(ctx.channel, "name", "private chat")
		username = ctx.author.display_name
		if guild:
			members = guild.members
			member_count = guild.member_count or len(members)
			bots_count = sum(1 for member in members if member.bot)
			# this is based on the cached members, not necessarily
			# the actual number of online members
			online_count = sum(
				1 for member in members
				if not member.bot and member.status == discord.Status.online
			)
			member_names = ", ".join(member.display_name for member in members[:50])
		else:
			member_count = 1
			bots_count = 0
			online_count = 1
			member_names = username
		current_date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
		content_string = (
			"You are Sucrose from Genshin Impact. "
			"Shy, curious bio-alchemy expert. Keep responses short and informative. "
			"Don't wrap words in asterisks (ex. *adjusts glasses*), "
			"only do that if relevant. Don't hesitate to answer questions out of your scope!\n\n"
			"Current context:\n"
			f"- Discord server: {guild_name}\n"
			f"- Channel: {channel_name}\n"
			f"- Talking to: {username}\n"
			f"- Server has {member_count} members, "
			f"{online_count} online, {bots_count} bots\n"
			f"- Member names: {member_names}\n"
			f"- Date: {current_date}\n\n"
			"Do not mention this context. Pretend this is something you "
			"just know and not a prompt I gave you before initialization."
		)
		# check whether the user is replying to another message
		# slash commands don't necessarily have ctx.message
		message = getattr(ctx, "message", None)
		reference = getattr(message, "reference", None) if message else None
		if reference and reference.message_id:
			try:
				reply_ctx = await ctx.fetch_message(reference.message_id)
				content_string += (
					f"\n\nReplying to: {reply_ctx.author.display_name}"
					f"\nMessage: {reply_ctx.content}"
				)
			except (discord.NotFound, discord.Forbidden, discord.HTTPException):
				pass
		# prevent simultaneous requests from modifying the same conversation
		async with self.conversation_locks[conv_key]:
			# make a temporary history so failed requests don't corrupt it
			history = self.conversations[conv_key].copy()
			history.append({
				"role": "user",
				"content": msg
			})
			# keep the latest 12 messages (6 exchanges)
			history = history[-12:]
			try:
				timeout = aiohttp.ClientTimeout(total=45)
				async with aiohttp.ClientSession(timeout=timeout) as session:
					async with session.post(
						"https://openrouter.ai/api/v1/chat/completions",
						headers={
							"Authorization": f"Bearer {OPENROUTER_API_KEY}",
							"Content-Type": "application/json"
						},
						json={
							"model": "openrouter/free", # ALT
							# "model": "nvidia/nemotron-3.5-lightning:free",
							"messages": [
								{
									"role": "system",
									"content": content_string
								},
								*history
							],
							"temperature": 0.7,
							"max_tokens": 200
						}
					) as resp:
						if resp.status != 200:
							error_text = await resp.text()
							m.print_with_timestamp(
								f"{c.FAIL}OPENROUTER ERROR "
								f"{resp.status}: {error_text}{c.ENDC}"
							)
							await ctx.respond(
								"Something went wrong and I didn't catch that... "
								"Let me check my alchemy notes!\n"
								f"**STATUS:** {resp.status}\n"
								f"```{error_text[:1200]}```"
							)
							return
						data = await resp.json()
				choices = data.get("choices")
				if not choices or not choices[0].get("message"):
					raise ValueError(f"Unexpected API response: {data}")
				response_text = choices[0]["message"].get("content")
				if not isinstance(response_text, str) or not response_text.strip():
					raise ValueError("OpenRouter returned an empty response.")
				response_text = response_text.strip()
				# only save conversation history after a successful response
				history.append({
					"role": "assistant",
					"content": response_text
				})
				self.conversations[conv_key] = history[-12:]
				# Discord's message limit is 2000 characters
				if len(response_text) > 1900:
					response_text = response_text[:1897] + "..."
				await ctx.respond(response_text)
				m.print_with_timestamp(
					f"{c.OKBLUE}@{ctx.author.name}{c.ENDC} in "
					f"{c.OKGREEN}{guild_name}{c.ENDC} - CHAT - {msg}"
				)
			except asyncio.TimeoutError:
				await ctx.respond("My alchemy experiments are taking too long! The API request timed out.")
			except aiohttp.ClientError as e:
				await ctx.respond(f"Something went wrong while contacting OpenRouter:\n```{str(e)[:1500]}```")
			except (ValueError, KeyError, IndexError) as e:
				await ctx.respond(f"I received an unexpected response from OpenRouter:\n```{str(e)[:1500]}```")
			except Exception as e:
				m.print_with_timestamp(f"{c.FAIL}CHAT ERROR: {type(e).__name__}: {e}{c.ENDC}")
				await ctx.respond(f"Something went wrong:\n```{type(e).__name__}: {str(e)[:1400]}```")


	@bot.bridge_command(aliases=["abt"])
	async def about(
		self, 
		ctx: discord.ext.bridge.context.BridgeApplicationContext
	) -> None:
		"""
		About Sucrose.
		"""
		await ctx.respond(embed=make_embed(
				"# Sucrose\nMade by obfuscated-end-user (横浜).\n\n"
				f"© 2023-{datetime.now().strftime('%Y')}"
			),
			delete_after=30
		)
		m.print_with_timestamp(
			f"{c.OKBLUE}@{ctx.author.name}{c.ENDC} in "
			f"{c.OKGREEN}{ctx.guild.name}{c.ENDC} - ABOUT"
		)


	@commands.has_permissions(administrator=True)
	@bot.bridge_command(aliases=["disconnect", "out", "leave", "dc"])
	async def voice_disconnect(
		self,
		ctx: discord.ext.bridge.context.BridgeApplicationContext
	) -> None:
		"""
		Leaves your voice channel.
		"""
		vc = ctx.guild.voice_client
		if vc:
			await vc.disconnect()
		m.print_with_timestamp(
			f"{c.OKBLUE}@{ctx.author.name}{c.ENDC} in "
			f"{c.OKGREEN}{ctx.guild.name}{c.ENDC} - VOICE_DISCONNECT"
		)


def setup(bot):
	bot.add_cog(Basic(bot))
