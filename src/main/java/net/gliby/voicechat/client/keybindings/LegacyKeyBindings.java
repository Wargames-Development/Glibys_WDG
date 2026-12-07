package net.gliby.voicechat.client.keybindings;

import java.util.List;

/** Read old options.txt names without changing the factory defaults used by Reset. */
final class LegacyKeyBindings {
    static int savedCode(List<String> lines, EnumBinding binding, int fallback) {
        Integer current = null, legacy = null;
        for (String line : lines) {
            int separator = line.indexOf(':');
            if (separator < 0) continue;
            String key = line.substring(0, separator);
            if (!key.equals("key_" + binding.name) && !key.equals("key_" + binding.legacyName)) continue;
            try {
                int code = Integer.parseInt(line.substring(separator + 1).trim());
                if (key.equals("key_" + binding.name)) current = code;
                else legacy = code;
            } catch (NumberFormatException ignored) { /* Retain a valid saved value or the default. */ }
        }
        return current != null ? current : legacy != null ? legacy : fallback;
    }
}
