# CLAUDE.md

utakata: a static-recompilation PC port of Shinobido 2: Revenge of Zen (PS Vita,
PCSE00015). Start with `README.md` and `docs/03-plan.md` to find the current
phase. Sibling project: ss-delta (Soul Sacrifice Delta), whose recompiler,
Vita3K fork and tools this project shares (D4); its `CLAUDE.md` and docs
hold most of the know-how. `CLAUDE.local.md` (not committed) imports the
owner's machine-specific notes, kept in a private repo.

## Hard rules

- Never commit anything derived from the dump or the firmware: pkgs,
  extracted or decrypted files, ELFs, licences (`work.bin`, `.rif`, zRIFs),
  generated C++, screenshots, logs, PUPs. Check `git status` before every
  commit. Hashes, addresses and notes are fine. The one exception (D12):
  the README's screenshots in `docs/assets/screenshots/`, added only on the
  owner's request.
- Never commit anything local either (D6): no absolute paths, host names,
  user or machine names, tokens. Those go in the private notes. Use
  repo-relative paths, or `<ss-delta>` for the sibling checkout.
- Treat `rom/` as read-only. Write to `extracted/`, `generated/` or `build/`.
- Never change anything in the ss-delta checkout from this project without
  the owner's OK.
- Mark unverified claims in docs as **hypothesis**. Promote them only after
  checking against the binary or Vita3K.
- Vita3K is the reference. When behaviour differs, compare against it
  before guessing.
- Run Python that reads game data with `python -I` and pass paths as
  arguments. (`recomp/recompile.py` needs its own directory on the path, so
  it runs without `-I`.)

## Environment

- Developed on Windows 11. PowerShell for Windows-native commands; Bash (Git Bash)
  is also available.
- Submodules: `third_party/vita3k` (the fork, branch `games`: the
  integration branch all sibling game repos track) and `third_party/recomp`
  (vita-recomp-kit, the shared toolchain, `main`). Shared `game-frontend::Profile`
  capabilities default to **opt-out** (guarded by the `profile_parity` CTest)
  so sibling games inherit them automatically on submodule update. Their URLs
  in `.gitmodules` are relative (`../vita3k`), so they resolve next to
  wherever this repo was cloned from. After `git submodule update --init`,
  the fork's own submodules need `git submodule update --init --recursive`
  inside it. Commit and push inside a submodule first, then commit the new
  pointer here. The fork's `upstream` remote is Vita3K on GitHub.
- Cross-project audit & releases (`fleet-audit.py`):
  * Run `python -I third_party/recomp/tools/fleet-audit.py status` (local
    sibling checkouts) or `--github` (queries `vita-recomps` via `gh api`) to
    see lagging shared commits across `ss-delta`, `utakata`, and `re-nova` and
    inspect the `Profile` capability matrix.
  * Before tagging `v*`, run `python -I third_party/recomp/tools/fleet-audit.py
    pre-release --project . --fetch --fail-if-behind` (add `--markdown` to
    draft the shared `CHANGELOG.md` / release notes section).
  * `.github/workflows/release.yml` calls the shared reusable workflow
    `vita-recomps/vita-recomp-kit/.github/workflows/release-reusable.yml@main`.
  * Rolling sync PRs (`sync/vita3k`, `sync/recomp`) are opened automatically
    when shared branches advance. Merge open sync PRs before releasing, and
    close any redundant auto-opened sync PR on the active repo after pinning
    the submodule directly on `main`.
  * Prefix shared submodule commit subjects by layer (`game-frontend:`,
    `Vulkan:`, `install:`, `setup:`, `tools:`) and game-specific commits by
    game (`utakata:`/`shinobido2:`, `ss-delta:`, `re-nova:`) so
    `fleet-audit.py` filters shared vs. game-specific changes accurately.
  * Label cross-project issues `shared` for triage on the shared GitHub
    Project board.
- Games-only build: append `--games-only --target shinobido2` to the build
  command below for `build/vita3k-games` without Qt. Verify local fixtures
  and saves before relying on any historical test path below. The pinned
  driver derives its pipe from the executable path and guards overlapping
  launches. Check for active sessions first.
- Full Qt build: `python -I third_party/recomp/tools/build-vita3k.py` (from the
  repo root; finds MSVC with vswhere and Qt in `C:\Qt`) →
  `build/vita3k/bin/RelWithDebInfo/` with `shinobido2.exe`, `ss-delta.exe`
  and `Vita3K.exe`. A full build takes ~10 min; `--target shinobido2` for
  the exe alone.
- Install and package: `python -I third_party/recomp/tools/install-game.py
  --firmware <PUPs> --install <game pkg> --license <work.bin> --install
  <patch pkg> --install <DLC pkg> --license <its work.bin> [--name N]`
  → `dist/<name>/` with its own `fs/` (reads `game.json`).
- Running: `python -I third_party/recomp/tools/v3kdrive.py dist/<name>
  start|run|close`. In `build/vita3k/bin/...`, which holds every game's
  exe, add `--exe shinobido2.exe`. `shinobido2.exe` reads `shinobido2.ini`
  next to it and logs to `shinobido2/vita3k.log`; `--dump-elfs 45` writes
  to `shinobido2/elfdumps/PCSE00015/`.
- Upstream Vita3K for comparison: a portable copy in `extracted/vita3k/`
  (`pref-path` = `fs/`), driven with `v3kdrive.py extracted/vita3k launch
  PCSE00015 OpenGL|Vulkan`; its input is posted keys, and the sticks did
  not move the player. Installing a pkg there: `Vita3K.exe --pkg <pkg>
  --zrif <zRIF>`, the zRIF from `python -I third_party/recomp/tools/mkzrif.py
  third_party/vita3k/external/psvpfstools/libzrif/src/keyflate.c <work.bin>`.
  Keep zRIFs out of the repo.
- To reach gameplay: `python -I tools/to-mission.py dist/<name>` (after
  `v3kdrive.py dist/<name> start`) goes boot → Continue → slot 1 → hub →
  first mission's field, waiting for each screen (references in
  `build/screens/`, made with `--capture <screen> <png>`). It needs a hub
  save in slot 1. The title plays an attract movie if left alone.
- Native code: `python third_party/recomp/recomp/recompile.py
  extracted/elf/<m>.elf generated/<m>`, then `python -I
  third_party/recomp/tools/build-recomp.py --jobs 6` → `build/recomp/
  ssd_aot_<m>.dll`; copy them next to `shinobido2.exe`. Counters:
  `SSD_AOT_COUNT=1 SSD_AOT_STATS=<file>`; differential check
  `SSD_AOT_DIFF=2000` (denser intervals slow the game and disturb it).
  Firmware modules: recompile them from `extracted/elf/firmware/<m>.elf`
  into `generated/fw_<m>` (the runtime finds modules by that file name; a
  dump's `0x...-0x..._<m>.elf` name breaks it). The whole flow, no JIT:
  `install-game.py --no-jit ...` (game.json lists the modules); the exe
  without dynarmic is `build-vita3k.py --no-jit` → `build/vita3k-nojit`.
  `dist/utakata-p4/` is such an install (with the hub save, volume 0).
  `tools/untranslatable.py` lists what the recompiler can't translate,
  `tools/xref.py` explores the ELF (disassembly with names, callers,
  strings).
- Long runs: log memory with `powershell -NoProfile -File
  tools/memwatch.ps1 -Out <csv> [-Minutes 30]` alongside (check available memory first). Don't overlap long runs with builds of
  generated code (6 jobs ≈ 3 GB). `tools/sfx-soak.py <dist> <cycles>`
  measures sound effects over mission restarts.
- Stopping a background shell that runs a `v3kdrive.py` loop leaves its
  `sh.exe` and `python.exe` children running, and they keep pressing
  buttons ("phantom input", 2026-10-13). Kill the children by PID
  (`Get-CimInstance Win32_Process`), and check none are left before
  driving the game by hand. The front end also merges real gamepads and
  the keyboard with the input pipe.
- Main menu: the cursor wraps, cross confirms, circle backs out. Taps under
  250 ms can be missed; use `hold:down:250`. System dialogs (Load, Save) are
  Vita3K overlays: `frame:` doesn't capture them, `shot:` does.
- The target is **1.02** (D3), merged into `ux0/app/PCSE00015`.
  `python -I third_party/recomp/tools/fetch-update.py PCSE00015 <dir>`
  fetches the update.
- Shared tools are in the `third_party/recomp` submodule (D4); fix them
  there, not in copies. Its `imix.py` reads the segment offset and exidx
  from the ELF (1.02: `0x1000`, `0x813dfc14`).
- 1.02's logos run longer than 1.00's: wait about 40 s before the first
  `start` on the title.
- In Bash heredocs and `python -c`, backslashes get mangled. Use the Write
  tool for scripts, or `chr(92)`.
- Relinking `shinobido2.exe` incrementally fails with LNK1201 once its PDB
  nears 1 GB (every second link): delete `shinobido2.pdb` and `.ilk` in
  `build/vita3k-games/bin/RelWithDebInfo/` before building.
- `tools/to-mission.py` matches English screens; with `[game] language`
  set to French or Spanish, drive with `v3kdrive.py` steps and screenshots.
- Android (Phase 11, ss-delta's 09-android has the rest): `libshinobido2.so`
  is built in WSL with the NDK (`cmake --build <android build> --target
  shinobido2`, then `llvm-strip --strip-debug` into `build/android/jniLibs/
  arm64-v8a/` with libadrenotools' hook libraries); the APK on Windows with
  `third_party/vita3k/android/gradlew.bat -p third_party/vita3k/vita3k/
  game-frontend/android assembleDebug "-Pgame=shinobido2" ...` (from
  PowerShell, quote every `-P...=...`: unquoted, cmd splits them at the
  dots), adding `-PbuildToolsDir=` (kit `android-build-tools.py`) for the
  setup on the device. Test packages (`-PapplicationId=...devtest`) keep
  the real one untouched. Files pushed over adb into `Download/` need a
  media scan before Android's file picker lists them. The kit's
  `setup.py --android` stops adb's server at the end: reconnect wireless
  adb afterwards. `uiautomator dump` fails on the Thor; tap by screenshot.
  The device's sound can't be recorded over adb: `adb shell setprop
  debug.vitarecomps.audio_levels 1` before the game starts logs each
  sound port's loudness every second to `vita3k.log`
  (`VITA3K_AUDIO_LEVELS=1` does the same on PCs). The PC's debug
  environment (`SSD_AOT_DIFF`, `SSD_AOT_STATS`, ...) goes in
  `debug.vitarecomps.env` (`adb shell setprop`, 91 characters at most)
  or in `debug-env.txt` in the app's files folder, `NAME=value` pairs;
  delete it afterwards. The kit's comparison tests run on the device as
  ss-delta's 09-android describes (`recomp_tests` per module, built with
  the NDK, under `guarded-test.sh`).
- Guest memory the front end reads and writes (the record at `0x8153b530`,
  the player, the camera matrix, the opening scene) is in 01-research,
  "ss-delta's 0.4.0 features"; `memdump:`/`memwrite:` only in test folders.

## Keep docs current

- When a phase task completes, tick it in `docs/03-plan.md`.
- Record irreversible choices in `docs/decisions.md`.
- Put new binary facts in `docs/01-research.md`, baseline changes in
  `docs/02-baseline.md`.
