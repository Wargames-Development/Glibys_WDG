## Gliby's Voice Chat (1.7.10)
#### Gliby's Voice Chat is a Minecraft Forge modification that provides distance based voice chat in-game.
This the original source code for Gliby's Voice Chat.

### WDG controls fix — 0.6.3b

Open **Options → Controls → Gliby's Voice Chat**, or select **Gliby's Voice Chat Mod**
in WGQOL's keybind browser. Both controls are ordinary Forge key bindings:

- **Speak (Push / Toggle to Talk)** — defaults to **V**.
- **Open Voice Chat Options** — defaults to **Period (.)**.

Both can be rebound to keyboard keys or mouse buttons, or unbound. WGQOL can also
supply its portable keys, combinations and profiles through Minecraft's input
path; Gliby's does not require WGQOL to be installed. The voice options screen
still selects push-to-talk versus toggle-to-talk.

Existing `options.txt` bindings named `Speak` and `Gliby's Options Menu` are read
when registering the renamed controls. A saved new binding takes priority,
including an unbound value. Reset keeps the original V/Period defaults. Minecraft
saves subsequent changes normally. The setup wizard displays the current binding.
The packet protocol remains unchanged. Runtime and mod-list versions now follow
the full WDG build version (current release: 0.6.5b).

Local checks:

```sh
python3 scripts/test-keybindings.py
JAVA_HOME=/path/to/java8 bash gradlew build
```

The headless regression checks exercise the real key manager, tick handler and
saved-binding migration with Minecraft/FML boundary stubs. They do not simulate
LWJGL hardware, audio capture or WGQOL's transformer. In-game verification remains
required: find both controls in vanilla Controls and WGQOL; rebind, unbind, reset
and restart; test keyboard/mouse push-to-talk, toggle-to-talk and the options key;
then test WGQOL combinations/profile switching. Also check release when chat opens,
focus is lost or a world disconnects, and speaking in inventory/vehicle screens.

### Performance concern

The report about TPS issues in another version is not proof of a problem in this
1.7.10 fork. Source inspection shows potential overhead: the idle stream queue
waits for only 1 ms, the stream updater waits for 12 ms, and forwarding active voice
samples scans recipient lists. The workers wait on their Runnable objects while
the manager notifies the Thread objects, so those notifications do not wake the
waiters. These are candidates for a separate measured performance change.

This controls patch does not change the server voice workers. Confirming a TPS
impact requires comparable server profiles with voice idle, voice actively used,
and the mod absent, while keeping player count and workload comparable. No server
profile or evidence of actual player usage was available for this review.
