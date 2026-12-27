# Changelog

The changes in each release of utakata. The downloads and each release's
full notes are on the [releases page](https://github.com/vita-recomps/utakata/releases);
[INSTALLING](docs/INSTALLING.md#updating) explains how to update.

## Unreleased

### Added

* Added a hold-to-speed-up button (**F3** by default, configurable key or
  gamepad button/chord in `shinobido2.ini`, and live **2x / 3x / 4x**
  **Speed-up factor** in **Controls** settings). Automatically disengages
  during menus and system dialogs.

## 0.5.1 (2026-12-21)

### Added

* **Settings → Trophies** shows local trophy progress for the active game edition.
* Press **F4** or hold **L3 + R3** for one second to open an exit prompt.
  Confirm with Cross or Enter, or resume with Circle or Esc. Both shortcuts
  can be changed or disabled in `shinobido2.ini` under `[controls]`.
* On Android, **Settings → Game → Manage add-ons** opens setup to install
  DLC or mods. The game asks for confirmation before exiting.

### Fixed

* Backported fixes for the Android Vulkan display freeze at **60 and 90 Hz**
  ([#5](https://github.com/vita-recomps/utakata/issues/5)). This update fixes
  swapchain semaphore reuse and queue locking, uses `FIFO` for Android
  VSync, and includes upstream memory-leak fixes.
* **Setup now refuses an update unpacked over the game**
  ([#10](https://github.com/vita-recomps/utakata/issues/10)): a dump merged
  with its update carries the update's `param.sfo` beside the game's files;
  that mix matches no PFS index and can't be decrypted, and the failed
  install deleted the patch that was already there. The installer now
  recognizes the mix, says that NoNpDrm dumps keep the game in `app/` and
  the update in `patch/`, and leaves existing content alone.
* Windows Remote Desktop sessions prefer Vulkan Immediate presentation
  over FIFO to avoid capping the game below 60 FPS.
* Crash logging flushes queued messages and falls back to the system log
  if the normal log cannot be flushed.

### Changed

* macOS releases use ZIP archives that preserve executable permissions
  and symbolic links.
* Switched utakata's license to MITNC-1.0.
* Added Android to the README banner.

## 0.5.0 (2026-12-13)

### Added

* Desktop releases now check the installed game at launch and rebuild
  outdated modules automatically. Android reuses compatible builds.
* Android setup offers a GPU driver picker. The on-screen right stick
  offers swipe camera controls in the touch layout editor.
* Adaptive Android launcher icon with a monochrome layer for themed icons.
* **Game → Menu language** switches the settings menu immediately. The menu
  and installer each offer 11 languages. Game text still depends on the
  installed edition.
* Android diagnostic reports include device state and more detail about
  setup failures. They filter peer addresses from retained logs.

### Fixed

* Saving over an imported read-only save no longer crashes the game.
* Synced the shared runtime with SS Delta v0.8.0, including Android motion
  input after display rotation and handling of missing video player handles.
* **Android setup no longer trips over a picked file that is gone**
  ([#6](https://github.com/vita-recomps/utakata/issues/6)): the files picked
  for setup are kept between attempts, so a file deleted or moved since it
  was picked failed the whole install; it is now left out, said in the log,
  and a file picked twice installs once.
* **The version check now says what an unknown `eboot.bin` is**: a repack or
  a dump left encrypted carries an executable this port can't run, and the
  old message told the player to install an update their dump already had.

## 0.4.0 (2026-12-03)

### Added

* EU 1.02 (PCSB00049) support, including the original German and Italian
  language options alongside English, French and Spanish.
* Contributor guidelines, a security policy, and templates for issues and
  pull requests.

### Fixed

* Infinite Ninja Tools now keeps single-item stacks usable after spending
  their last tool.
* **Setup now catches missing game updates up front**
  ([#4](https://github.com/vita-recomps/utakata/issues/4)): importing a base
  1.00 dump without the required update now reports the missing version
  before downloading firmware, cleans up an unsupported `eboot.bin` if the
  version check fails, and no longer leaves a half-installed folder that
  skips the importer and launches 1.00 on the JIT.
* **Importer log wrapping and status message**: the desktop setup window now
  wraps long log lines instead of clipping them horizontally, points to the
  log messages below on failure, and clarifies that the update is required
  unless already inside the dump.

## 0.3.1 (2026-11-30)

* Asia 1.01 (PCSH00001) now offers Traditional Chinese under **Settings →
  Game → Language**. Restart the game after changing the language.

## 0.3.0 (2026-11-30)

* Added Asia 1.01 (PCSH00001). See [the installation guide](docs/INSTALLING.md#asia-101)
  for preparing a MaiDump game ZIP.
* Synced with SS Delta 0.7.1's shared runtime and setup changes. Android now
  has a touch layout editor, custom driver ZIP import with startup recovery,
  diagnostic report sharing, and a code scan countdown and build progress
  that survive reopening setup.
  [Touch layout editor](https://github.com/vita-recomps/Vita3K/pull/3),
  [driver import](https://github.com/vita-recomps/Vita3K/pull/4) and
  [diagnostic reports](https://github.com/vita-recomps/Vita3K/pull/2) by ELLINDON.
* Added in-game controls rebinding, second inputs, independent stick
  sensitivity, new button prompt styles and an FPS overlay.
* Added 40, 45, 90 and 120 FPS mission presets alongside 30 and 60.
  The hub, menus and scenes that need stock timing stay at 30 FPS.
* Added CAS sharpening and PNG/DDS texture replacement and export by Abdeygodin.
  [Vita3K CAS change](https://github.com/vita-recomps/Vita3K/pull/8)
  [Vita3K texture replacement](https://github.com/vita-recomps/Vita3K/pull/9)
* Inherited Vulkan V-Sync switching, GPU shutdown draining, corrupt
  Vulkan cache recovery, and a crash summary at the end of the log.
  Setup now gives clearer errors for bad licences and incomplete dumps.

## 0.2.1 (2026-11-25)

ss-delta 0.5.2's fixes to the front end and the setup.

### Fixed

* **Android: 0.2.0 couldn't build the game on the device**: the setup
  stopped at "Recompiling eboot" (`FileNotFoundError: ...
  overrides/eboot.json`), as the APK didn't carry the mouse camera's fixes
  to the game's code. **A game built for Android by a PC (`--android`)
  stopped at the title**: that code used a clock Android's app doesn't
  provide, so the game's main module didn't load. It now uses the
  system's clock, on every platform.
* **Android: the game's files wouldn't install on some phones**
  ([ss-delta #23](https://github.com/vita-recomps/ss-delta/issues/23)),
  such as a Galaxy S25: the setup stopped at "Failed to load archive
  file". The app now reads the files you pick through the access Android's
  file picker gives it, instead of opening them again by name, which those
  phones refuse to an app without storage permission.
* **Building the Android app's game from a Windows PC** (`--android`)
  stopped with `relocation R_AARCH64_ABS64 cannot be used against symbol
  ...; recompile with -fPIC` in 0.2.0.
* **Graphics cards whose driver has neither shader interlock nor
  raster-order attachment access** (the log's `Framebuffer reads:` line
  says "no, no": Qualcomm's own Adreno driver, older AMD Radeon such as
  the R5 APUs) leave effects that blend with the picture to the card's
  own blender, or read a copy of the picture, as ss-delta 0.5.2 does
  against blocks in its smoke and fog
  ([ss-delta #17](https://github.com/vita-recomps/ss-delta/issues/17)).
  Other cards draw exactly as before. `[debug] shader_blend` turns it off.

### New

* **The log lists every graphics card** Vulkan offers the game, and
  `[debug] gpu` picks one by its number there (for a laptop that starts
  on the wrong one).

## 0.2.0 (2026-11-24)

What ss-delta 0.4 and 0.5 have, apart from multiplayer, which this game
doesn't have, and ss-delta's fixes to its own game
([plan](docs/03-plan.md), Phases 10 and 11).

### New

* **Android** (64-bit ARM with Vulkan; made for Snapdragon handhelds such
  as the AYN Thor): an APK whose setup screen builds the game on the
  device from your dump, in about 8 minutes on a Snapdragon 8 Gen 2, or a
  PC that has built the game copies it over (`--android`). Turnip offered
  on Adreno; on-screen controls for phones, with a **CROUCH** button that
  holds R. **Import a Vita save** on the icon's long-press menu (a folder
  or a .zip, through `--import-save`).
* **Language:** the game's English, French or Spanish text, and the
  system dialogs with it (**Language** on the settings menu's Game page,
  `[game] language`). The game itself follows the console's language only.
* **Mouse camera** on a PC: Tab or a middle click captures the cursor, and
  the mouse turns the camera exactly as far and as fast as it moves, in
  the field and in the hook's aim: the game's camera code takes the mouse
  itself (in the recompiled code, [D16](docs/decisions.md)), not through
  the stick's slow, speeding-up turn. Sensitivity and inverted vertical on
  the Mouse page.
* **Xbox button prompts:** A, B, X, Y, LB, RB, Menu and View instead of the
  PlayStation symbols in the game's prompts, its HUD and the pause menu's
  Basic Controls page (each language's), or whichever the connected
  gamepad has (**Button prompts**, `[game] button_labels`).
* **Cheats** on a Cheats page of the settings menu, all off, switched
  while the game runs: infinite health, infinite ninja tools and items,
  one-hit kills, maximum money and maximum stats.
* **Skip intro logos** (off by default): from the loading screen straight
  to the opening movie, which Start skips.
* **rePatch mods,** kept beside the game in `fs/ux0/rePatch/` and read in
  place of its loose files (**Mods (rePatch)**). Add-ons and mods can be
  added after the build, in seconds, without building again.
* **RecompLauncher:** each release carries a `recomplauncher.json`.
* **Building without internet:** `--download-only <folder>` saves what the
  first build downloads (the firmware; `--for` adds other platforms'
  compilers and adb), and a build then takes it from that folder
  (`--offline <folder>`, the importer's "Downloaded files" row, or a folder
  named `offline` in the game's folder). Firmware PUPs you already have
  work too, whatever their names. See
  [INSTALLING](docs/INSTALLING.md#without-internet).
* **The cursor hides by itself** when the mouse has been still for 3
  seconds, and at once when you use a key or a gamepad; moving the mouse
  shows it again (**Hide idle cursor** on the Mouse page, `[mouse]
  hide_cursor`).
* From ss-delta's front end and kit: an Exit page in the settings menu,
  laptops with two GPUs use the faster one, the setup's log in
  `shinobido2/setup.log`, decrypted dumps laid out as `ux0`, and the
  Windows setup works from a temp folder whose path has a space.

### Changed

From ss-delta 0.5.1's setup (its D32):

* **The compiler comes with the release; no Microsoft licence.** The
  game's code is compiled with zig on Windows too, as on Linux and macOS,
  and each release carries it: the first build downloads only the PS Vita
  firmware (about 180 MB; Windows downloaded 650 MB before), and there is
  no licence to accept. `--accept-microsoft-license` is still accepted
  and does nothing. The release download is about 90 MB larger.
* **Fallback downloads:** when Sony's server (or ziglang.org) doesn't
  answer, the setup takes the same files from the Wayback Machine's
  copies, checked by SHA-256.
* **RecompLauncher: no second build for nothing.** Run again with the same
  release and the same dump, the setup ends at once ("Already built"); a
  new release or another dump still builds, and `--rebuild` builds
  anyway.

### Fixed

* **Skip intro logos at 60 fps hung on a black screen** before the title
  (found during 0.2.0's testing): the skip could race the game's own step
  past the first logo, so the opening movie never started. The skip now
  checks that the movie started and starts it again if not.

From ss-delta's setup
([ss-delta #13](https://github.com/vita-recomps/ss-delta/issues/13)):

* **Linux and the Steam Deck: the update in the same folder as the game
  could be left out.** A NoNpDrm dump's `app/` and `patch/` were installed
  in the order the file system lists them, and on Linux the update could
  come first and fail; the setup then stopped with "eboot.bin is not a
  build this port supports". The game is now always installed first, and
  the setup says when the update is missing ("the game's version 1.00").
* **Games copied straight off a Vita** carry the PSN account's own
  licence, usable only on that Vita. The setup now says so before its
  downloads, takes the NoNpDrm licence in the dump's `license/` folder in
  its place, and uses a licence given with a folder or `.zip` (it used to
  be ignored). See [INSTALLING](docs/INSTALLING.md#what-you-need), "From
  your own Vita".
* A folder whose game failed to install while something else in it
  installed counted as installed, and the setup stopped later without the
  reason.

## 0.1.0 (2026-11-18)

The first release: Windows, Linux (the Steam Deck among them) and macOS
on Apple Silicon, each built from the player's own dump on its first
start, natively, in its own folder.
