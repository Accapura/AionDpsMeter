<div align="center">

<img src="docs/screenshots/release-1.3.6.jpg" alt="Aion DPS Meter 1.3.6 — Accapura" width="100%">

# Aion DPS Meter

**Damage meter, event schedule and fight statistics for AION 2**

[![Version](https://img.shields.io/github/v/release/Accapura/AionDpsMeter?label=version&color=ffc66b&style=for-the-badge)](https://github.com/Accapura/AionDpsMeter/releases/latest)
[![Download](https://img.shields.io/badge/download-Windows%20x64-7c5cff?style=for-the-badge&logo=windows)](https://github.com/Accapura/AionDpsMeter/releases/latest)
[![License](https://img.shields.io/badge/license-GPL--3.0-3a3058?style=for-the-badge)](LICENSE)

[Русский](README.md) · **English**

<sub>[Features](#-features) · [Screenshots](#-screenshots) · [Install](#-install) · [Hotkeys](#️-hotkeys) · [How it works](#️-how-it-works)</sub>

</div>

---

## What’s new in 1.3.6

- **Redesigned installer.** A purple-and-gold design with the shark emblem and Accapura credit. Setup checks .NET 10 Runtime and Npcap and shows progress when installing missing components.
- **Capture status.** The overlay shows whether the meter is waiting for the game, identifying your character, or ready for a fight. Right-click the overlay to copy diagnostics, including the mode, target type, target ID and name when available, and the last automatic mode change.
- **Fight history.** If the meter detects network stream gaps during a fight, the history and fight details show an “Incomplete data” label with the number of gaps.
- **Game data.** Fixed loading of built-in NPC and skill names in the Windows build. The Melee Training Scarecrow now appears by name and is recognized as a dummy. Added 22 Ludra HM entries, including four bosses.
- **Characters.** Equipment rarity colors now match the official AION 2 website’s dark theme. Combat power and item level use the official profile colors.

## ✨ Features

| | |
|---|---|
| ⚔️ **In-game overlay** | DPS, damage, share, crit and healing for every player. Boss HP, fight timer, phases and kill ETA, your place and the gap to your record. Dungeon: Boss (dungeons only), Mobs and Dummy (DPS test on a training dummy) modes. Gear score and combat power columns, eDPS / aDPS, ping indicator and lag alert. |
| ⏳ **Enrage timer** | A countdown to the boss enrage (5:00 of combat) next to its HP — for bosses with a confirmed time. |
| 🎯 **Solo view** | Your own DPS, place in the group, damage, share and crit in big numbers instead of the group list. |
| 🏆 **Records** | A “New record” toast right after the fight, personal bests per boss, comparison with your previous fight and with your class median. |
| 📈 **Statistics** | Fight history with search and export, DPS chart with boss phases, growth chart, two-fight comparison, DPS by class. |
| 🎼 **Rotation and hit quality** | A skill timeline over the fight and crit, back, perfect, heavy, multi and double hit rates for every skill. |
| ☠️ **Death recap** | Who hit you with what in the last 12 seconds before dying, death statistics. |
| 💬 **Share a fight** | Result card image, a line for the in-game chat (`Ctrl+Shift+T`) and one-click posting to a guild Discord channel; “Boss fight” status in your Discord profile. |
| 📅 **Schedule and checklist** | Events, rifts and world bosses in the selected server time, reminders, custom events, field boss timers from the game. A daily and weekly checklist that resets by itself. |
| 🎥 **Streamer mode** | Player nicknames become “Player NN” in the overlay and the app (`Ctrl+Shift+H`). |
| ⚡ **Light updates** | Start updates from within the app. Launch at Windows sign-in is optional. |
| 🔔 **Notifications** | Hide themselves after 8 seconds (3–30 in settings); every kind has its own switch and sound, 6 new soft sounds and 10 styles to choose from. |
| 🎨 **Look** | 15 color themes, corner shape (rounded or square), position of the menu and overlay buttons, 14 damage-list views (three compact ones — just your DPS) and a “Damage only” button (`Ctrl+Shift+U`). The Black Flame and Zombie themes have living effects you can switch off. 10 notification styles, Russian and English. The result card follows the theme colours. |
| 🔊 **Event sounds** | Personal best, death, phase change, boss kill and fight start — each with its own sound and volume; muted in streamer mode. |
| 🖼️ **Fight card** | A picture with the fight summary: copy, save or send to Discord. Three styles, compact and full view. |
| 📊 **Session and tempo** | The Session tab summarizes your play session by fights and bosses; Tempo shows damage uptime and main skill usage. |
| 💜 **Support the author** | The app is free. The About page has a QR code for a voluntary donation via SBP (Russian banks); it unlocks and blocks nothing. |

## 📸 Screenshots

<p align="center"><img src="docs/screenshots/en-themes.png" alt="Themes and overlay views: colours, corner shape and interface layout" width="100%"><br><sub><b>Themes and overlay views: colours, corner shape and interface layout</b></sub></p>

<table>
<tr><td width="33%" align="center"><img src="docs/screenshots/en-overlay.png" alt="Overlay"><br><sub><b>Overlay</b> — group damage, GS and CP, ping</sub></td><td width="33%" align="center"><img src="docs/screenshots/en-solo.png" alt="Solo view"><br><sub><b>Solo view</b> — your DPS and place</sub></td><td width="33%" align="center"><img src="docs/screenshots/en-toast.png" alt="Record"><br><sub><b>Record</b> — toast after the fight</sub></td></tr>
<tr><td width="33%" align="center"><img src="docs/screenshots/en-fight.png" alt="Fight history"><br><sub><b>Fight history</b> — class, previous fight, ping</sub></td><td width="33%" align="center"><img src="docs/screenshots/en-chart.png" alt="Fight chart"><br><sub><b>Fight chart</b> — DPS per second and phases</sub></td><td width="33%" align="center"><img src="docs/screenshots/en-rotation.png" alt="Rotation"><br><sub><b>Rotation</b> — skill timeline and hit quality</sub></td></tr>
<tr><td width="33%" align="center"><img src="docs/screenshots/en-history.png" alt="History"><br><sub><b>History</b> — search, filters, export</sub></td><td width="33%" align="center"><img src="docs/screenshots/en-bosses.png" alt="Records"><br><sub><b>Records</b> — DPS growth per boss</sub></td><td width="33%" align="center"><img src="docs/screenshots/en-compare.png" alt="Compare"><br><sub><b>Compare</b> — where damage was lost</sub></td></tr>
<tr><td width="33%" align="center"><img src="docs/screenshots/en-death.png" alt="Death recap"><br><sub><b>Death recap</b> — the last 12 seconds</sub></td><td width="33%" align="center"><img src="docs/screenshots/en-card.png" alt="Result card"><br><sub><b>Result card</b> — for Discord and chat</sub></td><td width="33%" align="center"><img src="docs/screenshots/en-todo.png" alt="Checklist"><br><sub><b>Checklist</b> — daily and weekly</sub></td></tr>
<tr><td width="33%" align="center"><img src="docs/screenshots/en-schedule.png" alt="Schedule"><br><sub><b>Schedule</b> — events in server time</sub></td><td width="33%" align="center"><img src="docs/screenshots/en-settings.png" alt="Settings"><br><sub><b>Settings</b> — notifications and event sounds, streamer mode</sub></td><td width="33%" align="center"><img src="docs/screenshots/en-whatsnew.png" alt="What’s new"><br><sub><b>What’s new</b> — after an update</sub></td></tr>
<tr><td width="33%" align="center"><img src="docs/screenshots/en-session.png" alt="Session"><br><sub><b>Session</b> — the evening and its trend</sub></td><td width="33%" align="center"><img src="docs/screenshots/en-tempo.png" alt="Fight tempo"><br><sub><b>Fight tempo</b> — uptime and skills</sub></td><td width="33%" align="center"><img src="docs/screenshots/en-compact.png" alt="Compact overlay"><br><sub><b>Compact overlay</b> — just your DPS</sub></td></tr>
</table>

<p align="center"><img src="docs/screenshots/en-zombie.png" alt="Zombie theme: a swaying crowd and a green lightning along the border of the window, overlay and notifications" width="100%"><br><sub><b>Zombie theme: a swaying crowd and a green lightning along the border of the window, overlay and notifications</b></sub></p>

<p align="center"><img src="docs/screenshots/en-installer-1.3.6.jpg" alt="Version 1.3.6 installer showing the shark emblem and component status" width="70%"><br><sub>Main screen of the redesigned installer</sub></p>

## 📥 Install

[Download the installer on GitHub](https://github.com/Accapura/AionDpsMeter/releases/latest)

1. Download **`AionDpsMeter.v1.3.6.exe`** from the release’s **Assets**. Choose your language and installation folder, then click “Install”.
2. If setup detects that **.NET 10 Runtime** or **Npcap** is missing, click “Download and install components”. Approve the Windows prompt if shown. Npcap opens its own installer. Keep its default options.
3. Open Aion DPS Meter from the Start menu before signing in to your character. If the game is already open and the overlay asks you to re-enter your character, return to character selection and sign back in.

**System:** Windows 10 or 11 x64. **Supported clients:** AION 2 Global on Steam and PURPLE.

Manual component downloads · [.NET 10 Runtime](https://dotnet.microsoft.com/download/dotnet/10.0) · [Npcap](https://npcap.com/#download)

## ⌨️ Hotkeys

| Keys | Action |
|---|---|
| `Ctrl+Shift+D` | show / hide the overlay |
| `Ctrl+Shift+L` | lock the overlay (click-through) |
| `Ctrl+Shift+R` | reset the meter |
| `Ctrl+Shift+C` | share the fight summary (image and text, or to a Discord channel) |
| `Ctrl+Shift+1` / `3` / `4` | Dungeon: Boss / Mobs / Dummy mode |
| `Ctrl+Shift+M` | next mode (cycle) |
| `Ctrl+Shift+T` | fight summary as a line for the in-game chat |
| `Ctrl+Shift+H` | streamer mode (hide nicknames) |

Every combination can be changed in Overlay → Hotkeys.

## 🛡️ How it works

Aion DPS Meter **only reads** the game’s network traffic on your computer (via Npcap): it sends nothing to the game and does not read or change its memory or files.

> [!IMPORTANT]
> The app is not affiliated with or endorsed by NCSoft. NCSoft has not publicly banned such damage meters, nor officially allowed them — you use the app at your own risk with regard to the NCSoft terms of service. If NCSoft bans them, fight reading will be disabled by an update. AION 2, class names and emblems are the property of NCSoft.

## 🔧 Building from source

Build the fight reader and run the app from source. Publishing the fight reader automatically checks the embedded game data.

```powershell
Push-Location bridge
dotnet publish -c Release -o ../bridge-out -p:UseAppHost=false
Pop-Location

Push-Location app
npm install
npm start
Pop-Location
```

To build setup, install NSIS with `amd64-unicode` support, Python with Pillow and Playwright, and Chromium. Give the generator a staged Windows build containing `AionDpsMeter.exe`, `resources/app`, and `resources/bridge`.

```powershell
python -m pip install Pillow playwright
python -m playwright install chromium
Push-Location setup
python art2.py 1.3.6
python gen.py 1.3.6 ../dist/AionDpsMeter-win32-x64
makensis setup.nsi
Pop-Location
```

## 🙏 Credits and licenses

Aion DPS Meter is distributed under the **GNU GPL v3** — see [LICENSE](LICENSE).

- **AionMeter.Core** — [cyberbadger6969/aion2-dps-meter](https://github.com/cyberbadger6969/aion2-dps-meter) (GPL-3.0) — game protocol parsing.
- Game data tables — [taengu/A2Tools-DPS-Meter](https://github.com/taengu/A2Tools-DPS-Meter) (GPL-3.0); healing skill ids and class emblems — [Kuroukihime/AIon2-Dps-Meter](https://github.com/Kuroukihime/AIon2-Dps-Meter) (GPL-3.0). AION 2 game data © NCSOFT.
- Ludra HM target IDs and boss classification come from [Kuroukihime’s game data update](https://github.com/Kuroukihime/AIon2-Dps-Meter/commit/127007df66b074e2a4ede1df3ca22bc209607dd7) (GPL-3.0).
- SharpPcap, PacketDotNet (MIT), Electron (MIT), Chromium, Manrope font (SIL OFL 1.1).

## 💬 Author

<table><tr>
<td><img src="app/assets/logo.png" width="72" alt=""></td>
<td><b>Accapura</b><br>Development, ideas and support<br>Discord: <b>Accapura</b> · <a href="https://discord.com/users/256419758369538048">message</a></td>
</tr></table>

If the meter misses a fight, right-click the overlay and select **“Copy diagnostics”**. Include the report and a description in a GitHub [issue](https://github.com/Accapura/AionDpsMeter/issues) or send them to the author on Discord.
