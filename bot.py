# =====================================================================
# MILITARY SERVER AUTO-BUILDER BOT (1-COMMAND ROLES & CHANNELS SETUP)
# Matches your exact Roblox Group roles + Dashed Rank Dividers!
# Commands: /build_military, /build_roles_only, /build_channels_only
# Requirements: discord.py, aiohttp | Env Var: BOT_TOKEN
# =====================================================================
import asyncio
import os
import time
import aiohttp
from aiohttp import web
import discord
from discord.ext import commands

TOKEN = os.getenv("BOT_TOKEN", "").strip().strip('"').strip("'")
START_TIME, BOT_STATUS = time.time(), "Starting..."

# Invisible dark-grey color for clean dashed divider roles
DIV_COL = 0x2B2D31

# Exact Role Blueprint (Top -> Bottom) matching your Roblox Group screenshots
# Format: (RoleName, HexColor, Hoist, TierTag, AdminPerm, ModPerm)
ROLE_BLUEPRINT = [
    # --- OWNERSHIP & DEVELOPMENT ---
    ("------------Ownership & Dev-----------", DIV_COL, False, "div", False, False),
    ("Founder", 0x9B59B6, True, "owner", True, True),
    ("Co-Founder", 0x2ECC71, True, "owner", True, True),
    ("[CDEV] Chief Developer", 0xE67E22, True, "dev", False, True),
    ("Developer", 0xF39C12, True, "dev", False, False),
    ("[DEV] Developer", 0xF39C12, False, "dev", False, False),
    ("Tester", 0xE91E63, True, "tester", False, False),

    # --- CONGRESS & GOVERNMENT ---
    ("------------Congress----------", DIV_COL, False, "div", False, False),
    ("[PI] President", 0xE74C3C, True, "congress", True, True),
    ("Secretary of Defence", 0xC0392B, True, "congress", False, True),
    ("Secretary of Army", 0x1F8B4C, True, "congress", False, True),
    ("Congress Member", 0xAD1457, True, "congress", False, False),

    # --- MILITARY COMMAND (HIGH COMMAND) ---
    ("------------Military Command-----------", DIV_COL, False, "div", False, False),
    ("[CODS] Chief Of Defense Staff", 0xF1C40F, True, "cmd", False, True),
    ("[VCOD] Vice Chief Of Defense Staff", 0xF1C40F, True, "cmd", False, True),
    ("[CGS] Chief of General Staff", 0xD4AC0D, True, "cmd", False, True),
    ("[DCGS] Deputy Chief of General Staff", 0xD4AC0D, True, "cmd", False, True),
    ("[ACGS] Assistant Chief of the General Staff", 0xB7950B, True, "cmd", False, True),
    ("[ASM] Army Sergeant Major", 0xB7950B, True, "cmd", False, True),
    ("[OF-9] General", 0xE67E22, True, "cmd", False, True),
    ("[OF-8] Lieutenant General", 0xE67E22, True, "cmd", False, True),
    ("[OF-7] Major General", 0xD35400, True, "cmd", False, True),
    ("[OF-6] Brigadier", 0xD35400, True, "cmd", False, True),

    # --- COMMISSIONED OFFICERS ---
    ("---------Commissioned Officers--------", DIV_COL, False, "div", False, False),
    ("[OF-5] Colonel", 0x3498DB, True, "officer", False, False),
    ("[OF-4] Lieutenant Colonel", 0x3498DB, True, "officer", False, False),
    ("[OF-3] Major", 0x2980B9, True, "officer", False, False),
    ("[OF-2] Captain", 0x2980B9, True, "officer", False, False),
    ("[OF-3] Lieutenant", 0x5DADE2, True, "officer", False, False),
    ("[OF-2] Second Lieutenant", 0x5DADE2, True, "officer", False, False),
    ("[OF-1] Officer Cadet", 0x85C1E9, True, "officer", False, False),

    # --- WARRANT & SENIOR NCOs ---
    ("-------Warrant & Senior NCOs-------", DIV_COL, False, "div", False, False),
    ("[OR-9B] Regimental Sergeant Major", 0x1ABC9C, True, "nco", False, False),
    ("[OR-9A] Warrant Officer Class 1", 0x1ABC9C, True, "nco", False, False),
    ("[OR-8] Warrant Officer Class 2", 0x16A085, True, "nco", False, False),
    ("[OR-8] Sergeant Major", 0x16A085, True, "nco", False, False),
    ("[OR-7] Colour Sergeant", 0x27AE60, True, "nco", False, False),
    ("[OR-6] Staff Sergeant", 0x27AE60, True, "nco", False, False),

    # --- ENLISTED RANKS ---
    ("------------Enlisted Ranks-----------", DIV_COL, False, "div", False, False),
    ("[OR-5] Sergeant", 0x52BE80, True, "enlisted", False, False),
    ("[OR-4] Corporal", 0x52BE80, False, "enlisted", False, False),
    ("[OR-3] Lance Corporal", 0x7DCEA0, False, "enlisted", False, False),
    ("[OR-2] Private", 0x7DCEA0, False, "enlisted", False, False),
    ("[OR-1] Recruit", 0xA9DFBF, False, "enlisted", False, False),

    # --- SPECIALIZED DIVISIONS ---
    ("-------------Divisions---------------", DIV_COL, False, "div", False, False),
    ("Special Forces", 0x2C3E50, False, "div_sf", False, False),
    ("Military Police", 0x992D22, False, "div_mp", False, False),
    ("Aviation Corps", 0x206694, False, "div_av", False, False),
    ("TRADOC Academy", 0x71368A, False, "div_tr", False, False),

    # --- COMMUNITY ---
    ("-------------Community---------------", DIV_COL, False, "div", False, False),
    ("Member", 0x95A5A6, False, "member", False, False),
    ("Verified", 0x99AAB5, False, "member", False, False),
]

# Category & Channel Blueprint: (CategoryName, AccessMode, [(ChannelName, "text"|"voice"), ...])
CHANNEL_BLUEPRINT = [
    ("📢 ━━ HEADQUARTERS & INFO ━━", "readonly", [
        ("📜・rules-and-handbook", "text"),
        ("📢・announcements", "text"),
        ("🎖️・chain-of-command", "text"),
        ("🚀・deployments-ssu", "text"),
        ("📋・tryouts-and-trainings", "text"),
        ("🔄・game-updates", "text"),
    ]),
    ("💬 ━━ PUBLIC & RECRUITMENT ━━", "public", [
        ("✅・verify", "text"),
        ("💬・public-chat", "text"),
        ("📸・media-and-clips", "text"),
        ("🤖・bot-commands", "text"),
        ("💡・suggestions", "text"),
        ("🎫・support-tickets", "text"),
    ]),
    ("🏛️ ━━ CONGRESS & GOVERNMENT ━━", "congress", [
        ("🏛️・congress-chambers", "text"),
        ("📜・bills-and-voting", "text"),
        ("🤝・foreign-diplomacy", "text"),
        ("🎙️ Congress Assembly", "voice"),
    ]),
    ("⭐ ━━ MILITARY COMMAND (HQ) ━━", "cmd", [
        ("⭐・high-command-chat", "text"),
        ("📊・promotions-and-audits", "text"),
        ("🚨・internal-affairs", "text"),
        ("🎙️ Command War Room", "voice"),
    ]),
    ("⚔️ ━━ COMMISSIONED OFFICERS ━━", "officer", [
        ("⚔️・officers-lounge", "text"),
        ("📝・event-planning", "text"),
        ("🎙️ Officer Briefing", "voice"),
    ]),
    ("🛡️ ━━ WARRANT & NCO QUARTERS ━━", "nco", [
        ("🛡️・nco-chat", "text"),
        ("🎓・bmt-training-logs", "text"),
        ("🎙️ NCO Radio", "voice"),
    ]),
    ("🪖 ━━ ENLISTED BARRACKS ━━", "enlisted", [
        ("🪖・enlisted-chat", "text"),
        ("📅・patrol-logs", "text"),
        ("🎙️ Patrol Comms 1", "voice"),
        ("🎙️ Patrol Comms 2", "voice"),
    ]),
    ("🦅 ━━ DIVISIONS & REGIMENTS ━━", "divisions", [
        ("🦅・special-forces", "text"),
        ("🚔・military-police", "text"),
        ("✈️・aviation-corps", "text"),
        ("📚・tradoc-academy", "text"),
        ("🎙️ Tactical Comms", "voice"),
    ]),
    ("🛠️ ━━ DEVELOPMENT LAB ━━", "dev", [
        ("💻・dev-chat", "text"),
        ("🧪・qa-testing", "text"),
        ("📜・server-logs", "text"),
    ]),
]


# =====================================================================
# 1. 24/7 RENDER KEEP-ALIVE WEB SERVER
# =====================================================================
async def run_web():
    app = web.Application()
    fn = lambda r: web.Response(text=f"Military Auto-Builder Bot | Up:{int((time.time()-START_TIME)//60)}m | {BOT_STATUS}")
    app.router.add_get("/", fn)
    app.router.add_get("/health", fn)
    runner = web.AppRunner(app)
    await runner.setup()
    await web.TCPSite(runner, "0.0.0.0", int(os.environ.get("PORT", 10000))).start()


async def self_ping():
    await asyncio.sleep(25)
    url = os.environ.get("RENDER_EXTERNAL_URL") or f"http://127.0.0.1:{os.environ.get('PORT', 10000)}/"
    async with aiohttp.ClientSession() as s:
        while True:
            try:
                async with s.get(url, timeout=10):
                    pass
            except Exception:
                pass
            await asyncio.sleep(240)


# =====================================================================
# 2. CORE ROLE & CHANNEL BUILDER ENGINE
# =====================================================================
async def create_military_roles(guild: discord.Guild) -> tuple[dict[str, list[discord.Role]], int]:
    """Creates all roles + dashed dividers in exact Top-to-Bottom order without duplicates."""
    existing = {r.name: r for r in guild.roles}
    tier_map: dict[str, list[discord.Role]] = {}
    created = 0

    # Creating from top to bottom pushes earlier roles upward in Discord's default stack
    for name, hex_col, hoist, tier, is_adm, is_mod in ROLE_BLUEPRINT:
        role = existing.get(name)
        if not role:
            perms = discord.Permissions.none()
            if is_adm:
                perms = discord.Permissions(administrator=True)
            elif is_mod:
                perms = discord.Permissions(
                    manage_messages=True,
                    kick_members=True,
                    moderate_members=True,
                    manage_nicknames=True,
                    mute_members=True,
                    move_members=True,
                )
            try:
                role = await guild.create_role(
                    name=name,
                    color=discord.Color(hex_col),
                    hoist=hoist,
                    mentionable=(tier != "div"),
                    permissions=perms,
                    reason="Military Auto-Builder Setup",
                )
                created += 1
                await asyncio.sleep(0.35)
            except Exception as e:
                print(f"Role error ({name}): {e}")
                continue
        tier_map.setdefault(tier, []).append(role)

    # Best-effort exact hierarchy ordering directly underneath the Bot's highest role
    try:
        top_pos = max(1, guild.me.top_role.position - 1)
        ordered = [r for name, *_ in ROLE_BLUEPRINT for r in guild.roles if r.name == name]
        positions = {}
        cur = top_pos
        for r in ordered:
            if cur >= 1 and r.position < guild.me.top_role.position:
                positions[r] = cur
                cur -= 1
        if positions:
            await guild.edit_role_positions(positions=positions)
    except Exception:
        pass

    return tier_map, created


def build_overwrites(guild: discord.Guild, mode: str, tiers: dict[str, list[discord.Role]]) -> dict:
    """Computes clean Discord permission overwrites for each military category."""
    def roles_for(*keys: str) -> list[discord.Role]:
        out = []
        for k in keys:
            out.extend(tiers.get(k, []))
        return out

    ow = {
        guild.me: discord.PermissionOverwrite(view_channel=True, send_messages=True, manage_channels=True, connect=True),
    }
    allow_rw = discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True, connect=True, speak=True)

    if mode == "public":
        ow[guild.default_role] = discord.PermissionOverwrite(view_channel=True, send_messages=True, read_message_history=True)
        return ow

    if mode == "readonly":
        ow[guild.default_role] = discord.PermissionOverwrite(view_channel=True, send_messages=False, read_message_history=True)
        for r in roles_for("owner", "congress", "cmd"):
            ow[r] = allow_rw
        return ow

    # All other categories are private by default
    ow[guild.default_role] = discord.PermissionOverwrite(view_channel=False, connect=False)
    access_map = {
        "congress": ("owner", "congress"),
        "cmd": ("owner", "congress", "cmd"),
        "officer": ("owner", "congress", "cmd", "officer"),
        "nco": ("owner", "congress", "cmd", "officer", "nco"),
        "enlisted": ("owner", "congress", "cmd", "officer", "nco", "enlisted"),
        "divisions": ("owner", "congress", "cmd", "div_sf", "div_mp", "div_av", "div_tr"),
        "dev": ("owner", "dev", "tester"),
    }
    for r in roles_for(*access_map.get(mode, ("owner",))):
        ow[r] = allow_rw
    return ow


async def create_military_channels(guild: discord.Guild, tiers: dict[str, list[discord.Role]]) -> tuple[int, discord.TextChannel | None]:
    """Creates all Military categories, text channels & voice channels with proper locks."""
    existing_cats = {c.name: c for c in guild.categories}
    created_cnt = 0
    coc_channel = None

    for cat_name, mode, ch_list in CHANNEL_BLUEPRINT:
        ow = build_overwrites(guild, mode, tiers)
        cat = existing_cats.get(cat_name)
        if not cat:
            try:
                cat = await guild.create_category(name=cat_name, overwrites=ow, reason="Military Auto-Builder")
                created_cnt += 1
                await asyncio.sleep(0.35)
            except Exception as e:
                print(f"Category error ({cat_name}): {e}")
                continue

        existing_names = {ch.name for ch in cat.channels}
        for ch_name, ch_type in ch_list:
            if ch_name in existing_names:
                continue
            try:
                if ch_type == "voice":
                    await guild.create_voice_channel(name=ch_name, category=cat, overwrites=ow)
                else:
                    new_ch = await guild.create_text_channel(name=ch_name, category=cat, overwrites=ow)
                    if "chain-of-command" in ch_name:
                        coc_channel = new_ch
                created_cnt += 1
                await asyncio.sleep(0.35)
            except Exception as e:
                print(f"Channel error ({ch_name}): {e}")

    return created_cnt, coc_channel


# =====================================================================
# 3. BOT CLIENT & SLASH COMMANDS
# =====================================================================
class MilitaryBuilderBot(commands.Bot):
    def __init__(self):
        intents = discord.Intents.default()
        super().__init__(command_prefix="!", intents=intents, help_command=None)
        self._synced = False

    async def setup_hook(self):
        if not self._synced:
            try:
                await self.tree.sync()
                self._synced = True
            except Exception as e:
                print(f"Sync notice: {e}")

    async def on_ready(self):
        global BOT_STATUS
        BOT_STATUS = f"ONLINE as {self.user}"
        print(f"✅ Military Auto-Builder Bot ONLINE as {self.user}")
        try:
            await self.change_presence(activity=discord.Activity(type=discord.ActivityType.watching, name="/build_military 🪖"))
        except Exception:
            pass


def reg_cmds(bot: MilitaryBuilderBot):
    @bot.tree.command(name="build_military", description="Auto-create ALL Military roles (with dashed dividers) + locked categories & channels!")
    async def s_build(i: discord.Interaction, wipe_existing_channels: bool = False):
        if not i.user.guild_permissions.administrator:
            return await i.response.send_message("❌ Administrators only.", ephemeral=True)
        await i.response.send_message(
            "🪖 **Building your Military Discord Server now...**\n"
            "⏳ Creating all **50+ roles & dashed dividers** (`Congress`, `Military Command`, `Commissioned Officers`, `NCOs`, `Enlisted`) + **9 locked categories**.\n"
            "*Please wait ~40 seconds while Discord finishes creating everything smoothly!*"
        )
        g = i.guild

        if wipe_existing_channels:
            for ch in list(g.channels):
                if ch.id != i.channel.id:
                    try:
                        await ch.delete(reason="Military Auto-Builder Fresh Wipe")
                        await asyncio.sleep(0.3)
                    except Exception:
                        pass

        tiers, r_cnt = await create_military_roles(g)
        c_cnt, coc_ch = await create_military_channels(g, tiers)

        # Auto-post a clean Chain of Command board inside #🎖️・chain-of-command
        if coc_ch:
            coc_emb = discord.Embed(
                title=f"🎖️ {g.name.upper()} — OFFICIAL CHAIN OF COMMAND",
                description=(
                    "**🏛️ CONGRESS & GOVERNMENT**\n"
                    "`[PI] President` ➔ `Secretary of Defence` ➔ `Secretary of Army`\n\n"
                    "**⭐ MILITARY COMMAND (HIGH COMMAND)**\n"
                    "`[CODS]` ➔ `[VCOD]` ➔ `[CGS]` ➔ `[DCGS]` ➔ `[ACGS]` ➔ `[ASM]`\n"
                    "`[OF-9] General` ➔ `[OF-8] Lt. General` ➔ `[OF-7] Maj. General` ➔ `[OF-6] Brigadier`\n\n"
                    "**⚔️ COMMISSIONED OFFICERS**\n"
                    "`[OF-5] Colonel` ➔ `[OF-4] Lt. Colonel` ➔ `[OF-3] Major` ➔ `[OF-2] Captain` ➔ `[OF-3] Lieutenant` ➔ `[OF-2] 2nd Lieutenant` ➔ `[OF-1] Officer Cadet`\n\n"
                    "**🛡️ WARRANT & SENIOR NCOs**\n"
                    "`[OR-9B] RSM` ➔ `[OR-9A] WO1` ➔ `[OR-8] WO2` ➔ `[OR-8] Sgt. Major` ➔ `[OR-7] Colour Sgt.` ➔ `[OR-6] Staff Sgt.`\n\n"
                    "**🪖 ENLISTED RANKS**\n"
                    "`[OR-5] Sergeant` ➔ `[OR-4] Corporal` ➔ `[OR-3] Lance Corporal` ➔ `[OR-2] Private` ➔ `[OR-1] Recruit`"
                ),
                color=discord.Color.gold(),
            )
            try:
                await coc_ch.send(embed=coc_emb)
            except Exception:
                pass

        await i.channel.send(
            f"✅ **MILITARY SERVER BUILD COMPLETE!**\n"
            f"🎭 **Roles & Dashed Dividers Created:** `{r_cnt}`\n"
            f"📁 **Categories & Channels Created:** `{c_cnt}`\n"
            f"🔗 **Bloxlink Ready:** Every rank matches your Roblox Group spelling character-for-character—run Bloxlink `/bind` and it will link right into these exact roles!\n"
            f"*(Tip: Make sure my Bot Role was at the very top so every role stacked cleanly!)*"
        )

    @bot.tree.command(name="build_roles_only", description="Create ONLY the Military roles & dashed dividers (no channels)")
    async def s_roles(i: discord.Interaction):
        if not i.user.guild_permissions.administrator:
            return await i.response.send_message("❌ Administrators only.", ephemeral=True)
        await i.response.send_message("🎭 Creating all Military roles & dashed dividers... (~25s)")
        _, r_cnt = await create_military_roles(i.guild)
        await i.channel.send(f"✅ Created **`{r_cnt}`** Military roles & dashed dividers!")

    @bot.tree.command(name="build_channels_only", description="Create ONLY the Military categories & locked channels (uses existing roles)")
    async def s_chans(i: discord.Interaction):
        if not i.user.guild_permissions.administrator:
            return await i.response.send_message("❌ Administrators only.", ephemeral=True)
        await i.response.send_message("📁 Creating all Military categories, channels & voice rooms... (~20s)")
        by_name = {r.name: r for r in i.guild.roles}
        tiers: dict[str, list[discord.Role]] = {}
        for name, _, _, tier, *_ in ROLE_BLUEPRINT:
            if name in by_name:
                tiers.setdefault(tier, []).append(by_name[name])
        c_cnt, _ = await create_military_channels(i.guild, tiers)
        await i.channel.send(f"✅ Created **`{c_cnt}`** Military categories & channels!")


# =====================================================================
# 4. MAIN ENTRYPOINT (24/7 + 429 AUTO-RETRY)
# =====================================================================
async def main():
    global BOT_STATUS
    await run_web()
    asyncio.create_task(self_ping())
    if not TOKEN:
        BOT_STATUS = "MISSING BOT_TOKEN"
        print("❌ ERROR: Add BOT_TOKEN in Environment Variables!")
        while True:
            await asyncio.sleep(3600)
    w = 90
    while True:
        bot = MilitaryBuilderBot()
        reg_cmds(bot)
        try:
            await bot.start(TOKEN)
            break
        except discord.HTTPException as e:
            await bot.close()
            if e.status == 429:
                BOT_STATUS = f"429 wait {w}s"
                await asyncio.sleep(w)
                w = min(w + 60, 300)
            else:
                await asyncio.sleep(60)
        except Exception as e:
            await bot.close()
            BOT_STATUS = f"Retry ({type(e).__name__})"
            await asyncio.sleep(60)


if __name__ == "__main__":
    asyncio.run(main())
    
