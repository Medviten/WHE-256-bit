# Worgoblin High Elf (256-bit racemasks)

(This is the 256-bit racemask version. Use the [original](https://github.com/Medviten/WHE-32-bit) if you need the default 32-bit racemasks.)

> [!WARNING]
>
> ## Work in Progress
>
> This module is **not finished yet** and is still in active development.
>
> It is currently intended for testing, development and experienced AzerothCore users. Features, DBC files, SQL structure and compatibility may still change between versions.
>
> Bugs are expected, especially with unusual race/class combinations, ARAC and PlayerBots integration.
>
> **Please make backups before installing or updating the module.**

The script is designed to *replace* your DBCs and world DB! **Back them up!**

A highly modular approach to DBC-heavy mods, relying on [DBCTool](https://github.com/Medviten/DBCTool-256-bit) to bulk edit DBCs in MySQL before exporting them. First and foremost a custom playable race module for **AzerothCore 3.3.5a**. Using a pseudo-256-bit approach to racemasks: four 64-bit columns. This requires both [core](https://github.com/Medviten/azerothcore-wotlk-256-bit) and [client](https://github.com/Medviten/wowdecomp-256-bit) edits to work, and separate [DBCTool](https://github.com/Medviten/DBCTool-256-bit) meta files for the DBC work.

This project started as a merger of Worgoblin and AzerothCore High Elf (which are mutually exclusive out of the box), as well as ARAC, and has since been expanded with additional playable races and mods like Faction Free.

Early on, my focus was primarily on merging the DBCs into one functioning package, but inspired by Justurn's Zeppelin-Craft project, it has increasingly shifted towards modularity and developer flexibility.

My SQL files make heavy use of variables for readability and editability. You're welcome. ;)

> If you don't want to modify anything and just want to add more races, it can seem daunting to have them all separated into SQL modpaks like this, but the provided example DBC files should be usable. They were baked with the original mods in mind (before modularity was introduced).

---

# Purpose

Using several independent follow-up patches increases the possibility of mismatched files or installation-order problems because only the last of each DBC counts at runtime, with no automatic combination being possible.

To solve that, this repository lets you prepare the DBCs in MySQL before exporting them with [DBCTool](https://github.com/Medviten/DBCTool-256-bit). Comment out the modpaks you don't need, point build-dbc.sh to a disposable MySQL database, and watch it merge the DBCs for you.

If you want to change something, simply add or edit an SQL file and have it apply after the file it overrides.

---

# Features

## Playable Races
The pipeline can add up to 255 playable races.

Details are found in each modpak's own readme file.

---

## ARAC – All Races All Classes

In addition to opening up all classes for stock races, this project also opens them up for custom ones.

Some unusual race/class combinations may still have missing abilities, incorrect proficiencies or other issues. Testing and detailed bug reports are very welcome.

---

# Client Patch

The project uses **`patch-A.MPQ`** as its primary client patch, but you can of course rename it to something else.

It contains the client-side files required by the custom races, including modified DBC files and other race-related client data. It also modifies the interface files to accept spaces in names (though you need the [mod-two-names] module to make use of it, along with F-088_mod-two-names) and to accept more than 10 characters per realm (set `CharactersPerRealm` and `CharactersPerAccount` in worldserver.conf; the 256-bit core and client both allow it). To accommodate the latter, a scroll bar is added to the character selection frame (and the create new character button is moved outside of the frame so it's always visible).

On the other hand, `patch-Y2010.MPQ` is entirely optional. It reverses as many of my changes as possible, client-side only, for purist users who still want to play on their friends' modified servers: only the ten stock races can be created, and custom-race models, helmets, sounds and icons go back to their stock look. Build it with `tools/models/y2010_build.py <client Data folder> <out>/patch-Y2010.MPQ` (its own files are in WHE-common's `Optional/patch-Y2010.MPQ`). It leaves terrain, DBCs and server features alone, and the optional patches (MoP, Exile's Reach, Open Azeroth seas and music) too: leave those off instead. The launcher lists it on its Patches page with a switch on Home, since it is not meant to stay on all the time.

---

## PlayerBots

PlayerBots support is provided through `patches/playerbots/` in F-026_custom-race-support. Bots work with any race without further changes: a race's row in `player_race_template` sets the mounts and names they use, and `playerbots_race_template` can override those (see F-091_race-setup).

---

## Interface Files
The current plan is to support any and all freely available custom races, so if someone donates the assets, I'll add the race. The character creation menu in the interface files reflects this: it's full of holes where planned races will go. You can move portraits around by editing the button list in CharacterCreate.lua (the simple one, not the complicated one). Horde begins where the orc is, so be careful with that one, but the rest should be flexible.

---

# Installation

## 1. Install the module

Copy the module into your AzerothCore modules directory:

```text
AzerothCore/
└── modules/
    └── WHE-256-bit/
```

The folder name matters: AzerothCore calls the module's script loader by it. Use `WHE-256-bit` (the repository's
name, the default when cloning) or `mod-worgoblin-high-elf` (the module's former name); any other name fails to link.

---

## 2. Apply the core patch (and optionally the playerbots patch)

The default branches of [azerothcore-wotlk-256-bit](https://github.com/Medviten/azerothcore-wotlk-256-bit) (`Playerbot`) and [mod-playerbots-256-bit](https://github.com/Medviten/mod-playerbots-256-bit) (`master`) already include the patches for custom races. **If you use them, skip step 2.** The forks also include Faction Free (F-003), off by default: turn it on with the `AllowTwoSide.*` settings in worldserver.conf. The core fork also includes the hooks for mod-two-names (F-088), F-089's and F-090's changes, and F-135's larger quest log (`Quests.LogSize`, 25 by default), and the client fork already allows spaces in names and shows up to 255 quests. `combined-core.patch` and `combined-playerbots.patch` will not apply to these branches.

The forks don't include [mod-individual-progression](https://github.com/ZhengPeiRu21/mod-individual-progression). If you want it, install it separately, turn on F-075_mod-individual-progression in the manifest, and apply `combined-individual-progression.patch` to it.

To apply the patches yourself instead, start from the `whe-patch-base` tag in both repositories, which has the 256-bit race masks but not the WHE changes:

```text
git switch -c whe-patched whe-patch-base
```

Run `tools/scripts/build-patch.sh`. It needs no database and no build-dbc.conf: it combines the patches of the modpaks in your manifest (see [Modpak patches](#modpak-patches)), in manifest order, into one file per repo in tools/scripts/:

| File | Contains | Apply from |
| --- | --- | --- |
| `combined-core.patch` | modpak `patches/core/` | AzerothCore root |
| `combined-playerbots.patch` | modpak `patches/playerbots/` | AzerothCore/modules/mod-playerbots/ |
| `combined-<target>.patch` | any other modpak `patches/<target>/`, e.g. `individual-progression` | that repo's root |

Copy combined-core.patch into your AzerothCore root directory. Apply it like this:

```text
git apply --ignore-space-change --ignore-whitespace combined-core.patch
git add .
git commit -m "Add WHE core patch"
```

If you want playerbots, also copy combined-playerbots.patch into your AzerothCore/modules/mod-playerbots/ directory and apply:

```text
git apply --ignore-space-change --ignore-whitespace combined-playerbots.patch
git add .
git commit -m "Add WHE playerbots patch"
```

Without the script, apply each modpak's `patches/core/` and `patches/playerbots/` files the same way, in manifest order.

## 3. Set up the DBC-SQL pipeline

Edit the config file in [DBCTool](https://github.com/Medviten/DBCTool-256-bit) and point it to a disposable database (e.g. `dbc`). It will **drop and recreate** it, which requires the proper permissions, and backing up your DB first is a very good idea. SQL dumps are cheap.

Import clean DBCs, make any modifications you want, and then dump the database. Point [DBCTool](https://github.com/Medviten/DBCTool-256-bit) at this dump – it's your save state.

Edit `tools/scripts/build-dbc.manifest` by commenting out features to exclude. `F-091_race-setup` has to stay first, and `F-026_custom-race-support` is required for any custom race. Copy `build-dbc.conf.dist` to `build-dbc.conf` and fill in your paths and logins, **back up your DBC files**, then run build-dbc.sh.

Each race keeps its settings in the world database (`player_race_template`, see F-091_race-setup), so the modpaks' world SQL has to reach it. In build-dbc.conf, point `EXTRA_SQL_DATABASES` and `EXTRA_SQL_PATTERNS` at your world database with the pattern `sql/db-world/base/*.sql`, and set `WORLD_DATABASE` to it so that the files the client needs (step 4) are exported too. Without these rows, a custom race gets no starting taxi nodes or Collector's Edition voucher, and no language or bot mounts from the stock race it copies.

It should put the new DBCs straight into your server's data/dbc directory, **overwriting whatever is already in there**.

**Back up your existing DBC directory before running any scripts! It will overwrite them!**

It can also reset your world database before running the modpak SQL files against it, so make a dump as backup!

### Modpak patches

Some modpaks also need code changes outside this module, e.g. F-063 (Running Wild and Two Forms) needs a patched client. Such a modpak ships them as `patches/<target>/*.patch`, where `<target>` is the repo they apply to:

| Folder | Applies to (from its root) |
| --- | --- |
| `patches/core/` | AzerothCore |
| `patches/playerbots/` | mod-playerbots |
| `patches/client/` | wowdecomp-256-bit |
| `patches/interface/` | a folder holding the stock interface file (see the modpak's readme) |

build-patch.sh adds them to the combined patches described in step 2, in manifest order.

The script notes every file that several of these patches touch, since patches made separately can conflict there.

To add patches to a modpak, make the change in the target repo and save `git diff` from its root, e.g. `git diff > modpaks/F-063_worgen_racial_spells/patches/client/running-wild.patch`.

---

## 4. Install patch-A.MPQ

Copy:

```text
patch-A.MPQ
```

into the `Data` directory of your WoW 3.3.5a client.

Example:

```text
World of Warcraft/
└── Data/
    └── patch-A.MPQ
```

The models, textures and interface files are in [WHE-common](https://github.com/Medviten/WHE-common), which both versions of this project share.

Then copy what the pipeline exported into `patch-A.MPQ/DBFilesClient/`, so the client matches the server: the DBCs, `PlayerShapeshiftModel.csv` and `ShapeshiftSkinColorRaces.csv`. If you build on another machine, `tools/scripts/deploy-dbc.sh` can do this over SSH: it runs build-dbc.sh there and syncs these files to your client (copy `deploy-dbc.conf.dist` to `deploy-dbc.conf` first).

Several realms with different modpaks can each have their own DBCs in one client: run `build-dbc.sh <realm>` / `deploy-dbc.sh <realm>`, with the realm's differences in `build-dbc.<realm>.conf` (and `deploy-dbc.<realm>.conf` if needed). With `LOCAL_DATA_DIR` set, deploy-dbc.sh puts them in `patch-A.<realm>.MPQ`, which the wowdecomp client only loads while `realmName` is that realm, over the shared `patch-A.MPQ`.

Modpaks that change the minimap (F-010, F-013) also need `md5translate.trs`. Set `ORIGINAL_TRS` in `build-dbc.conf` to the client's stock `Textures\Minimap\md5translate.trs`, and the pipeline writes the stock file plus the modpaks' rows next to the CSVs. Copy it to `patch-A.MPQ/Textures/Minimap/`: it replaces Open Azeroth's, whose rows it already contains.

---

## 5. Compile AzerothCore

Compile AzerothCore after installing the module and applying the patches. The new world tables are created when the server starts.

After that, adding or removing a race doesn't need a recompile: races are data, so running build-dbc.sh and restarting is enough. You only need to recompile when a patch or the module's own code changes, including when you turn on a modpak that has `patches/core/` or `patches/playerbots/` (apply those first).

See the official AzerothCore documentation for information about installing and compiling modules:
https://www.azerothcore.org/wiki/installing-a-module

---

## 6. Client Executable

You need the [wowdecomp-256-bit](https://github.com/Medviten/wowdecomp-256-bit) client, built as its readme describes. The DBCs and packets use 256-bit race masks, which a stock WoW 3.3.5a executable can't read, patched or not. Signature checks are off by default in this client, so it accepts the modified client files.

---

# Bug Reports

Bug reports and testing feedback are very welcome.

When reporting a problem, please include whenever possible:

* Module version
* AzerothCore revision
* Race
* Class
* Client locale
* Whether the character was newly created
* Relevant worldserver log output

For race/class problems, please describe exactly which skill, spell, racial, armor type or weapon proficiency is missing.

This makes problems significantly easier to reproduce and fix.

---

# Updating

Because this project is still in active development, files and database structures may change between versions.

Before updating:

* Back up your world database
* Back up your working DBCs

After updating, recompile if patches or the module's code changed, run build-dbc.sh again, and copy the new DBCs and CSV files to your client.

Do not assume that characters created with one development version will always behave identically after a future update.

---

# Credits

This project builds upon the work of many developers in the AzerothCore and WoW modding communities.

Special thanks to:

* **heyitsbench** and **Helias** – original [Worgoblin]([url](https://github.com/heyitsbench/mod-worgoblin)) [module]([url](https://github.com/Helias/mod-worgoblin)) adaptations
* **idempotentiation** – [Worgoblin fork]([url](https://github.com/idempotentiation/mod-worgoblin)) and Playerbots compatibility work
* **abracadaniel22** – [AzerothCore High Elf]([url](https://github.com/abracadaniel22/azerothcore-highelf)) and [Fly Anywhere]([url](https://github.com/abracadaniel22/mod-fly-anywhere)) modules
* **heyitsbench** – original [ARAC]([url](https://github.com/heyitsbench/mod-arac)) module
* **ChromWolf** – updated [ARAC]([url](https://github.com/ChromWolf/mod-arac-updated)) module with custom spells for Blood Elves and Draenei
* **Mattiks** – playable Mag'har Orcs
* **Amarion** – playable Ogres
* **Baercraft** – lots of support and bugfixes, especially with Playerbots compatibility and the playable Dark Iron Dwarves
* **Justurn / Zeppelin-Craft** – inspiration for modular DBC handling in SQL
* **Nehyren** – [retroported](https://github.com/tbcstar/Nehyren) Shadowlands models
* The **Open Azeroth** team – Open Azeroth map edits
* **gitdalisar** – [Faction Free]([url](https://github.com/gitdalisar/mod-Faction-Free)) module
* **Kalibros** – Lightforged Draenei, Nightborne and Void Elf models, textures and customization data from his races package
* **Shotboom12** – [Aetheria](https://github.com/Shotboom12/aetheria-client)'s Kyrian and Venthyr models, customization catalogs and [racials](https://github.com/Shotboom12/aetheria-server)
* The AzerothCore community
* Everyone else who has helped test, debug, translate and improve the project

---

**Current Status: 🚧 Work in Progress / Development Version**
