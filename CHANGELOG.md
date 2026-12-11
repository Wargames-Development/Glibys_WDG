## 0.6.5b — version metadata fix

- Generate the Forge annotation, runtime version and mcmod.info version from the same build version, including the X counter.
- Preserve optional-client negotiation and existing packet formats.

## 0.6.4b — optional clients

- Allow clients without Gliby's to pass Forge mod negotiation when the server has it installed.
- Java 8 production build checked; live joining without the mod remains to be tested.

## 0.6.3b — controls compatibility fix

- Give Speak and Open Voice Chat Options unique translation keys and a dedicated
  Gliby's Voice Chat category, allowing WGQOL to identify their owner.
- Preserve saved legacy bindings and factory reset defaults.
- Read assigned key names in the setup wizard, including mouse buttons.
- Route key state through Minecraft for WGQOL input compatibility, handle mouse
  events, and poll once at client tick end rather than both player tick phases.
- Release push-to-talk when leaving gameplay/focus or entering text screens;
  preserve the existing supported inventory/vehicle screens.
- Check the current microphone selection rather than caching availability at startup.
- Keep the network protocol/runtime version unchanged. This is a patch to existing
  controls behavior; the build counter advances separately during packaging.

Java 8 compilation and headless key-manager/migration checks pass. Live client,
WGQOL combinations/profiles, audio and multiplayer verification remain pending.
