package net.gliby.voicechat.client.keybindings;

import java.util.ArrayList;
import java.util.List;

import net.gliby.voicechat.client.VoiceChatClient;
import net.minecraft.client.settings.KeyBinding;
import net.minecraft.client.settings.GameSettings;
import net.minecraft.client.Minecraft;
import java.io.File;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.util.Collections;

import org.lwjgl.input.Keyboard;

import cpw.mods.fml.client.registry.ClientRegistry;
import cpw.mods.fml.common.FMLCommonHandler;
import cpw.mods.fml.common.eventhandler.SubscribeEvent;
import cpw.mods.fml.common.gameevent.InputEvent.KeyInputEvent;
import cpw.mods.fml.common.gameevent.InputEvent.MouseInputEvent;
import cpw.mods.fml.relauncher.Side;
import cpw.mods.fml.relauncher.SideOnly;

@SideOnly(Side.CLIENT)
public class KeyManager {

	private final VoiceChatClient voiceChat;
	@SideOnly(Side.CLIENT)
	private final List<KeyEvent> keyEvents = new ArrayList<KeyEvent>();

	protected boolean[] keyDown;

	public KeyManager(VoiceChatClient voiceChat) {
		this.voiceChat = voiceChat;
	}

	@SideOnly(Side.CLIENT)
	public List<KeyEvent> getKeyEvents() {
		return keyEvents;
	}

	public String getKeyName(EnumBinding binding) {
		for (int i = 0; i < keyEvents.size(); i++) {
			final KeyEvent event = keyEvents.get(i);
			if (event.keyBind == binding) { return GameSettings.getKeyDisplayString(event.forgeKeyBinding.getKeyCode()); }
		}
		return null;
	}

	public void init() {
		if (!keyEvents.isEmpty()) return;
		keyEvents.add(new KeySpeakEvent(voiceChat, EnumBinding.SPEAK, Keyboard.KEY_V, false));
		keyEvents.add(new KeyOpenOptionsEvent(voiceChat, EnumBinding.OPEN_GUI_OPTIONS, Keyboard.KEY_PERIOD, false));
		registerKeyBindings();
		FMLCommonHandler.instance().bus().register(this);
	}

	@SubscribeEvent
	public void keyEvent(KeyInputEvent event) {
		pollKeys();
	}

	@SubscribeEvent
	public void mouseEvent(MouseInputEvent event) {
		pollKeys();
	}

	public void pollKeys() {
		final Minecraft mc = Minecraft.getMinecraft();
		for (int i = 0; i < keyEvents.size(); i++) {
			final KeyEvent keyEvent = keyEvents.get(i);
			final KeyBinding keyBinding = keyEvents.get(i).forgeKeyBinding;
			// Use Minecraft's input path so WGQOL can resolve portable keys/chords.
			final boolean state = mc.theWorld != null && mc.thePlayer != null
					&& (mc.currentScreen == null ? mc.inGameHasFocus
                            : keyEvent.keyBind == EnumBinding.SPEAK && KeySpeakEvent.allowsScreen(mc.currentScreen))
                    && GameSettings.isKeyDown(keyBinding);
			final boolean tickEnd = true;
			if (state != keyDown[i] || (state && keyEvent.repeating)) {
				if (state) {
					keyEvent.keyDown(keyBinding, tickEnd, state != keyDown[i]);
				} else {
					keyEvent.keyUp(keyBinding, tickEnd);
				}
				if (tickEnd) {
					keyDown[i] = state;
				}
			}
		}
	}

	private KeyBinding[] registerKeyBindings() {
		List<String> saved = Collections.emptyList();
		File options = new File(Minecraft.getMinecraft().mcDataDir, "options.txt");
		if (options.isFile()) {
			try {
				saved = Files.readAllLines(options.toPath(), StandardCharsets.UTF_8);
			} catch (IOException error) {
				voiceChat.getLogger().warn("Could not migrate legacy voice-chat key bindings", error);
			}
		}
		final KeyBinding keyBinding[] = new KeyBinding[keyEvents.size()];
		this.keyDown = new boolean[keyBinding.length];
		for (int i = 0; i < keyBinding.length; i++) {
			final KeyEvent keyEvent = this.keyEvents.get(i);
			keyBinding[i] = new KeyBinding(keyEvent.keyBind.name, keyEvent.keyID, "key.categories.gvc");
			keyBinding[i].setKeyCode(LegacyKeyBindings.savedCode(saved, keyEvent.keyBind, keyEvent.keyID));
			keyEvent.forgeKeyBinding = keyBinding[i];
			ClientRegistry.registerKeyBinding(keyBinding[i]);
		}
		KeyBinding.resetKeyBindingArrayAndHash();
		return keyBinding;
	}
}
