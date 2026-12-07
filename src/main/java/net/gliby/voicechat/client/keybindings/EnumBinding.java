package net.gliby.voicechat.client.keybindings;

public enum EnumBinding {

    SPEAK("key.gvc.speak", "Speak"),
    OPEN_GUI_OPTIONS("key.gvc.options", "Gliby's Options Menu");

    public final String name;
    public final String legacyName;

    EnumBinding(String name, String legacyName) {
        this.name = name;
        this.legacyName = legacyName;
    }
}
