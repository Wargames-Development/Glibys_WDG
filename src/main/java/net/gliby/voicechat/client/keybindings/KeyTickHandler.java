package net.gliby.voicechat.client.keybindings;

import net.gliby.voicechat.client.VoiceChatClient;
import cpw.mods.fml.common.eventhandler.SubscribeEvent;
import cpw.mods.fml.common.gameevent.TickEvent;
import cpw.mods.fml.common.gameevent.TickEvent.Phase;

public class KeyTickHandler {
	VoiceChatClient voiceChat;

	public KeyTickHandler(VoiceChatClient voiceChat) {
		this.voiceChat = voiceChat;
	}

	@SubscribeEvent
	public void tick(TickEvent.ClientTickEvent event) {
		if (event.phase == Phase.END) {
			voiceChat.keyManager.pollKeys();
		}
	}
}
