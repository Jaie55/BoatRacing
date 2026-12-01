package es.jaie55.boatracing.api.internal;

import es.jaie55.boatracing.BoatRacingPlugin;
import es.jaie55.boatracing.api.BoatRacingAPI;
import es.jaie55.boatracing.api.RaceSessionView;
import es.jaie55.boatracing.race.RaceManager;

import java.util.ArrayList;
import java.util.Collection;
import java.util.List;
import java.util.UUID;

/** Default {@link BoatRacingAPI} implementation registered through Bukkit's ServicesManager. */
public final class BoatRacingAPIImpl implements BoatRacingAPI {

    private final BoatRacingPlugin plugin;

    public BoatRacingAPIImpl(BoatRacingPlugin plugin) {
        this.plugin = plugin;
    }

    @Override
    public int apiVersion() {
        return API_VERSION;
    }

    @Override
    public String pluginVersion() {
        return plugin.getDescription().getVersion();
    }

    @Override
    public boolean enabled() {
        return plugin.isApiEnabled();
    }

    @Override
    public Collection<RaceSessionView> sessions() {
        Collection<RaceManager> managers = plugin.getAllRaceManagers();
        List<RaceSessionView> views = new ArrayList<>(managers.size());
        for (RaceManager manager : managers) {
            if (manager != null) views.add(new RaceSessionViewImpl(plugin, manager));
        }
        return views;
    }

    @Override
    public RaceSessionView sessionForTrack(String trackName) {
        RaceManager manager = plugin.getRaceManagerByTrack(trackName);
        return manager == null ? null : new RaceSessionViewImpl(plugin, manager);
    }

    @Override
    public RaceSessionView sessionForPlayer(UUID playerId) {
        RaceManager manager = plugin.getRaceManagerForPlayer(playerId);
        return manager == null ? null : new RaceSessionViewImpl(plugin, manager);
    }

    @Override
    public boolean isRacing(UUID playerId) {
        return plugin.getRaceManagerForPlayer(playerId) != null;
    }

    @Override
    public String performanceProfile() {
        return plugin.getPerformanceProfile().name().toLowerCase(java.util.Locale.ROOT);
    }

    @Override
    public String teamIdOf(UUID playerId) {
        return plugin.getTeamManager().getTeamByMember(playerId)
                .map(team -> team.getId().toString()).orElse(null);
    }

    @Override
    public String teamNameOf(UUID playerId) {
        return plugin.getTeamManager().getTeamByMember(playerId)
                .map(team -> team.getName()).orElse(null);
    }

    @Override
    public boolean forfeit(UUID playerId) {
        if (playerId == null) return false;
        org.bukkit.entity.Player player = org.bukkit.Bukkit.getPlayer(playerId);
        if (player == null) return false;
        for (es.jaie55.boatracing.race.RaceManager manager : plugin.getAllRaceManagers()) {
            if (manager != null && manager.isRunning() && manager.isParticipant(playerId)) {
                manager.forfeit(player);
                return true;
            }
        }
        return false;
    }

    @Override
    public void registerHudProvider(org.bukkit.plugin.Plugin owner, es.jaie55.boatracing.api.HudProvider provider) {
        if (provider == null) return;
        if (!plugin.getHudProviders().contains(provider)) {
            plugin.getHudProviders().add(provider);
        }
    }

    @Override
    public void unregisterHudProvider(es.jaie55.boatracing.api.HudProvider provider) {
        if (provider != null) plugin.getHudProviders().remove(provider);
    }
}
