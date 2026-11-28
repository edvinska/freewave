# FREEWAVE 2.3 — ECLIPSE

## What's new

- In **DJ Booth → Auto Session**, choose **Grid Sync · tempo + phase** to match the incoming deck to the outgoing deck's effective BPM and align its estimated beat phase at the start of a crossfade. Classic crossfade remains the default. No automatic changes occur until a session is explicitly started.
- Matching is bounded to the existing ±16% playback-rate range. Missing/invalid BPM grids, an excessive tempo difference or an unusably short incoming segment trigger a classic fade, with the reason shown in the transition plan. The incoming track begins within its first beat; its matched playback rate is retained until a later manual change or reload.
- New live readouts show active tempo, transition style/fallback reason, and crossfade progress. Manual takeover, cancellation, routing protections, and foreground-only automatic sessions remain unchanged.
- This is approximate grid-based assistance, not verified musical phrase detection, real-time key-lock, or guaranteed beatmatching by ear. Playback-rate matching changes pitch. Correct the grids and use your ears. Only permitted decoded/bundled audio is eligible for mixing. No additional tracks, external services, or paid dependencies were added.
- Existing 30 Academy lessons retained; lesson 30 now explains Grid Sync limitations.
- Verification: isolated Chromium `tests/eclipse_smoke.py` with actual bundled MP3s at 393×852 confirmed matched effective BPM, estimated phase agreement, fallback calculation, real output, progress, and manual takeover. `tests/apex_smoke.py` confirmed previous automatic-session behavior. Full regression, live streaming, physical iPhone Safari, and deployed offline behavior are not verified. GitHub deployment is still pending.
- Run locally: `python -m http.server 8000` then open `http://localhost:8000`. For GitHub Pages use the included manual deployment workflow; see below.

---

# FREEWAVE 2.2 — APEX

## APEX release notes

- Auto Session runs in the foreground, alternating decks A/B with equal-power crossfades near natural track endings. Choose the five bundled originals or a prepared VELOCITY set. Fade options: 2, 4, 8, 12 seconds; fades shorten at track ends. The mixer preloads the next track and stops automation if loading fails.
- Start explicitly with all decks stopped, no loops or slip effects, unmuted A/B and master, and default crossfader routing. Existing EQ, channel levels and FX remain as set by the user. No track is started from the home-screen shortcut alone.
- Mix next starts a fade early if the next deck is ready. Take control leaves the current deck positions and crossfader unchanged. Stop session pauses all decks. Manual deck operations and manual crossfader movement release automation; backgrounding stops the automatic session without restarting it on return. Pending loads cannot commit after cancellation.
- Session controls show current and upcoming tracks, track count and transition status. New quick links from the main music home and mixer header.
- Academy lesson 30 teaches automatic sessions and manual takeover.
- This is end-of-track crossfading, **not automatic beatmatching, phrase detection or real-time pitch-preserving key lock**. The five bundled practice tracks are unchanged. Streaming-only content is not mixed.
- Verification: APEX isolated Chromium test with real MP3s at 393×852, including early and natural fades, final track ending, manual takeover, stale-load cancellation and lesson completion. VELOCITY regression and cached audio range tests passed. Full regression, real iPhone, live streaming and deployed storage remain unverified.
- GitHub Pages remains free for the intended public, noncommercial personal project. No server or new paid dependencies. Upload the extracted repository, set Settings > Pages > Source to GitHub Actions, and run Deploy FREEWAVE manually.

---

# FREEWAVE 2.1 — VELOCITY

**Release status:** locally packaged; not deployed. Browser tests of the original-music player, track handoff and previous music UI passed, plus Node tests for byte-range responses. Full regression, live Audius, actual Safari/iPhone and deployed service-worker tests are not verified for this release.

## OMNIA updates

- The five CC0 practice tracks are now first-class songs in the listening app: play, seek, queue, search, like, save to playlists and include in recommendations. They work independently of Audius, with five distinctive local artwork assets. No extra tracks were added in this release.
- From the Home originals section tap **MIX** beside a track, then select A or B in DJ Booth. The handoff validates the bundled ID and does not autoplay. The listening player pauses on navigation. Imported audio remains available via the existing offline-library flow, and streaming-only audio is not passed to the mixer.
- The offline service worker pre-caches the originals and their artwork. Cached MP3 requests support single byte ranges (including suffix and open-ended ranges). Navigation fallback distinguishes the player from the mixer, including handoff URLs. Initial online installation and sufficient storage are required; iOS can evict caches. Actual offline playback on an installed iPhone PWA still needs testing.
- Library JSON backups now retain the original tracks as canonical IDs. Old backups remain readable. Audio binaries and imported local audio are not included in JSON backups.
- Existing four-deck mixer, effects, 28 Academy lessons, rhythm tools, archive and tempo preparation retained; no new paid dependencies.

## Deploy using GitHub Free

Create a public repository, upload the extracted files at the repository root (including hidden `.github` and `.nojekyll`), and commit. Choose **Settings → Pages → Build and deployment → Source: GitHub Actions**. Run **Actions → Deploy FREEWAVE → Run workflow**. The workflow checks syntax and byte-range logic, packages only runtime assets and deploys them to Pages. Alternatively choose **Deploy from a branch → main → / (root)**; do not enable both methods. Open the Pages URL on iPhone Safari and choose Share → Add to Home Screen. The workflow is included but has not been executed on GitHub.

Local checks: `node --check app.js`, `node --check mixer.js`, `node --check sw.js`, `node tests/range_smoke.cjs`, `python tests/omnia_smoke.py`, `python tests/handoff_smoke.py`, `python tests/ui_smoke.py`. Browser tests require Playwright and Chromium. Isolated harnesses use actual bundled MP3 data and simulated API/query routing; live navigation and service-worker installation must be verified on the deployed origin.

---

## Previous release notes and reference

# FREEWAVE v1.9 — TITANIUM

## Current release: TITANIUM

- **Offline Tempo Prep**: select a loaded deck and verified grid BPM, stop all playback, then prepare a version at a target BPM within ±16%. Waveform-similarity overlap-add (20 ms hop, local correlation search, shared stereo alignment) approximates pitch preservation. The 100-second source and 40 MB output limits keep the operation bounded; at most two prepared WAVs per session. Export each WAV to keep it and import it again later. The session crate is not permanent. The original file is unchanged. Verify phrasing, transient quality and grid timing by ear; this is not professional real-time key-lock.
- **Workspace**: open the TITANIUM workspace panel above the decks and choose Full, Compact Mix or Practice. The master and workspace controls stay accessible. The choice persists locally.
- **Keyboard**: enable for the session, choose an available deck and optionally remap six unique single-letter/digit shortcuts. Defaults: P play/pause, C cue, S sync, J/L crossfader steps, X stop all. Typing, focused controls and modified keys are ignored. This does not require or claim MIDI support.
- **Academy**: 28 lessons including tempo preparation and workspace control.
- **Verification**: isolated Chromium TITANIUM smoke test at 393 × 852 passed a 440 Hz test tone at 112% tempo (within 12 Hz), duration and WAV decoding, prepared bundled MP3 loading, keyboard remapping, input guard, playback stop, workspace and both lessons. Real-device iOS, live streaming, full regression and deployed persistence remain unverified.

### Earlier GENESIS release

Open **GENESIS / SCRATCH & FX SCENES** on any deck. Play a bundled or permitted imported track away from its edges, exit regular loops, and drag horizontally on the scratch surface. Each movement plays a short forward or reversed PCM grain at a speed related to the gesture. Release to return to the uninterrupted timeline. Forward/back buttons and arrow keys provide alternative controls. A gesture is capped at 1.8 seconds; the buttons produce short accents. These are granular scratch-style effects, not a continuous vinyl simulator, key-lock, or pitch-independent time stretching. Each stroke may have small gaps or discontinuities. Start at a low device volume. Stop, pause, seek, tempo change, visibility loss and the existing slip-release control end the effect. Scratch processing is foreground-only and applies to decoded local or bundled tracks.

FX scenes: save two rack configurations per deck, recall either, or drag the morph slider between them. The effect parameters interpolate; bypass changes discretely at the midpoint. Gain, channel EQ, filter, routing and transport are not stored in a scene. The settings are stored via localStorage when available, and remain usable in memory otherwise. No paid backend is used. The two new Academy lessons cover scratch gestures and FX scene morphing, bringing the course to 26 lessons.

## Earlier SPECTRUM release

- **Transition Assist:** with both A/B decks playing, default routing, no loops, tempos within 0.5 BPM and the crossfader at an edge, choose a 1/2/4/8/16-bar equal-power blend. Start now or wait for the next estimated 4/8/16-bar grid boundary. This is grid arithmetic, not automatic musical phrase or drop recognition. Both tracks must have sufficient remaining duration. Manual crossfader input, changes to playback/grid/routing, or backgrounding cancel the assist and retain the current fader position. The outgoing track keeps playing; stop it when appropriate.
- **Practice Review:** capture sampled foreground output peak, near-full-scale and heavy-compression fractions, observed playback time, A/B overlap, known-tempo difference and completed assisted blends. The latest summary is saved in localStorage where available and can be exported as JSON. These are approximate observations, not true peak, LUFS or an artistic score.
- **DJ Academy:** 21 exercises including phrase transitions and performance review.
- No new paid services, backend, or account requirements. Four decks and the existing practice crate are retained.

### Verification

`CHROMIUM_PATH=/usr/bin/chromium python tests/quantum_smoke.py` and `tests/infinity_smoke.py` passed using the isolated browser and bundled MP3s. Full regression, storage persistence on a real origin, live streaming and physical iPhone testing remain unverified. Tests use an inline page and mocked storage/fetch, not a live GitHub deployment.

### Deployment

Create a public GitHub repository, upload these files at its root, then Settings → Pages → Deploy from a branch → main / (root). Open the resulting HTTPS URL on iPhone Safari and Add to Home Screen. The workflow validates code and browser tests; it does not create the repository or enable Pages.

---

## Earlier release — Studio Pro

## Studio Pro release

- Dual-deck jog wheels: rotate to seek on release; keyboard arrow keys and ±250 ms buttons provide alternatives. This is a transport control, not scratch synthesis.
- Hold BEND ± for a temporary 2.5% speed change (within the deck's ±16% limit); release/cancel/blur restores the prior speed. Tempo changes pitch.
- A separate 4/8/16/32-beat waveform detail follows the playhead and is clickable to seek. With unknown BPM it uses a nominal 120 BPM scale; set the grid for accurate beat lengths.
- Mix Archive: give the next recording a name; record, preview, rename, export, delete. Recording is post-master-compressor; stop is requested at 20 minutes or 60 MB (a final MediaRecorder chunk may exceed the threshold). Audio is stored locally in IndexedDB when available, with session-only download fallback on storage failure. Export important recordings: browser storage can be evicted. Preview uses a separate audio element and device volume, pauses both decks and stops drums/samples; master mute stops the preview.
- DJ Academy now includes 17 exercises, with precision control and performance review milestones.
- No new services, accounts, subscriptions or build dependencies. Still two decks; true scratching, key lock, sample slicing and four-deck mixing remain future work.

### Verification

`python tests/studio_smoke.py` tests real audio, jog seeking, pitch-bend restore, waveform zoom, record/rename/preview, and IndexedDB persistence and deletion using an intercepted HTTPS origin. The isolated environment blocks that origin, so `FW_INLINE=1 CHROMIUM_PATH=/usr/bin/chromium python tests/studio_smoke.py` exercises real audio and session-only fallback without persistence. See below for earlier release notes. Live provider access and physical iPhone testing are not established.

# FREEWAVE v1.2 — LIVE / Sample & Pattern Studio
A dance-only, mobile-first iPhone PWA. Static HTML/CSS/JavaScript; no build, production dependencies, subscription or server required. Audius provides independent music, not the full Spotify catalog.

## Deploy on GitHub Free
1. Create a public repository named `freewave` and initialize with a README.
2. Extract the ZIP and upload its contents (not the ZIP) to the root of `main`. Include `.nojekyll`.
3. Repository Settings → Pages → Deploy from a branch → main → / (root) → Save.
4. Open the published URL in iPhone Safari → Share → Add to Home Screen (Open as Web App if offered).

## v1.2 — LIVE / Sample & Pattern Studio
- Custom sample kit: replace any of eight pads with authorized audio from Files, maximum 4 MB and 8 seconds per sound. Sounds are decoded into actual Web Audio buffers and shared with matching Beat Machine rows. Preview, restore original and record through the existing master bus. IndexedDB stores original file blobs on-device where available; if storage fails, the kit is session-only. Storage can be evicted by the OS. No samples are uploaded. Use original or properly licensed material.
- Pattern Studio: eight named banks of four-instrument, sixteen-step patterns. Save or recall patterns, then enter an arrangement of 1–16 bar slots (e.g. 1,2,1,3). Enable Chain and start the groove. Playback snapshots saved patterns at startup; editing the banks does not alter the running chain. The editor remains available and the live status identifies the active bar. Stop before switching modes. Each slot is one four-beat bar; repeat slots are allowed. The chain uses the existing clock, swing and recording bus. Polyphony is bounded to 32 sequencer voices, so dense patterns with long samples can cut earlier sounds.
- Academy adds Build a custom kit and Arrange a live rhythm, bringing the total to 15 lessons. The milestones require actual sample import/preview and saving two distinct slots plus starting/stopping a chain.
- Added `tests/live_smoke.py` and updated existing academy assertions and the GitHub validation workflow. The new isolated Chromium test exercises real imported WAV playback, restored original sound, saved bank metadata, multi-bar sequence advancement, stop and both new lessons. Prior mixer and touch/sequence suites also passed locally. IndexedDB restoration across actual reloads, full regression rerun, live streaming and physical iPhone tests remain unverified. Four-deck mixing, pitch-independent tempo, waveform zoom and expanded music crates are not part of this release.

## v1.1 — Touch Lab & Beat Machine
- XY Touch Lab controls the selected deck's two real effects at once: echo/reverb, phaser/tremolo, drive/crush, or stereo balance/flanger. Momentary mode restores prior values on pointer release/cancel; Hold latches. Accessible precision sliders always latch. Reset only affects the selected pair. Existing rack bypass remains authoritative.
- Beat Machine: four instruments (kick, clap, hi-hat, tom), 16 steps per bar, editable House/Techno/Breaks presets, swing, groove level and local pattern/settings storage. Original synthesized samples use the Web Audio clock with short look-ahead scheduling. Audio feeds the existing sampler and master recording bus. Choose manual BPM or match a playing deck's effective BPM and estimated beat phase at startup. This is not continuous synchronization: restart to apply tempo or clock changes, and resync after seeking or changing a deck. Stop both decks, stop samples, page hide and sequencer stop cancel scheduled voices. No cloud service or added dependencies.
- DJ Academy now has 13 interactive lessons including Touch FX Performance and Build a Drum Groove. Exercises verify control actions, not artistic quality.
- New mobile layout tested in isolated Chromium at 393 × 852 CSS pixels. See `tests/performance_smoke.py`; validation workflow includes the new suite. Tests use bundled audio, not live streaming. Real iOS Safari audio behavior, live services, deployment and long-term browser storage are not verified.

## v1.0 — Performance FX & DJ Academy
- Independent real-time Web Audio FX racks on both decks: convolution reverb, soft saturation/drive, amplitude quantization (digital crush), four-stage all-pass phaser, modulated short-delay flanger, rhythmic tremolo, stereo balance and beat echo. Adjust echo interval, feedback and motion cycle; timing follows effective grid BPM (120 BPM fallback when unknown). Motion is tempo-related, not phase-locked to the beat grid. Six presets: Clean, Dub space, Rave gate, Acid sweep, Digital grit and Wide wash. FX bypass leaves channel EQ, filter and fader intact. Effects are for bundled and permitted imported audio, not streaming-only tracks.
- Eight original synthesized one-shot pads (kick, clap, hi-hat, riser, laser, impact, tom, noise sweep), independent sampler volume and signal meter, stop samples, and up to 12 overlapping voices. Samples feed the master recording bus. Samples are generated in-browser and do not require a service, API, or additional download; original sounds may be freely used in your own mixes.
- Live mix feedback: sampled post-compressor peak in dBFS, compression gain reduction, effective BPM difference, completed crossfader transition duration, recording elapsed time and context-aware coaching hints. These are measurements and heuristics, not an objective music-quality score or true-peak/loudness meter.
- Eleven interactive DJ Academy exercises (adds FX essentials, performance sampler and mix dynamics). Existing completed lesson indices remain compatible. Milestones track controls, not musical skill. Deck A/B focus mode, mobile deck shortcuts, and dedicated master mute (also mutes recording) simplify the iPhone interface. Volume adjustments while muted do not unmute; restore explicitly. Stop both decks also stops sampler voices; effect tails may decay normally.
- All seven isolated Chromium suites passed: UI, console, DJ, intelligence, pro, mixer, effects. The new effects suite confirms independently applied graph parameters, BPM-derived echo delay, bypass/reset, real FX tail, sampler signal reaching the master, academy milestones, deck focus, master mute and 393 × 852 layout. No physical iPhone, live API or HTTP deployment verification. iOS may suspend audio, and memory/recording support depends on the device. No claim of professional key lock, separate cue output, stems or hardware support. GitHub Pages deployment remains manual.

## v0.9 — DJ Booth & Academy
- Open **DJ BOOTH + ACADEMY** from Home, Library or Now Playing. The ordinary streaming player pauses before the dedicated mixer opens. The new `mixer.html` is a standalone two-deck interface, with both decks visible side by side on desktop/landscape and stacked in portrait. A fixed crossfader and deck-jump buttons remain available on narrow screens.
- Tap **Load practice pair**, then Play on deck A and B. Five actual original MP3 arrangements are bundled: Lime Signal (124 BPM), Violet Circuit (128 BPM), Afterglow (132 BPM), Neon Current (126 BPM), Peak Pressure (142 BPM), each 48 bars (~1:21–1:33). They are synthesized from scratch, not commercial recordings. Free to practice, remix and share (CC0; see `practice/README.md`). The service worker includes these small audio files in the offline shell, once installation succeeds. The generator is optional; numpy/ffmpeg are not needed to run the app.
- Each deck has independent sample-buffer transport, waveform seek, cue/8 saved hot cues, quantize, editable beat grid, BPM estimate or tap tempo, ±16% playback rate, 25 ms nudges, beat loops (1–32), trim, 3-band EQ, high-/low-pass filter, channel level and half-beat echo. Looping uses Web Audio buffer loop boundaries rather than JS timing. Tempo changes also change pitch; no key-lock/time-stretch algorithm. Sync matches effective tempo and seeks to the reference's estimated grid phase; it is not guaranteed sample-perfect or downbeat-aware. Correct tempo and phase by ear, particularly on imported tracks. Cue and grid metadata persist locally per track.
- Master section: equal-power crossfader, individual and master RMS meters, master level, safety compressor and optional browser MediaRecorder mix recording. Save a recording before leaving; it is not automatically persisted. Recording format/support depends on Safari/Chromium. The compressor reduces overload risk, but is not a calibrated true-peak limiter. Hardware volume/output remain iOS controlled. No separate headphone cue or external DJ controller integration.
- Import permitted files directly (session-only) or use Refresh offline library to read the main app's existing IndexedDB locker. Files are limited to 40 MB and decoded tracks to 10 minutes to reduce mobile memory pressure; large files can still strain iOS memory. Existing local metadata can seed the mixer grid. Streaming and radio are intentionally excluded from DJ mixing because authorization, decoding and CORS are not guaranteed. External free music discovery links are included; verify each track's license, attribution and permission to share a mix. Do not assume a free stream is a free remix license.
- **DJ Academy** includes eight exercises: decks, beat counting, tempo/phase sync, channel EQ, first transition, hot cues/loops, set building, recording/review. Start an exercise and follow its steps; milestone detection checks actual control events, then enables completion. Progress persists locally. It is not an automatic mix-quality judge or certification. Recording exercise requires a browser with recording support.
- `tests/mixer_smoke.py` verifies actual included MP3 decoding, two independent deck meters, sync, crossfader, cue save, beat loop toggling, EQ/filter, recording creation, first academy completion and no portrait horizontal overflow. The test injects actual bundled bytes into an isolated Chromium page (network navigation is restricted in this environment); it does not verify HTTP deployment, real iPhone audio behavior, service worker caching or persistence across physical reloads. Advanced mixer is intended for foreground use; iOS may interrupt or suspend audio.

## v0.8 — Pro Control
- Open Now Playing → Pro Control, or DJ Studio → Pro Control. Eight color-coded hot cue pads are saved per local track in browser storage. Tap an empty pad to save, tap a filled pad to seek, or use Delete mode to remove one. Optional snap rounds to the nearest estimated or manually entered beat. Cues do not start playback if paused.
- Editable regular pulse grid: BPM (60–220) and anchor time in seconds, plus an Anchor at playhead shortcut. Reanalyze earlier files via Analyze pulse grid. The automatic phase is the strongest folded onset phase for the selected autocorrelation lag; this is a regular beat estimate, not downbeat/variable-tempo detection. Verify by ear. The canvas displays eight beats around the current playhead and nearby cue marks.
- Beat loops: 1, 2, 4, 8, 16 or 32 beats. Starts at the preceding grid line and validates available audio; exits via Exit loop or the main A–B control. Foreground timer plus media timeupdate give best-effort repetition. It is not sample-accurate and short loops may stutter; background timers are throttled.
- Optional Tempo Match applies incoming playback rate = outgoing effective BPM / incoming native BPM for eligible local crossfades, limited to 0.92–1.08×. It uses manually entered tempo or analysis. If no valid estimate or rate is available, it performs the standard fade. No beat-phase alignment; pitch preservation is browser-dependent. The incoming deck keeps the effective matched rate until manual speed selection or a regular track change. Liking the track no longer resets speed. The option is off on startup and on backgrounding. It does not affect streaming audio.
- Cue banks and grid overrides are stored locally and removed when an imported file is deleted. Existing streaming-only library backups do not include these settings. Keep your original audio files; local browser data can be cleared or evicted.
- All five isolated Chromium suites passed: UI, Console, DJ, Intelligence and Pro Control. Pro tests used generated PCM with a 120 BPM rhythm and a manual 125 BPM second-deck grid; tested estimate, edit, snap, cue persistence in localStorage, recall/delete, four-beat looping, actual matched crossfade and rate retention including after liking. API metadata is simulated. The actual HTTP/IndexedDB reload test was attempted again but Chromium returned ERR_BLOCKED_BY_ADMINISTRATOR. No live stream or iPhone hardware verification.

## v0.7 — Mix Intelligence
- DJ Studio now estimates musical key from up to 48 windowed FFT spectra, pitch-class energy and major/minor tonal profiles. Ambiguous estimates are withheld. Displays musical key and Camelot notation; override with a verified key using Set musical key. Previously analyzed tracks can update their key analysis. Keys may be wrong for complex, changing, atonal or heavily percussive recordings; the score is a heuristic, not a calibrated probability.
- Library → Offline locker → Mix Intelligence: analyze up to ten local tracks at a time; preview a session ordered by same/relative/adjacent Camelot keys and tempo proximity; play or save to a playlist. The heuristic is greedy, not a globally optimized mix. Unanalyzed or unknown metadata is not fabricated.
- DJ Studio → Toggle automatic crossfade: while a local track is playing, activate Sound Lab and opt in to automatic equal-power transitions to the next local queue item. The scheduler attempts one fade per track near its end, using the chosen 2–12 second duration. Skips, loops, repeat-one, unsupported playback, backgrounding and interruptions are handled conservatively. Auto Mix is off by default and does not persist between launches; backgrounding disables it. Timing is best effort and depends on browser scheduling. This is not automatic beatmatching or pitch synchronization. Streaming/radio remain unprocessed.
- `tests/intelligence_smoke.py` uses generated PCM to test a C-major estimate (8B), abstention on a single tone, manual key selection, compatibility ordering, saving a harmonic playlist and actual automatic two-deck playback. All four isolated Chromium suites (UI, console, DJ, intelligence) passed in this release; provider metadata is simulated, no physical iPhone or live streaming test was performed. The separate persistent IndexedDB reload test is still unverified here.

## v0.6 — DJ Studio
- DJ Studio is available in Now Playing, Settings, Library and local track menus. Analyze imported audio to draw a true 192-bin peak waveform, seek on that waveform, and estimate tempo from rhythmic onset autocorrelation (70–180 BPM). Weak estimates are withheld; tempo may be half/double time. Analysis is limited to files of 40 MB and decoded duration up to 15 minutes. Analysis can briefly consume CPU/memory; results are cached locally for up to 100 tracks.
- Local dual-deck manual crossfade: play a local track, queue a different local file next, open DJ Studio, choose 2–12 seconds, and tap Mix next local track. Sound Lab routes both decks into a shared EQ/headroom/compressor chain. On completion the incoming deck becomes the main player without restarting it, and the queue/history are updated. Cancel, seek, pause, track switch or backgrounding cancels an active transition. No auto beatmatching, automatic crossfade or streaming audio processing. Test with sufficient time remaining on both tracks.
- Tempo Sessions in Offline Locker: preview and play analyzed local tracks ordered by ascending, descending or nearest estimated tempo; selecting a session turns shuffle off to preserve the sequence. No claim of measured musical energy or harmonic compatibility.
- `tests/dj_smoke.py` checks real generated 120 BPM PCM analysis, waveform seeking, cancelling and completing a two-deck transition, and queue integrity in isolated Chromium. Existing UI and console smoke tests also passed. No physical iPhone or external audio playback verification.

## v0.5 — Precision Edition
- Precision console: 10-second seek buttons, buffered-range indicator, A–B markers (tap A, seek to B, tap B, then tap again to clear), artwork swipe to change tracks, and persistent 0.5×–2× playback speed (browser-dependent). Live radio disables seeking and speed. A–B looping is approximate and can be delayed by background scheduling; not sample-accurate.
- Queue studio: view now playing, reorder in both directions, undo the most recent queue edit, shuffle the actual upcoming order, save the queue as a playlist. Turning shuffle off stops further automatic shuffling; the visible queue retains its current order. Play Next stays at the front.
- Sound Lab: opt-in five-band Web Audio equalizer, six presets, ±9 dB custom control, live spectrum, headroom gain and compressor on user-imported local files only. Streaming and radio use a separate unprocessed audio element, avoiding cross-origin Web Audio silence. iOS may suspend Web Audio in background; use normal streaming or reload for unprocessed local playback. Hardware volume and output are controlled by iOS. No claim of crossfade or beatmatching.
- `tests/console_smoke.py`: isolated Chromium with generated local WAV and simulated catalog metadata. Checks actual local playback, seek, loop marker state, playback rate, queue reorder/undo, EQ state and routing back to the unprocessed streaming player. No music service streaming is tested.

## v0.4 changes
- Offline locker: import user-owned audio from Files; store blobs in IndexedDB and recreate object URLs after launch. If storage fails, the imported file is session-only. Delete files from track menus. Local likes, playlists and playback restoration are supported while the files remain stored. JSON backup includes only streaming metadata, not audio files or local references.
- BPM-based discovery with four tempo ranges, using provider metadata only; fresh-to-you recommendations and similar-genre track radio.
- Playback speed selector (not available for live radio), safer restoration, sleep timer checks on foregrounding, and less frequent statistics writes.
- GitHub Actions syntax/manifest validation; enable Pages from main/root as above. No paid infrastructure.
- `tests/offline_smoke.py` is a real local WAV/IndexedDB reload test for normal development environments. It was blocked here by browser HTTP navigation restrictions, not an asserted pass. The isolated UI smoke test now also checks tempo filtering with simulated metadata.

## v0.3 changes
- Live dance radio, favorite stations and one-tap radio access. The Trip (progressive house/trance), Beat Blender (house/breakbeats), and cliqhop IDM (intelligent dance music), with personal-use opt-in and station source links.
- Live mode disables seeking, shuffle and repeat; previous/next change stations. Resume previous on-demand music from the radio sheet (then tap Play).
- Rediscover liked/recent tracks; listen-time and recent genre statistics calculated from local player events.
- Optional BPM and musical-key metadata display only if supplied by Audius.
- Cached search fallback, improved autoplay when manually skipping past the last queued track, guarded playback promises and position restoration.
- Updated offline app shell and mobile station cards.

## Music, terms and privacy
Audius: https://docs.audius.co/api/ — search, trending and stream endpoints. Anonymous reads are attempted; an optional public key can be entered in Settings. Do not enter private secrets. Eligibility and rate limits depend on the provider. User-imported audio is stored in IndexedDB, subject to device quota and eviction. Keep original files. No third-party audio is rehosted or cached. Radio links are explicitly for individual personal listening: https://somafm.com/thetrip/directstreamlinks.html , https://somafm.com/beatblender/directstreamlinks.html , https://somafm.com/cliqhop/directstreamlinks.html . Do not use for public playback or rebroadcast. Direct server addresses may change; consult station source links. Radio is optional. Preferences and library stay in browser storage. Library JSON export/import merges likes/history/preferences and adds playlists; no credentials exported.

## Tests
- `node --check app.js` and `node --check sw.js`.
- Optional isolated UI smoke test: `pip install playwright`, `playwright install chromium`, `python tests/ui_smoke.py` (or set CHROMIUM_PATH to an installed Chromium executable). Test uses simulated API metadata only, not production mock music. It checks home rendering, radio favorite, library insights and search at a 393 × 852 viewport. It does not verify actual streaming, service worker deployment or physical iOS.
- For real local development, run `python -m http.server 8000`, then open `http://localhost:8000` in a browser. Test playback and PWA installation after GitHub Pages deployment.

## Limitations
Live API/audio and HTTP navigation could not be tested in the build environment. Isolated UI smoke test passed. Physical iPhone testing remains essential, especially lock-screen auto-advance, background timers and Bluetooth. Local timed automatic crossfades, BPM/key estimates and bounded tempo matching are implemented. Beat-phase synchronization, sample-accurate loops, variable tempo grids and cloud sync are not implemented. Sound Lab is local-only and requires device testing. The IndexedDB and local playback integration test is included but HTTP navigation was blocked by the environment; offline persistence is not yet verified. Metadata cache does not provide offline streaming; only successfully saved user-owned files can play offline. GitHub Pages must be enabled manually; this package is not deployed. The personal radio sources are not licensed for public or commercial broadcasting.

## v1.4 — INFINITY

- Open DJ Booth and choose **Enable four decks** to add C and D without changing the default two-deck layout. All four use the same real audio engine, independent EQ, effects, loops, hot cues and jog controls. Load songs from the practice crate or permitted local files.
- Each deck has a Routing panel: Left, Right or Thru (independent of the crossfader), mute, sync reference and eject. Default A/C left and B/D right. The master compressor, recording bus and stop-all control cover all four decks. The existing tempo/transition coach still compares A and B only.
- The decoded deck audio budget is 128 MiB, checked after decoding; this does not cap all application memory or prevent transient allocations. Eject unused tracks and use short files on iPhone. Four-deck performance has not been verified on real iOS hardware.
- Slice Lab copies a selected 0.03–8 second segment of a loaded track into a sampler pad as a new PCM WAV, with short edge fades. Preview, then confirm replacement of the chosen pad. The original audio is not changed. The custom sample storage path is reused, including its session-only fallback if browser storage fails. Use only permitted audio.
- The Academy adds four-deck layering and sample slicing (19 lessons total).
- Verification for this release: JavaScript syntax and isolated Chromium four-deck/slicing and original two-deck tests passed using real bundled audio. The effects regression timed out twice; the full regression suite, persistent slice restoration, live API streaming and physical iPhone testing are not verified. The new test is included in GitHub Actions. GitHub Pages deployment is not performed by this package.

## v1.6 SPECTRUM
- Open **Energy map** in DJ Booth, select a loaded deck, then analyze before playback. Relative RMS is sampled across four-beat windows when a valid grid is present, otherwise two-second windows. Sustained rises/dips (at least 3 dB and meaningful relative level difference) are separated by at least three windows. The eight strongest candidate changes are shown chronologically.
- Choose a candidate and seek while paused, then listen and save to one of eight hot cues. Existing cues require confirmation to overwrite. Changing a track or grid invalidates the analysis. Energy is normalized to the loudest analyzed window; not LUFS, phrase/drop detection, beat-phase verification or a musical-quality score. Analysis uses decoded local audio only, never sends audio to a server, and can briefly occupy the browser main thread on longer tracks.
- Two additional original CC0 practice arrangements: Neon Current (126 BPM, intended C minor), Peak Pressure (142 BPM, intended E minor). Bundled MP3s are included in the updated offline shell.
- Academy lesson 22: Read an energy map.
- New browser smoke test: `python tests/spectrum_smoke.py` (with Playwright installed). Existing Academy count assertions updated.
- Key-lock/time stretching, true scratching, stem separation, physical iPhone, live streaming, browser storage persistence and live deployment are not verified or not implemented; see earlier limitations.


## v1.7 PHANTOM — Slip performance

Open the **PHANTOM / SLIP PERFORMANCE** panel on any deck (A–D). Load an authorized local or bundled track, confirm its beat grid, start playback, and exit any regular beat loop. Choose a ¼, ½, 1, 2 or 4 beat roll; it repeats for one four-beat bar, then resumes from the position the uninterrupted track would have reached. Release early using **RELEASE / SLIP RETURN**. Choose a one- or two-beat reverse accent after sufficient audio has played. Reverse uses a short reversed PCM copy, leaving the source untouched. The white waveform playhead shows the audible fragment and the orange line shows the advancing slip timeline.

Effects use Web Audio and work on decoded mixer audio, not streaming-only tracks. They are bounded one-shot effects, not a vinyl scratch simulation, continuous time stretching or key lock. The original timeline is preserved on effect release; a deliberate seek, pause, tempo adjustment, backgrounding or stop ends the effect. The transition assistant cannot run simultaneously with a slip effect. Browser scheduling can introduce small timing discontinuities; verify with headphones at low volume.

DJ Academy lessons 23 and 24 teach slip rolls and reverse accents. Progress is preserved across upgrades.

Verification: `CHROMIUM_PATH=/usr/bin/chromium python tests/phantom_smoke.py` and `python tests/spectrum_smoke.py` (set CHROMIUM_PATH if using system Chromium). Both passed in isolated Chromium with the bundled MP3s and generated PCM. The new suite checks reverse sample order, audible deck signals, loop length, advancing slip timeline, return-position accuracy, stop/seek cleanup, Academy milestones and mobile width. Full regression suite, physical iPhone Safari, deployed persistent storage, and live provider streaming are not verified for this release. No paid infrastructure was added.


## v1.8 verification

Run `python tests/genesis_smoke.py` and `python tests/phantom_smoke.py` with Playwright Chromium; set `CHROMIUM_PATH` for a system browser. Tests use bundled MP3s, isolated Chromium and emulated localStorage. Physical iPhone Safari, live streaming, full regression suite, real browser storage persistence and deployment are not verified.


## 2.1 VELOCITY

- Set planner: ascending/descending BPM or greedy harmonic ordering across the current permitted crate. Missing BPM stays at the end. Uses saved BPM grid corrections, known key labels and a transparent heuristic, not audio structure analysis. Explicit load into stopped decks only. Export metadata as JSON (not audio).
- MIDI Learn: optional single input on HTTPS browsers exposing Web MIDI. Select an action and move an absolute 7-bit CC or press a note-on button. Mappings stored locally per device identifier, no SysEx. Soft takeover prevents immediate jumps; manual or programmatic parameter changes release pickup. Disconnect clears active mappings from memory. Native MIDI hardware support is not expected in Safari on iPhone; touch and keyboard remain usable. No jog wheel protocol, relative encoders, LED feedback, or hardware certification.
- 29 Academy lessons; new set preparation exercise. Existing audio and practice tracks unchanged.
- Test: `python tests/velocity_smoke.py` uses simulated MIDI input and real decoded bundled audio. Hardware and physical iPhone are not verified.
- GitHub Pages workflow unchanged; repository access is still required before deployment.
