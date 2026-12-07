#!/usr/bin/env python3
"""Exercise the production key manager headlessly with a small Minecraft/FML boundary."""
import os
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SOURCES = {
    'net/minecraft/client/settings/KeyBinding.java': '''package net.minecraft.client.settings;
public class KeyBinding {
    public final String name, category; public final int defaultCode; private int code;
    public KeyBinding(String name, int code, String category) { this.name=name; this.code=code; defaultCode=code; this.category=category; }
    public int getKeyCode() { return code; } public void setKeyCode(int code) { this.code=code; }
    public static void resetKeyBindingArrayAndHash() { }
}''',
    'net/minecraft/client/settings/GameSettings.java': '''package net.minecraft.client.settings;
public class GameSettings {
    public static final java.util.Set<Integer> held = new java.util.HashSet<Integer>();
    public static boolean isKeyDown(KeyBinding key) { return key.getKeyCode()!=0 && held.contains(key.getKeyCode()); }
    public static String getKeyDisplayString(int code) { return "assigned:" + code; }
}''',
    'net/minecraft/client/Minecraft.java': '''package net.minecraft.client;
public class Minecraft {
    private static final Minecraft INSTANCE = new Minecraft();
    public Object theWorld, thePlayer, currentScreen; public boolean inGameHasFocus; public java.io.File mcDataDir;
    public static Minecraft getMinecraft() { return INSTANCE; }
}''',
    'net/gliby/voicechat/client/VoiceChatClient.java': '''package net.gliby.voicechat.client;
public class VoiceChatClient {
    public net.gliby.voicechat.client.keybindings.KeyManager keyManager;
    public Logger getLogger() { return new Logger(); }
    public static class Logger { public void warn(String message, Throwable error) { throw new AssertionError(message, error); } }
}''',
    'cpw/mods/fml/client/registry/ClientRegistry.java': '''package cpw.mods.fml.client.registry;
public class ClientRegistry {
    public static final java.util.List<net.minecraft.client.settings.KeyBinding> keys = new java.util.ArrayList<net.minecraft.client.settings.KeyBinding>();
    public static void registerKeyBinding(net.minecraft.client.settings.KeyBinding key) { keys.add(key); }
}''',
    'cpw/mods/fml/common/FMLCommonHandler.java': '''package cpw.mods.fml.common;
public class FMLCommonHandler {
    public static FMLCommonHandler instance() { return new FMLCommonHandler(); }
    public FMLCommonHandler bus() { return this; } public void register(Object value) { }
}''',
    'cpw/mods/fml/common/eventhandler/SubscribeEvent.java': 'package cpw.mods.fml.common.eventhandler; public @interface SubscribeEvent { }',
    'cpw/mods/fml/relauncher/Side.java': 'package cpw.mods.fml.relauncher; public enum Side { CLIENT, SERVER }',
    'cpw/mods/fml/relauncher/SideOnly.java': 'package cpw.mods.fml.relauncher; public @interface SideOnly { Side value(); }',
    'cpw/mods/fml/common/gameevent/InputEvent.java': '''package cpw.mods.fml.common.gameevent;
public class InputEvent { public static class KeyInputEvent {} public static class MouseInputEvent {} }''',
    'cpw/mods/fml/common/gameevent/TickEvent.java': '''package cpw.mods.fml.common.gameevent;
public class TickEvent { public enum Phase { START, END } public static class ClientTickEvent { public Phase phase; public ClientTickEvent(Phase phase) { this.phase=phase; } } }''',
    'org/lwjgl/input/Keyboard.java': 'package org.lwjgl.input; public class Keyboard { public static final int KEY_V=47, KEY_PERIOD=52; }',
}
for event in ['KeySpeakEvent', 'KeyOpenOptionsEvent']:
    SOURCES['net/gliby/voicechat/client/keybindings/' + event + '.java'] = '''package net.gliby.voicechat.client.keybindings;
import net.minecraft.client.settings.KeyBinding;
public class EVENT extends KeyEvent {
    public int downs, ups;
    public EVENT(net.gliby.voicechat.client.VoiceChatClient vc, EnumBinding binding, int code, boolean repeating) { super(binding, code, repeating); }
    public static boolean allowsScreen(Object screen) { return "inventory".equals(screen); }
    public void keyDown(KeyBinding binding, boolean end, boolean repeat) { downs++; }
    public void keyUp(KeyBinding binding, boolean end) { ups++; }
}'''.replace('EVENT', event)
SOURCES['net/gliby/voicechat/client/keybindings/KeyBindingsTest.java'] = '''package net.gliby.voicechat.client.keybindings;
import java.nio.file.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import net.minecraft.client.Minecraft;
import net.minecraft.client.settings.GameSettings;
import net.gliby.voicechat.client.VoiceChatClient;
import cpw.mods.fml.common.gameevent.TickEvent;
public class KeyBindingsTest {
    static void check(boolean value, String message) { if (!value) throw new AssertionError(message); }
    public static void main(String[] args) throws Exception {
        check(LegacyKeyBindings.savedCode(Collections.<String>emptyList(), EnumBinding.SPEAK, 47)==47, "factory default");
        check(LegacyKeyBindings.savedCode(Arrays.asList("key_Speak:-98"), EnumBinding.SPEAK, 47)==-98, "legacy mouse binding");
        check(LegacyKeyBindings.savedCode(Arrays.asList("key_Speak:0"), EnumBinding.SPEAK, 47)==0, "legacy unbind");
        check(LegacyKeyBindings.savedCode(Arrays.asList("key_key.gvc.speak:0", "key_Speak:48"), EnumBinding.SPEAK, 47)==0, "new unbind wins");
        check(LegacyKeyBindings.savedCode(Arrays.asList("key_Speak:48", "key_key.gvc.speak:bad"), EnumBinding.SPEAK, 47)==48, "malformed new entry");
        check(LegacyKeyBindings.savedCode(Arrays.asList("key_Gliby's Options Menu:50"), EnumBinding.OPEN_GUI_OPTIONS, 52)==50, "legacy options menu");
        Minecraft mc=Minecraft.getMinecraft(); mc.mcDataDir=new java.io.File(args[0]);
        Files.write(new java.io.File(mc.mcDataDir, "options.txt").toPath(), Arrays.asList("key_Speak:48", "key_Gliby's Options Menu:-98"), StandardCharsets.UTF_8);
        VoiceChatClient vc=new VoiceChatClient(); KeyManager manager=new KeyManager(vc); vc.keyManager=manager; manager.init(); manager.init();
        check(cpw.mods.fml.client.registry.ClientRegistry.keys.size()==2, "register each control exactly once");
        KeySpeakEvent speak=(KeySpeakEvent)manager.getKeyEvents().get(0);
        KeyOpenOptionsEvent options=(KeyOpenOptionsEvent)manager.getKeyEvents().get(1);
        check(speak.forgeKeyBinding.name.equals("key.gvc.speak") && speak.forgeKeyBinding.category.equals("key.categories.gvc"), "WGQOL ownership");
        check(speak.forgeKeyBinding.getKeyCode()==48 && speak.forgeKeyBinding.defaultCode==47, "migration preserves reset default");
        check(options.forgeKeyBinding.getKeyCode()==-98, "options migration");
        check(manager.getKeyName(EnumBinding.SPEAK).equals("assigned:48"), "wizard reads current binding");
        mc.theWorld=new Object(); mc.thePlayer=new Object(); mc.inGameHasFocus=true;
        GameSettings.held.add(47); manager.pollKeys(); check(speak.downs==0, "old V no longer activates");
        GameSettings.held.add(48); manager.keyEvent(null); manager.pollKeys(); check(speak.downs==1, "one press edge");
        GameSettings.held.remove(48); manager.pollKeys(); check(speak.ups==1, "release edge");
        GameSettings.held.add(-98); manager.mouseEvent(null); check(options.downs==1, "mouse activation");
        speak.forgeKeyBinding.setKeyCode(70000); GameSettings.held.add(70000); manager.pollKeys(); check(speak.downs==2, "delegate encoded WGQOL keys to Minecraft");
        mc.inGameHasFocus=false; manager.pollKeys(); check(speak.ups==2, "release on focus loss");
        mc.currentScreen="inventory"; manager.pollKeys(); check(speak.downs==3, "retain speaking in inventories");
        mc.currentScreen="chat"; manager.pollKeys(); check(speak.ups==3, "release in text entry");
        mc.currentScreen=null; mc.inGameHasFocus=true; speak.forgeKeyBinding.setKeyCode(0); GameSettings.held.add(0); manager.pollKeys(); check(speak.downs==3, "unbound stays inactive");
        speak.forgeKeyBinding.setKeyCode(48); GameSettings.held.add(48);
        KeyTickHandler ticks=new KeyTickHandler(vc); ticks.tick(new TickEvent.ClientTickEvent(TickEvent.Phase.START)); check(speak.downs==3, "ignore start phase");
        ticks.tick(new TickEvent.ClientTickEvent(TickEvent.Phase.END)); check(speak.downs==4, "poll at client tick end");
        mc.theWorld=null; ticks.tick(new TickEvent.ClientTickEvent(TickEvent.Phase.END)); check(speak.ups==4, "release on disconnect");
        System.out.println("Keybinding regression checks passed");
    }
}'''

java_home = Path(os.environ.get('JAVA_HOME', '/Library/Java/JavaVirtualMachines/temurin-8.jdk/Contents/Home'))
with tempfile.TemporaryDirectory(prefix='glibys-keys-') as temp:
    temp = Path(temp)
    for relative, source in SOURCES.items():
        path = temp / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(source)
    production = ROOT / 'src/main/java/net/gliby/voicechat/client/keybindings'
    files = [str(p) for p in temp.rglob('*.java')]
    files += [str(production / (name + '.java')) for name in ['EnumBinding', 'KeyEvent', 'KeyManager', 'KeyTickHandler', 'LegacyKeyBindings']]
    subprocess.run([str(java_home / 'bin/javac'), '-d', str(temp), *files], check=True)
    subprocess.run([str(java_home / 'bin/java'), '-cp', str(temp), 'net.gliby.voicechat.client.keybindings.KeyBindingsTest', str(temp)], check=True)
