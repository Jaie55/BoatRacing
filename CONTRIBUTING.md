# Contributing

Thanks for taking the time to improve BoatRacing.

## Requirements

- **JDK 25** to build (the AnvilGUI 26.1 wrapper ships Java 25 class files; the produced bytecode still targets Java 17).
- **Python 3** with `PyYAML` for the language checker.
- A Paper/Spigot test server for manual checks.

## Build and test

```bash
./mvnw clean verify          # Windows: mvnw.cmd clean verify
python tools/check_locales.py
```

The GitHub **Build** workflow runs exactly these steps on every push and pull request and uploads the jar as an artifact.

## Pull requests

- Keep PRs focused; split unrelated changes.
- Fill in the pull request template, including what you tested on a server.
- Update `CHANGELOG.md` for player-facing changes and `README.md`/`API.md` for new commands, config keys or extension API.
- CI must pass. `main` requires a review and an up-to-date branch before merging.
- Do not commit server data, logs, `party/`, `scripts/`, or any secrets.

## Code style

- Java 17 language level, 4-space indentation, no wildcard imports.
- Keep Bukkit/Paper access on the main thread except where an async path is explicit.
- New user-facing text belongs in `src/main/resources/lang/messages_en.yml` and must be translated in every bundled locale (the locale checker enforces key parity).
