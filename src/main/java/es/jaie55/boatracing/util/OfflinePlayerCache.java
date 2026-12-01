package es.jaie55.boatracing.util;

import org.bukkit.Bukkit;
import org.bukkit.OfflinePlayer;

import java.util.ArrayList;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Locale;
import java.util.Set;

/**
 * Caches {@link Bukkit#getOfflinePlayers()} for a short time. Building that list is expensive on
 * servers with many past players, and placeholder refreshes plus tab-completion used to rebuild
 * it constantly (see issue #11).
 */
public final class OfflinePlayerCache {

    private static final long CACHE_MILLIS = 30_000L;

    private static volatile OfflinePlayer[] cachedPlayers;
    private static volatile long cachedAt;

    private OfflinePlayerCache() {
    }

    /** Offline players (including online ones), rebuilt at most once every 30 seconds. */
    public static OfflinePlayer[] players() {
        OfflinePlayer[] current = cachedPlayers;
        if (current != null && System.currentTimeMillis() - cachedAt < CACHE_MILLIS) return current;
        synchronized (OfflinePlayerCache.class) {
            current = cachedPlayers;
            if (current != null && System.currentTimeMillis() - cachedAt < CACHE_MILLIS) return current;
            current = Bukkit.getOfflinePlayers();
            cachedPlayers = current;
            cachedAt = System.currentTimeMillis();
            return current;
        }
    }

    /** Exact, case-insensitive name lookup using the cached list (online players first). */
    public static OfflinePlayer byName(String name) {
        if (name == null || name.isBlank()) return null;
        var online = Bukkit.getPlayerExact(name);
        if (online != null) return online;
        String withSpaces = name.replace('_', ' ');
        for (OfflinePlayer player : players()) {
            String candidate = player.getName();
            if (candidate == null) continue;
            if (candidate.equalsIgnoreCase(name) || candidate.equalsIgnoreCase(withSpaces)) return player;
        }
        return null;
    }

    /** Prefix match for tab completion (online + known offline, de-duplicated). */
    public static List<String> namesStartingWith(String prefix) {
        String lower = prefix == null ? "" : prefix.toLowerCase(Locale.ROOT);
        Set<String> names = new LinkedHashSet<>();
        for (var online : Bukkit.getOnlinePlayers()) {
            String name = online.getName();
            if (name != null && name.toLowerCase(Locale.ROOT).startsWith(lower)) names.add(name);
        }
        for (OfflinePlayer player : players()) {
            String name = player.getName();
            if (name != null && name.toLowerCase(Locale.ROOT).startsWith(lower)) names.add(name);
        }
        return new ArrayList<>(names);
    }
}
