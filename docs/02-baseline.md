# 02 — Baseline: how the game behaves today

## SS Delta 0.8.0 sync

On 2026-12-13, the shared Vita3K base was `1ff6c4b8`, with the Android
icon and settings changes through `fdf8fa3ac`. The kit already matched
SS Delta at `df8a8a13`.

* Windows Vulkan, isolated Asia 1.01 install with seven existing native
  modules. The settings overlay showed Russian display and cheat labels.
  Switching to Japanese on the Game page updated the menu immediately.
  The INI saved `menu_language = japanese` and kept `language = english`.
  The run ended with zero native-to-JIT calls. All ten runtime tests passed,
  including the catalog audit of 23 game-specific strings per translation.
* The desktop kit packaging check loaded all 11 installer languages.
  The ARM64 debug APK contained the same catalog and the native build
  tools. On an AYN Thor, setup showed the adaptive icon, switched from
  English to Traditional Chinese and retained the choice across a cold
  restart. The isolated test app was then removed.
* This pass did not test Android gameplay, Linux or macOS builds, or
  SS Delta's game-specific expanded camera.

## First run: ss-delta's fork through a shim (2026-10-12)

**Setup.** No fork branch exists for this game yet. `ss-delta.exe` boots
PCSA00152 only, so the run uses a copy of it with a shim file system:

* `build/ssd-shim/`: `ss-delta.exe` (ss-delta fork `1f100891`,
  RelWithDebInfo, with dynarmic) plus its DLLs, `data/` and
  `shaders-builtin/`. Its own `ss-delta.ini`: `vita_fs =
  <repo>/build/shimfs`, `[recompiled] enabled = false` (everything
  on the JIT), scale 1, volume 0.
* `build/shimfs/`: junctions to `extracted/vita3k/fs/{os0,sa0,vs0}` and
  `ux0/{addcont,license}`, and `ux0/app/PCSA00152` → our
  `ux0/app/PCSE00015`. `ux0/user/` is a real folder, so the saves stay in
  the shim.
* The game reports its own title ID (`PCSE00015`) from `param.sfo`. ELF
  dumps and saves use it.
* ss-delta's game-specific code does nothing here: the `boot_config.ini`
  override finds no file, and the add-on unlock finds no `quest_param.csv`.
  Both only log a warning.
* Fixed settings, as ss-delta (D4 update 4): Vulkan, `high-accuracy`,
  surface sync on, `memory-mapping: double-buffer`, offline mode.
* Machine: the AMD Radeon 760M test PC, Windows 11.

**ELF dump** (`--dump-elfs 45`): bootimage, sysmodule, libc, libfios2,
libSceFt2, libpvf and libscemp4 come out decrypted and relocated
([01-research](01-research.md#recompiler-probe-local)). This replaces an
external SELF decryptor, as in ss-delta D11.

**Driven run** (`tools/v3kdrive.py` from ss-delta, input pipe, no focus):

| Point | Result |
|---|---|
| Boot | Acquire and Spike logo movies play (`libscemp4` LLE, H.264 through SceVideodec) |
| Title | "Press START button", correct, **30 fps** |
| Main menu | New Game / Continue. The cursor wraps; cross confirms, circle backs out. Continue with no save opens the system's Load dialog ("There is no saved data") as a Vita3K overlay, which `frame:` captures do not show (use `shot:`) |
| New Game | Select Difficulty / Options, then the intro: a painted map scene, text panels |
| Tutorial field | **Gameplay reached.** Player model, lighting, HUD (map, objective list) correct. Move, jump and crouch tick their objectives. **30 fps** (36 samples: 30–31) |

Rendering: no visible errors in title, menus, intro or the tutorial field.
Not yet seen: cutscene FMV with subtitles, combat, effects, other maps.

**Log, whole session:**

* NGS (audio): `Game is using unimplemented reverb audio module`, `...
  envelope ...`, `... equalizer ...`, `Unimplemented sceNgsModuleGetPreset`.
  The likely root of the known SFX dropout ([01-research](01-research.md)).
  Audio was muted for this run, so nothing was heard.
* Saves: the game probes `savedata0:/SlotParam_0.bin` … `SlotParam_9.bin`
  (ten slots). The `SlotParam_N.bin` naming is the same as Soul
  Sacrifice's.
* One `ksceKernelAllocMemBlock` NO_MEMORY at boot (firmware side), and one
  `_sceKernelWaitThreadEnd` on an unknown thread at the end. Neither had a
  visible effect.
* Stubs hit: `sceAppUtilInit`, `sceCommonDialogSetConfigParam`,
  `sceNpTrophyCreateHandle`, the codec engine memory calls, three FIOS
  overlay calls, `sceKernelGetCpuId`. No crash.
* Trophies: `TROPUSR.DAT` missing (no trophy data set up). Harmless.

**Not yet measured:**

* audio heard, and the SFX dropout reproduced (needs 2–3 missions, or the
  "sprint over corpses" shortcut from compat #1193);
* the upstream Vita3K release on this machine (OpenGL and Vulkan; ss-delta
  found upstream Vulkan crashing on the 760M);
* an RTX 4090 run;
* per-thread CPU time, thread count;
* ~~update 1.02~~ (below).

## Update 1.02 through the same shim (2026-10-12)

1.02 installed over 1.00 ([01-research](01-research.md#update-102-local)).
The shim's junction follows it, so nothing in `build/ssd-shim` changed.

* **ELF dump:** the eboot differs (see [hashes](hashes.md)); bootimage,
  sysmodule, libc, libfios2, libSceFt2, libpvf and libscemp4 are
  byte-identical to the 1.00 run, at the same addresses. Only
  `adhoc_matching` (loaded by ss-delta's dump code, not by the game) moved
  from `0x805D9000` to `0x805DA000`.
* **Driven run:** logos → title → menu (New Game / Continue) → New Game →
  intro map → the first in-engine cutscene, all rendered correctly, **30
  fps** (samples 28–31; the 28s are during loads). The title showed up
  later than the 1.00 script expects: still in the logo movie at 30 s, the
  title by about 40 s. Use `wait 40000` before the first `start`.
* **Log:** at boot the game opens `app0:/patch.dat`,
  `app0:/RomImage/PSP2/US/Sound/StreamPack/StreamPackDLC.dat` and
  `addcont0:/DLC001X000000000/RomImage/DLC/DLCVersion000.txt`, with no
  errors: the add-on is found. Otherwise the same warnings as 1.00 (the
  NGS reverb/envelope/equalizer modules, `sceNgsModuleGetPreset`, the same
  stubs, one firmware-side `NO_MEMORY`).
* **Not yet checked:** that the DLC missions show up in the game (needs
  play to the mission board).

## Audio baseline: the SFX dropout reproduced (2026-10-13)

**Setup.** The shim as above, 1.02, `[audio] volume = 100`. In-game: Easy,
Music Volume 0 (so the recording holds sound effects and voices only),
SFX 100. The game's output was recorded with `third_party/recomp/tools/proccap`: Windows
process loopback, only this process, with its session turned down to −80 dB
so nothing was heard. The recording is scaled back up. Loudness per
window came from `third_party/recomp/tools/wavstats.py`. Input came from `v3kdrive.py`
scripts: swings (Square ×3), dashes (Circle + stick), jumps (Cross).

**Run 1 (one process, 2 h 04 min):**

| Time into the run | What | Sound effects |
|---|---|---|
| 0–8 min | boot, menus, intro, tutorial lessons | yes |
| 8–38 min | stress loop in the tutorial field: ~400 swings, dashes and jumps a minute | **yes, steady** (−27 to −29 dB RMS, peaks −3 dB, ~600 onsets/min) |
| 38–77 min | the loop's presses ran past the tutorial's end into the hub menus (not intended) | menu sounds only |
| 77–84 min | save; mission 1 "Request for Help" loaded, restarted once, ended | yes |
| 86–95 min | mission 2 "Kill Kinokuniya": load, then *Restart Mission* after each ~90 s cycle | yes after the load and the 1st restart |
| **95 min** | **2nd restart in mission 2 (about the 6th mission load of the session)** | **gone, for good** |
| 95–124 min | 10 more cycles; three 20 s probes (swings, dashes, jumps): in the same mission, in a new mission (after giving up and a new day), and after *Back to Title* + loading the save | **exact digital silence** (−100 dB) in every probe |
| | cutscene after a failed mission | **dialogue audible** (−30 dB) |
| | the "Mission Failed" sting | silent |

**Run 2 (new process, same save):** the first mission's probe has sound
effects again (−27 dB, peaks −3 dB).

**What this shows:**

* Reproduced: sound effects stop and stay stopped while voice playback
  goes on, as in every Vita3K report.
* The loss is **sudden, and it came at a mission load**, not during
  combat. 30 minutes of constant swings in the tutorial didn't trigger it.
  **Hypothesis:** each mission load (or restart) leaks something in the SFX
  path, and after about six the SFX path dies. That fits "after 2–3
  missions" (each mission has loads and retries) better than a per-sound
  leak. The "faster when sprinting over corpses" report is not explained
  yet.
* Nothing saved is involved: Back to Title and reloading don't help, and
  a new process does.
* The log has nothing at the moment of the loss (no NGS warning or error;
  Vita3K logs each NGS error once, and the only NGS lines are the first-use
  warnings at boot). Phase 5 needs the instrumentation listed in
  [01-research](01-research.md#vita3ks-ngs-and-this-game-code-reading-2026-10-13).
* The dropout came 6 loads into the session. To get there quickly, load
  the `hub-day1` save, start a mission and use *Restart Mission* (pause →
  top item → Yes) every ~90 s, probing in between.

**Files** (git-ignored): `build/audio/run1.wav`, `run2.wav` (the
recordings), `chunks.log` (each step's start offset in the recording),
`run1-vita3k.log`, the `cycle.sh` and `probe.sh` scripts and their
screenshots, `build/saves/hub-day1/` (a save at the hub, day 1, after the
tutorial: `SlotParam_0.bin`, `data0000.bin`).

**Driving pitfalls seen:** `v3kdrive.py` children outlive a stopped
background shell and keep pressing buttons (see CLAUDE.md). The menus
react slowly: give each press 3 s or more, and check with screenshots.

## Native code (Phase 3, 2026-10-13)

`shinobido2.exe` (fork `games` + render-target logging), `[recompiled]
enabled = true, jit = true`, with `ssd_aot_eboot.dll`, `ssd_aot_libc.dll`
and `ssd_aot_libfios2.dll` in `dist/shinobido2-test`. Driven by
`tools/to-mission.py` and v3kdrive, counters from `SSD_AOT_COUNT=1
SSD_AOT_STATS=<file>`.

| Run | Native share | Escapes | JIT inside the 3 modules | Differential | fps |
|---|---|---|---|---|---|
| boot → mission → combat (first build) | 99.4% | 87 → 9,406 (libc `memcpy`, through `memmove`'s `bx ip`) | 0 | — | 30 |
| same, after the tail-call fix | 99.4–99.5% | **0** | **0** | — | **30** (112 samples 30, 41 at 31) |
| boot → mission → combat → *Restart Mission* → combat, `SSD_AOT_DIFF=2000` | 99.7% | 0 | 0 | 50,727 calls, **0 mismatching**, 1,341 skipped (HLE calls, atomics) | 11–31 (the checker's shadow runs) |

* The rest of the JIT time is the firmware's MP4 player
  (`libscemp4`, reached through SceMp4 stubs) and other firmware code,
  all for Phase 4.
* `SSD_AOT_DIFF=100` slows the game to 4–5 fps and turned the screen red
  and dark (the shadow runs' undo racing other threads, as ss-delta saw at
  20); use sparse intervals.
* Rendering matched the JIT build in every screenshot (field, mission
  start, combat, restart).

## No JIT (Phase 4, 2026-10-13)

`dist/utakata-p4`, installed by `install-game.py --no-jit` from the pkg
files (game, 1.02, add-on) and the PUPs: `shinobido2.exe` without dynarmic,
seven recompiled modules (eboot, libc, libfios2, sysmodule, libSceFt2,
libpvf, libscemp4), `jit = false`.

| Run | fps | Native | Escapes | Stops |
|---|---|---|---|---|
| boot → New Game → intro cutscene → tutorial (move, jump, crouch, dash) | 30–31 | 100% (1.6 G instructions, JIT 0) | 0 | none |
| hub save → first mission → combat → *Restart Mission* | 30–31 (199 × 30, 74 × 31) | 100% (2.1 G, JIT 0) | 0 | none |

* libscemp4 (the movie player) loaded three times by the first mission,
  each time at `0x805B4000`, where its native code expects it.
* Before the firmware modules were generated from `<module>.elf` names,
  their places were held but never released, so they loaded elsewhere and
  the game stopped at once with "no native code" in sysmodule.

## The SFX dropout: cause and fix (Phase 5, 2026-10-14)

No-JIT install (`dist/utakata-p4`), sound recorded by `tools/sfx-soak.py`
(3–12 cycles of 30 s combat + *Restart Mission* in the first mission).

| Build | Cycles | SFX loudness per cycle | Polls of voices Vita3K had ended |
|---|---|---|---|
| fork before the envelope fix | 12 | −27 to −28 dB, steady | (not counted) |
| before the fix, with a temporary counter | 3 | −26 to −27 dB | **71,000** (every frame, never freed) |
| with the fix (`fe8659d0`) | 3 | −27 to −28 dB | **2** (freed at once) |

* A first counter (distinct ended voices still polled) rose by exactly one
  per mission load before the fix: the leak is one voice per load in
  mission 1. Twelve loads did not exhaust the pool there; Phase 0's
  dropout came in mission 2, after about six loads in total.
* The envelope gain changed no measured loudness.
* **Memory** (`tools/memwatch.ps1`, every 15 s for 30 min over four game
  sessions): the game's private memory 1.2–1.6 GB and flat within each
  session (1,599 → 1,602 MB over 12 restarts), handles flat; free RAM never
  below 4.9 GB. No leak in the game. Windows Defender peaked at ~1 GB while
  scanning build and test output.

## Caution binding (Phase 7, 2026-10-14)

The `caution` touch binding (F, right trigger) puts its finger on the
topmost caution eye. When it goes down, the front end reads back one frame
and slides a 150-point template of the eye's frame (wings, rim and pupil,
taken where white and red eyes over five backgrounds agree) down x = 896;
the first y scoring under 30 (mean difference per channel) is the eye.

| Screenshots | Score |
|---|---|
| 12 with an eye (white, red, one fading in, one over a bright wall) | 4.9–20.7 |
| 104 without (field, combat, menus, cutscenes, system pictures) | 43 and up |

In the field (no-JIT build, scale 2), after fighting until an eye showed,
holding F logged `caution: eye at 896, 258` and turned the camera to the
enemy; it turned back on release. With no eye shown it logged
`no eye on screen` and touched nothing. Yellow and purple eyes were not
in the samples; they share the frame (**hypothesis**: they match the
same way). `v3kdrive.py` cannot press F for the game (front-end keys need
the window focused), so this check focused the window by hand.

## Sound effects and 60 fps (Phases 5 and 7, 2026-10-14)

No-JIT build, test install with the `hub-day1` save, scale 2.

**Effects** (`[audio] effects`, reverb and release fades, on by default
in `shinobido2.exe` only):

| Run | Cycles | SFX loudness per cycle |
|---|---|---|
| effects on | 6 | −26.8 to −27.5 dB, steady |
| effects on (after the preset fix) | 2 | −27.2, −27.5 dB |
| effects off | 2 | −27.6, −26.9 dB |

* The first draft wrote the preset over the `SceNgsBufferInfo` on the
  game's stack; fixed before these numbers.
* With the fix the reverb buss gets preset 0 (decay 1.49 s, wet only),
  but its input stayed silent: the game sends 0 to it in these scenes,
  and no stop asked for a fade. Both effects are idle here; later areas
  may use them (**hypothesis**).

**60 fps** (`[display] frame_rate = 60`): the log shows
`frame_rate: 60 fps` and one fixed step changed to 1/60 at boot.

| Check | 30 | 60 |
|---|---|---|
| FPS in the field (23 samples per pass) | 30–31 | 57–60 |
| Boot → hub → mission 1 (`to-mission.py`) | ok | ok (3 passes) |
| Restart Mission | ok | ok |
| Logo movies, no input | 7.3 s, 3.7 s | 7.2 s, 3.6 s |
| Same inputs from the spawn (walk, side-step, jump, dash) | — | same positions as at 30 |

* One 60 fps boot stalled on a black screen after the first logo: the
  movie module's place (`0x805b4000`) was taken between its unload and
  reload, and its next load had no native code. The place was freed and
  reserved again a moment later, and other threads allocated in between;
  three of four 60 fps boots showed the warning. Fixed in the fork (`c5dcca1c`):
  the code segment stays allocated as the place and the next load takes
  it over. Every movie load since went back to `0x805b4000`.
* The owner's play at 60 to the ending: gameplay right, HUD and menus
  twice as fast (expected), and two mid-mission story scenes (between
  the two bosses of the last two missions) at twice the speed with their
  audio at normal speed. No movie played there (log): real-time scenes.
  Since then, scripted scenes run at 30 at that setting (fork `shinobido2:
  scripted scenes at 30 fps`): a mission's opening scene from save 56 ran
  at 30 fps for its 20 s and play at 60 before and after. The two scenes
  themselves need boss 1 beaten; the owner can confirm them.
* Owner's test of the second-to-last mission with that build: the
  mission's opening scene at 30 then 60, but a boss's intro scene
  switched to 30 and the fight stayed there (the scene flag stays set: the
  intro leads into the fight without the scene's end). A scene now also
  needs the player frozen; the opening scene still runs at 30 with it.
  The owner's next test: the fight still at 30, and the log showed the
  player "frozen" through it. Memory dumps of the HUD manager, its widgets,
  the script controller and the player (scene and play) found the HUD's
  shown byte; a scene now needs the HUD hidden instead. The opening scene
  runs at 30 with it, play at 60. Owner's test: boss 1's intro at 30,
  fight at 60, outro at 30; after the load, boss 2's intro at 60 and
  twice as fast, with the HUD byte "shown" through it. Now a scene is the
  script controller holding an event scene (`[*0x8146ac74+0x10]`): on
  the opening scene it is set from the scene's load (2 s before the flag
  and the HUD byte) to its end. Owner's test: boss 2's intro right, but
  both fights at 30 (the event scene stays loaded through a fight). With
  all four signals in that log: a scene is an event scene with the HUD
  hidden or without the scene flag; replaying the log through it gives
  30 for each intro and outro and 60 for both fights.
* The owner played the second-to-last mission through with that rule:
  right end to end. On the owner's suggestion, only the event scenes that
  ran fast (after a load, no scene flag) now run at 30; the others play
  at 60 as in the playthrough. Replaying the log: 30 only for boss 2's
  intro and a second or two while a scene loads. The opening scene plays
  at 60 (30 for 1.8 s of its load). The final mission's scene between
  its bosses is for the owner to confirm.
* Outside missions (no script controller: the title, its menus, the hub
  and the mission results) the game runs at 30 too (owner's request: menu
  animations step by 1/30). Checked: title and hub at 30, field and pause
  menu at 60, "Mission Failed" at 60, then results and hub at 30.

**DLC mission** (the owner's New Game+ save, 2026-10-14, 60 fps): the
mission list starts with "An Unsettling Shadow…" (gold frame, enemies
"Mirror Spirit (Minion)"); it loads and plays at 59–60 fps with the DLC's
tools on the HUD. "Today's Events" introduces the DLC on the first hub
visit.
* `tools/to-mission.py` matched the hub by its banner, which shows the
  hub's background; that changes, so the hub check now uses the menu,
  the message bar and the button help.

## Texture shimmer: cause and generated mips (Phase 7, 2026-10-14)

The owner saw the ground grain and shimmer in motion in the tutorial
field; a Vita shows the same (2026-10-13). A temporary sampler trace in
mission 1's street (each texture once, as the fork configures it):

| Textures of 128 px or more | Count |
|---|---|
| swizzled, repeating, **no mips** (UBC1 21, UBC3 13) | 34 |
| swizzled, repeating, full chains (8-11 levels) | 32 |
| other (linear or tiled, clamped) | 4 |

All but one ask for linear min/mag and linear mip filtering with LOD bias
0. So half the repeating ground and wall textures alias at a distance, as
in ss-delta (its 02-baseline, "Ground shimmer in motion").

`[display] mipmaps = true` (fork: `renderer: generated mips`, off by
default) gives such textures a full chain: decompressed at upload, each
level blitted from the one above. In mission 1 with it: textures render
correctly, the far walls fade smoothly instead of breaking up, 30 fps
held (a dip to 25 on arrival while textures are decompressed). The two
runs faced different ways at the spawn, so there is no like-for-like still;
the owner judges it in motion.

## Native against JIT (Phase 8, 2026-10-14)

The current fork (sound effects, scene pacing, module reloads, generated
mipmaps) with the JIT build and `jit = true`, `SSD_AOT_DIFF=2000`: boot →
mission 1 → combat → *Restart Mission* → combat (`tools/sfx-soak.py`, 2
cycles), the shadow JIT re-running sampled native calls.

| Run | Calls checked | Mismatching | Skipped | Native share |
|---|---|---|---|---|
| 30 fps | 35,790 | **0** | 826 | 100.0% |
| 60 fps | 43,062 | **0** | 1,123 | 100.0% |

Havok and the AI run inside the eboot's native code, so the fights check
them as far as sampling reaches; the owner's playthrough found no
difference in play.

## Colour outputs clamped (2026-10-18)

ss-delta's fog colour leaves its vertex shaders through COLOR0/COLOR1 and
goes above 1 (its 02-baseline, "Blue haze in ST02A"); clamped to [0, 1]
it matched the Vita. The same switch here, against a hardware screenshot
of mission 1's start (the street after the tutorial prompts):

| Colour balance (R, G, B over their mean) | Vita | Unclamped | Clamped |
|---|---|---|---|
| whole frame | 1.01 0.94 1.05 | 0.91 0.88 1.21 | 1.03 0.93 1.05 |
| right wall | 1.09 0.97 0.94 | 0.94 0.94 1.12 | 1.09 0.96 0.96 |

Unclamped, the walls were also near black (10,10,12 against 29,26,25;
clamped 33,29,29). `shinobido2.exe` sets `clamp_color_varyings` (fork
`a32f1c4c`); `VITA3K_CLAMP_COLOR_VARYINGS=0` turns it off for comparison.

## Upstream Vita3K on this machine (2026-10-13)

The stock release in `extracted/vita3k` (`v0.2.1 4152-38bce160`, the
build ss-delta compared against), 1.02, the `hub-day1` save, scale 1:

| Renderer | Boot → title → hub (save loaded) | Mission field ("Request for Help") |
|---|---|---|
| OpenGL | correct | **correct, 30 fps** (samples 30–31) |
| Vulkan | correct | **correct, 30 fps** (27–32, mostly 30) |

* Unlike Soul Sacrifice Delta, upstream Vulkan **doesn't crash** on the
  Radeon 760M with this game. So upstream is a usable reference on both
  renderers here, which helps Phase 6 (renderer differences against our
  fork).
* No visible difference from the fork in these scenes.
* Not run: the RTX 4090 (it needs the owner's other PC; see the plan).
  Done later (2026-10-15): the owner played the NVIDIA package on the RTX
  4090 PC, and the game worked with no issues seen.

**DLC check, so far:** the hub up to day 4 lists only story missions, and
the day-1 letters are regular ones. The Mirror Spirits missions didn't
appear yet; they may unlock later in the story (**hypothesis**). The
add-on itself is found at boot.

## ss-delta's 0.4.0 features (Phase 10, 2026-11-21)

`shinobido2.exe` built games-only on Windows (fork `36e098b3` and later,
kit `dd07e72`, then `f7f6f91`), run from the v0.1.0 test folder
(`build/release-ci/utakata`, `hub-day1` in slot 1), scale 2, 30 fps,
native code throughout; findings in
[01-research](01-research.md#ss-deltas-040-features-phase-10-2026-11-21-local).

| Check | Result |
|---|---|
| Today's fork and kit, `to-mission.py` | first mission's field; eboot, libc, libfios2, libscemp4, sysmodule verified; 0 native-to-JIT calls; 30 fps |
| `[game] language = french`, `spanish` | title, menu, Load dialog, hub, mission board, briefing and Basic Controls in that language; mission names stay English |
| rePatch: Spike's logo movie as `logo_acquire.mp4` (`--install-content`) | "1 file ... read in place of the game's own"; Spike's logo played twice |
| `[game] skip_intro` | the opening movie at about 26 s instead of 46; Start → title → Continue → hub → mission as before |
| Mouse camera through the pipe (`mouse:`), yaw read from the camera matrix | asked / turned: 10° / 9.6°, 90° / 93.6–100°, 2° / 2.7–4°, 1° / 1.6°; pitch 10° / 11–15°; diagonal 15°+15° / 14.7°+14.5°; at the pitch limit, 150° asked gave the limit and the next move answered at once |
| Cheats, all on | money 9,999,999; both characters' level 99, SP 255, stamina 200, offence, defence and zankoku 100 (the player's maximum health 200 in the next mission); health written to 10 came back to 200; other characters at 1; a placed board kept its count |
| `[game] button_labels = xbox` | the prompt bar's "A OK B Back", SELECT as View on the hub, Basic Controls' X Y B A in English and French |
| A release folder from this commit (`make-setup.py`), `setup.py --install` game + 1.02 + add-on, downloads from the shared cache | built in 3.1 min; `recomplauncher.json` at the top with the stamped version |
| 2026-11-24, fork `1a78ad86`, kit `38cb384` (ss-delta 0.5.1): a release folder (467 MB, zig 0.17.1 in `setup/toolchain`), `shinobido2.exe --dump` game + 1.02 + add-on `--offline <the PUPs> --build-only`, on a machine busy with other jobs | built with zig in 5.0 min, nothing downloaded (2,965 MB folder); again with the same parts: "Already built" in 0.5 s; first mission's field: eboot, libc, libfios2, libscemp4, sysmodule verified, 100% native, 0 native-to-JIT calls |
| 2026-11-24, the mouse camera through the eboot's overrides (D16; MSVC-built eboot, pipe `mouse:` steps, angles from the camera matrix), 30 fps | 90° right in 0.1 s: 90.00° by its end; 30° left: 30.00°; 10° down: 10.00°; up 15 then down 15 at once: back where it began; hook's aim: 90° right, 10° down, 30° left with 10° up, all exact, and after it the camera keeps the aimed direction; the stick unchanged (500 ms right: 32°) |
| The same at 60 fps | 90° right: 90.00°; 180° left with 30° down: exact; up 30 then down 30: back where it began |
| The stick fallback (the release's eboot, no overrides), the same script | right 60°: exact (in about a second); up 20 then down 20 at once: ends at the −20° limit; with drops on reversal (rejected): right 90 then left 30 ended 26° left |
| 2026-11-25, v0.2.1's final draft (`b966bcb`, kit `7a72d44`): its APK over the Thor's app with an older build stamp | the setup built again from the installed game, no dump: **6.1 min**; the first mission's field, NativeCPU, the eboot's `mouse_camera` fixes, verified against guest memory |
| 2026-11-25, `--android` from v0.2.1's Windows folder with the fixed overrides | modules compiled for Android in **6.0 min** (`-fPIC` again); `ssd_aot_eboot.so`'s undefined symbols `abort`, `clock_gettime`, `sched_yield` only; the Thor to the first mission's field |
| 2026-11-25, fork `b70141dd`, kit `6a38912` (ss-delta 0.5.2): 0.2.0's release folder (its modules) with this commit's `shinobido2.exe`, `to-mission.py` | the first mission's field, NativeCPU, "eboot feature mouse_camera", 30 fps; the log's new `Vulkan devices: 1 AMD Radeon 760M Graphics`, `Framebuffer reads: raster-order attachment access no, shader interlock yes` (the #17 paths not taken) |
| Skip intro logos at 60 fps, before and after the fix | before: black before the title on every boot, scene in state 8 with the movie player at status 0; after: three boots at 60 fps (one re-entry each) and one at 30 (none) to the mission |
| `shinobido2.exe --dump=<mod folder> --build-only` with the game built | the mod alone installed in 1 s, no rebuild (v0.1.0's kit couldn't) |
| That folder, `--import-save hub-day1`, `to-mission.py` | the mission natively, every loaded module verified, the mod read |
| ss-delta's #13 setup fixes (fork `c43094b3`, kit `36a902e`, 2026-11-23), `install-game.py --no-recompile` with the game's pkg and licence only | stops with "eboot.bin is the game's version 1.00 ... its update wasn't installed over it" (`game.json` `eboot_sha256_other`) instead of a bare hash |
| The same with game + 1.02 + add-on pkgs | eboot 1.02, the add-on in `addcont/PCSE00015/DLC001X000000000`, as before |
| `dumpinfo.licence_kind` on the game's and add-on's `work.bin` | both `nonpdrm` (an account ID written over 0x08: `account`), so the new account-licence stop can't misfire on this dump |

Seen once: a boot that stayed black with the window at 30 fps, its log
ending 2 s after start (in the application's init). The next start, with
the same build and settings, was normal, and it didn't come back in about
fifteen later boots. Not understood (**hypothesis:** a race at boot,
unrelated to the new settings, all of which were off or data-only then).

## Android on the AYN Thor (Phase 11, 2026-11-21)

The AYN Thor Max (Snapdragon 8 Gen 2, Adreno 740, Android 13) over
wireless adb, its built-in controls driven with `sendevent` (as in
ss-delta's 09-android). `libshinobido2.so` from the NDK r29 games build in
WSL (fork `95693020`, then `14684f22`; 68 MB stripped), the APK from the
shared Gradle project (`-Pgame=shinobido2`, 22.7 MB without the build
tools, 108 MB with them). Defaults: scale 1, 30 fps.

| Check | Result |
|---|---|
| Debug APK, no modules (JIT), Qualcomm's driver, the test folder's `fs/` pushed with `android.py push` (1.3 GB, 1.8 min) | opening movie → title → Continue → Load dialog → hub → first mission's field; **30.2 fps** in the field |
| From a release folder of this commit: `setup.py --android --console` (the PC route, D25) | the seven modules recompiled and compiled with zig for Android, the APK installed, `fs/` and modules copied: **6.4 min** in all (eboot module 29 MB) |
| That app from its launcher icon: the Turnip offer, Download | Turnip T23 injected; every module verified, **NativeCPU, 0 native-to-JIT calls**; the field at **30.0 fps** (longest frame 33 ms) |
| Qualcomm's driver (JIT) against Turnip (native), the field's first picture | the same picture: 0.1% of pixels differ by more than 40, from animation (leaves, the idle pose) |
| A test package (`.devtest`) with the build tools, from its launcher: the game's pkg + `work.bin`, the 1.02 pkg, the add-on's pkg + `work.bin` picked in Android's file picker (from `Download/`, after a media scan: files pushed over adb aren't listed until then), Build | firmware from Sony, install, version check and module dump in **2 min**, recompiling and compiling **5.4 min** (83 files, 5 at a time): **about 7½ min** from Build to Play; the add-on installed (`addcont/PCSE00015/DLC001X000000000`); 150 MB in the app's storage, 1.2 GB in its shared folder |
| The modules built on the device against the PC's | all seven **byte-identical** (SHA-256) |
| Play, Turnip, `hub-day1` copied in, the first mission | NativeCPU, 0 native-to-JIT calls, **30.0 fps** |
| The same package updated (a new `versionCode`) | the setup came back without asking for the dump, rebuilt in **5.3 min**; the save stayed; the mission again |
| On-screen controls switched on over the built-in gamepad (Controls page) | the Vita's buttons, sticks and menu button; **CROUCH** beside R; a tap holds R (the ninja crouches and stays down), the next tap lets go |
| System dialogs' icons | the log's "Image resource file 'icons/cross.png' could not be opened" (the APK lacked Vita3K's `icons/`); packed since fork `14684f22` |
| The release workflow's manual run (GitHub, `e1a0d14`, 2026-11-22) | all four jobs in 40 min (the APK 11 min); the APK verifies (v2) with the vita-recomps release certificate; the Windows archive's `setup/android/shinobido2.apk` is the same file |
| Rendering sweep (11c, 2026-11-22): six saves (the day-1 hub, the owner's days 13, 26, 42 and 56, New Game+ with the add-on's missions), each loaded, the hub, the board's first mission, five pictures in the field while the camera turns; the Windows build of the same commit (scale 1, 30 fps) against the Thor with Qualcomm's driver and with Turnip T23 (native modules, scale 1, 30 fps) | **the same picture on all three** in every area reached (the town at night from two starting points, the forest at dusk, the castle grounds, the hub and its event pages): lighting, distant haze, falling leaves, the HUD; no black rectangles, no missing fog. Camera angles differ a little (the stick over adb lands at another moment), and the board's first mission changes between loads, so not every row is the same mission |
| Field frame rate by driver (the day-1 mission, the camera turning) | Qualcomm's driver **30.0 fps**, Turnip **30.0 fps**, the longest frame 33.4 ms on both |
| Power (USB input on the charger, battery full: the whole device; the first mission, the camera turning, 90 s each, brightness 164, AYN performance mode as noted) | home screen 2.06 W; Standard 30 fps 1× **2.39 W** (GPU 401 MHz, 8% busy); Standard 60 fps 1× 2.54 W (16%); Standard 60 fps 2× 3.36 W (26%); High Performance 60 fps 2× 3.32 W (615 MHz, 17%); every run at its full rate (lowest 2 s sample 59.9), the battery at 24–25 °C. Roughly 9½ hours of play at the default and 7 at 60 fps 2× from the 23 Wh battery (**hypothesis**: from USB input, not measured unplugged) |
| A release-signed APK of this commit (vita-recomps key, versionCode 10, the build tools regenerated: the screen says "about 8 minutes"), installed after the debug apps were removed; from the launcher, the three pkgs and two licences picked from `Download/`, Build | firmware, install, scan, recompile and compile: **built in 5.2 min**, the add-on installed; Play → the Turnip offer ("Not now") → title → hub-day1 (copied in for the check, then removed) → the first mission on **NativeCPU**, every module verified, Qualcomm's driver, **30.0 fps**. Android 13 asked for notifications at Build, and the build waited behind the question until it was answered |
| Right trigger (`caution`) in the forest mission with a solid eye | the log's `caution: eye at 896, 258` (the frame read-back works on the Adreno); the eye lit and the camera turned to the guard. A finger held on the eye (`input motionevent`) does the same. A translucent eye scores 73 against the template on the Thor's screenshots and isn't matched |
| The settings menu over the Load dialog | drawn over it; the D-pad moves within the menu; Circle closes it and the dialog goes on (Yes/No) |
| **Import a Vita save** (the icon's long-press menu, fork `07bfa876`): a .zip, then the save's folder, from `Download/` | each imported into slot 7 through `--import-save` as a front-end step, the saves before in `save-backups/<time>`; the save listed as "Imported" and loaded (day 26 at the hub) |
| `frame_rate` and `scale` (Turnip, the default `auto`): the day-1 town and the day-26 forest, 60 s of running and turning the camera each, 2 s SurfaceFlinger samples | 30 × scale 1: **30.0** fps in every sample; 60 × 1: **59.9–60.0**; 30 × 2: **30.0**; 60 × 2: **59.9–60.0**, in both areas. At 60 no frame took longer than 16.7 ms; at 30 the longest was 50.1 ms (a frame one refresh late, now and then). Thermal status 0 after every run. Scale 2 (the log's "Resolution multiplier: 2") renders 1920×1088 and is visibly sharper, no artefacts |
| The kit's comparison tests on the device (regenerated, `recomp_tests` per module built with the NDK against the Android games build's dynarmic, run under ss-delta's `guarded-test.sh`, 256 iterations per form, 64 per function) | eboot 5,711 + 300, libc 2,733 + 107, libfios2 1,900 + 40, libSceFt2 3,533 + 133, libpvf 1,468 + 23, libscemp4 1,385 + 20, sysmodule 353 + 0: **17,083 instruction and 623 function tests, 0 failing**, 6 min, peak 253 MB (eboot) |
| The JIT with native code (`SSD_AOT_NATIVE=0`) | `std::terminate` at the first native boundary: dynarmic's arm64 backend asserts in `RegAlloc::PrepareForCall` on `CallHostFunction`'s empty arguments (`Value::GetImmediateAsU64`), which x64 skips; the fork's hooks now pass three arguments (`886b5884`) |
| Differential mode (`SSD_AOT_DIFF=2000`, `debug-env.txt` with `SSD_AOT_STATS`), the first mission, combat and Restart Mission | **28,144 calls checked, 0 mismatching**, 606 skipped (HLE calls, atomics); 99.9–100% of instructions native |
| Every call of `810f054c` (`SSD_AOT_DIFF_ONLY`), which an earlier sampled run had flagged once | 111 mismatches in a minute on the Thor, against **0 in 2,472 calls on the PC**: always one word, `80424d70`, native `0x80000012` / JIT `0x80000092`, written six to eight times per call; registers and all other memory agree. It is the slot where the random-range helper `8100018c` (`rand()`) pushes the caller's `s16`/`s17`, below the stack pointer once the call returns: a tiny denormal intermediate that differs in its last bits on arm64. Contraction is off (`-ffp-contract=off`); which side rounds it differently is a **hypothesis** to settle with a targeted test |
| Sound-effect soak (`sfx-soak.py`'s cycle on the device): the day-1 mission, 12 cycles of swings, dashes and jumps (~39 s each over adb), then pause → Restart Mission; loudness from the fork's log (`8e8289ff`, `debug.vitarecomps.audio_levels`: each port's level every second, before the volume setting, so the run was silent) | **steady**: −33.6 to −37.2 dB RMS, peaks −5.6 to −6.8 dB in every cycle, no fall-off; the log shows all 12 reloads (`StreamPackBGM.dat` opened twice per load). Not comparable with Phase 5's −27 dB (that was the recorded mix); the log folds repeated identical lines, so silent seconds count less, the same in every cycle |

Found on the way:

* Holding Select for the settings menu also opens the game's own Select
  action (Manage Tools in a mission, Help on the hub) underneath, as on a
  PC with the gamepad (the menu opens after the hold). Harmless; closing
  both takes two presses.
* The controls overlap the HUD's corners (the map under L, the tool belt
  under the left stick) and the right-hand caution eyes lie under the
  face buttons; a finger on an eye goes to the game (the shared rule for
  touch spots), so Circle's upper edge gives way to the eye there.
* The Turnip offer's text (black rectangles in fog and smoke) is
  ss-delta's finding. In this game's sweep Qualcomm's driver drew
  everything as Turnip and Windows did, at the same frame rate: this game
  doesn't need Turnip as far as the sweep reached. Not covered: smoke and
  blood effects of the tools and combat, the story scenes and movies.

## Asia 1.01 on Windows (2026-11-30)

* The prepared PCSH00001 game imported as a folder and as a ZIP. Both the
  embedded Mirror Spirit add-on and the separate add-on ZIP installed.
  The game opened `addcont0:/DLC001X000000000/RomImage/DLC/DLCVersion000.txt`.
* Setup dumped and recompiled all seven modules. The native build reached
  Asuka Village from a test save and entered the first mission. The counters
  reported 100% native instructions for this run. The mouse turned the field
  camera and the frame-rate hook switched between the menu, event and mission
  modes.
* Save import and export round-tripped a test save byte-for-byte through
  `ux0/user/00/savedata/PCSH00001`. Circle confirmed both the game menus and
  the Vita load dialogs.
* Skip Intro opened `S000_00_opening.mp4` directly. The same run reached the
  first mission and exited cleanly.
* The updated frontend also reached the US 1.02 menu on native code.

## SS Delta 0.7.1 sync (2026-11-30)

The runtime and kit include the shared changes used by SS Delta 0.7.1.
Five Windows runs reached the first mission with 100% native instructions.
At 1×, with V-Sync off, FPS measured between F5 markers in the field and hub:

| Game | Mission preset | Field | Hub |
|---|---:|---:|---:|
| Asia 1.01 | 40 | 39.95 | 29.98 |
| Asia 1.01 | 45 | 44.75 | 29.98 |
| Asia 1.01 (fresh setup) | 60 | 59.99 | 29.99 |
| US 1.02 | 90 | 89.99 | 29.94 |
| Asia 1.01 | 120 | 119.36 | 29.98 |

The 90 FPS run logged a return to 30 during the event scene after loading,
then resumed 90 in the field. The 40 and 90 FPS runs also confirmed the
guest's fixed timestep matched the selected rate. Both regions loaded the
test save and passed a save round-trip in their own title directories.

The US build reached the title menu with CAS and the FPS overlay enabled,
exported seven PNG textures, and found the test replacement again after
F9. It also booted with a truncated Vulkan pipeline cache and rewrote the
cache on exit. Toggling V-Sync in the menu changed the Vulkan present mode
from Immediate to FifoRelaxed during play.

Fresh Windows setup accepted the prepared Asia ZIP and separate Mirror
Spirit add-on, identified the Asia 1.01 executable and built all seven
native modules from scratch. The new build opened the installed add-on
and reached the first mission at 60 FPS. The Windows setup ZIP passed an archive
integrity check, and its bundled Python and Zig built and loaded the AOT
smoke module.

Six shared runtime tests passed, including frame pacing and corrupted-cache
recovery. The kit's Windows and ARM64 Android AOT smoke tests passed. The
Android debug APK built and its bundled assets and signature verified. The
host-side Android tests covered touch layout, driver ZIP validation and
report redaction. The Thor check was deferred. These game runs cover the
first mission.

## v0.3.0 pre-publishing checks (2026-11-30)

These checks used the downloads built from tag `v0.3.0` (`189858f`). All
four downloads passed SHA-256 and tag attestation verification. The Windows,
Linux and macOS setup archives each include the same signed Android APK.

| Check | Result |
|---|---|
| Windows US 1.02, clean setup | Installed the base package, update and optional Mirror Spirit add-on with local firmware. Built all seven native modules. The first mission ran at 60 FPS in NativeCPU with zero native-to-JIT calls. |
| Windows Asia 1.01, clean setup | Installed the prepared Asia game ZIP and separate add-on, built all seven modules, and reached the first mission at 45 FPS with zero native-to-JIT calls. Skip Intro opened the story movie directly, and the save round-tripped with Circle confirmation. |
| Thor in-place upgrade from v0.2.1 | The release-signed APK rebuilt all seven US modules on the Thor in 5.5 minutes. The build resumed at the same step after leaving and reopening setup. The existing save stayed byte-identical. The first mission and gamepad camera worked at 30.0 FPS with 100% native execution on Turnip. A button could be moved in the touch editor and the preview change discarded. |
| Windows-built Android deployment to Thor | The bundled toolchain built all seven ARM64 modules on Windows. The release's `--android --push-only` step copied them and the installed US game. All seven module hashes matched the Windows outputs and the app copied them into internal storage. The existing save stayed byte-identical and the first mission ran at 60.1 FPS with 100% native execution. The normal launcher opened the deployed game without rebuilding. |

The game runs cover the first mission. Linux and macOS were checked at the
archive level.

## Traditional Chinese on Windows (2026-11-30)

* On Asia 1.01, **Settings → Game → Language** saved Traditional Chinese
  as `chinese_t`. Restarting picked up the setting and selected guest
  language 6. The title menu, Vita load dialog and Asuka Village appeared
  in Traditional Chinese.
* Circle confirmed the save dialogs and mission selection. The native
  build reached the first mission with 100% native instructions and zero
  native-to-JIT calls. The language menu saved English again.
* The US 1.02 menu offered English, French and Spanish, and a Traditional
  Chinese launch override fell back to English.

## v0.3.1 pre-publishing checks (2026-11-30)

These checks used the exact draft downloads from `v0.3.1` (`d656ed7`).
All four passed SHA-256 and tag attestation verification. The desktop
archives passed integrity checks and contained identical copies of the
signed Android APK. Android's version code is 301 and its certificate
matches `v0.3.0`. Linux and macOS were checked at the archive level.

| Check | Result |
|---|---|
| Windows US 1.02 | Setup accepted the base, update and add-on packages with local firmware and built seven modules. The game round-tripped the test save, opened the add-on and reached the first mission at 60.0 FPS with zero JIT calls. The menu offered English, French and Spanish. The launch override for Traditional Chinese fell back to English. |
| Windows Asia 1.01 | Setup accepted the prepared ZIP and separate add-on, built seven modules and opened the add-on. Traditional Chinese persisted after restart and selected guest language 6. The title menu, load dialog and hub were localized. Circle entered the first mission with zero JIT calls. The settings menu saved English again. |
| Thor US upgrade from v0.3.0 | The release-signed APK rebuilt all seven US modules in 5.6 minutes using the installed game. The original settings and save files were byte-identical after the test. The restored US installation launched normally with its native code. |
| Thor clean Asia 1.01 | The app accepted the prepared ZIP and the two local firmware files. It built seven modules in 6.8 minutes after the code scan. Traditional Chinese selected in Settings → Game → Language persisted after a normal restart. The title menu, Vita load dialog, village, mission briefing and pause menu displayed localized text. Circle loaded the save and started the mission. The right stick turned the camera at 30.1 FPS with 100% native instructions and zero native-to-JIT calls. |

The Windows setup attempts inside the Codex sandbox hit a Zig cache rename
error. Both completed outside it using the shipped toolchain. On Thor,
the imported US test save still supplied its English mission name and save
description. The game was closed and the isolated Asia copy and staged
files were removed from the Thor after the checks.

## EU 1.02 on Windows (2026-12-03)

* Clean setup detected the base package as EU 1.00 and asked for 1.02 before
  downloading firmware. With the EU 1.02 patch and local firmware added,
  setup installed both packages with the base game's `work.bin` and built
  all seven native modules with the bundled Zig toolchain. The EU eboot
  recompiled 16,974 functions with zero unsupported instructions.
* The Windows frontend imported and exported the same test save under
  `ux0/user/00/savedata/PCSB00049`, skipped the boot logos, and loaded
  Asuka Village and the first mission. The player moved and mouse input
  turned the field camera by 9.5 degrees. Samples had a median of 30 FPS
  in the hub and 60 FPS in the mission, with zero JIT instructions or
  native-to-JIT calls in the run.
* German and Italian both loaded localized title menus on separate runs.
  The application reported game language 5 for German and 2 for Italian.
* The updated frontend also reached the US 1.02 and Asia 1.01 title menus
  in NativeCPU mode.

Local evidence is under `build/eu-102-test/`.

## EU 1.02 on the AYN Thor (2026-12-03)

An isolated debug APK ran the Android setup's install, version check, code
scan and build steps against the EU base package, its licence, the 1.02
patch and local firmware. The Thor built all seven ARM64 modules on-device
in 5 min 20 s after the scan. The game reached the first mission in NativeCPU
mode with zero JIT instructions and zero native-to-JIT calls.

| Cheat | In-mission result |
|---|---|
| Max money | The record held 9,999,999. |
| Max stats | Zen and Kaede both reached level 99, SP 255, stamina 200, and offence, defence and zankoku 100. |
| Infinite health | A controlled drop from 200 to 10 recovered to 200. |
| One-hit kills | All seven other characters held at 1 HP. One shuriken reduced a guard from 1 to 0 HP. Raising an enemy's HP in the test was reversed by the cheat, and the player's HP stayed at 200. |
| Infinite ninja tools | A board from a one-board fixture could be placed while the cheat kept its stack available. Controlled partial and zero-count decrements were restored in both inventory tables. Turning the cheat off in Settings returned each board count to one. |

Local logs and captures are under `build/eu-102-test/thor/`.

## How to re-run

```
python -I third_party/recomp/tools/v3kdrive.py build/ssd-shim start
python -I third_party/recomp/tools/v3kdrive.py build/ssd-shim run "wait 30000,start,wait 3500,hold:down:250,wait 1200,cross,..." build/baseline/fps.csv
python -I third_party/recomp/tools/v3kdrive.py build/ssd-shim close
```

The window title still says "Soul Sacrifice Delta" (it is the shim's exe).
Screenshots go to `build/baseline/` and are never committed.
