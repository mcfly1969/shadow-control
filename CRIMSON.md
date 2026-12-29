# CRIMSON-Fassung von Shadow Control

Fork von [starwarsfan/shadow-control](https://github.com/starwarsfan/shadow-control) mit einem kleinen Umbau
(`CRIMSON_PATCH_VERSION` in `custom_components/shadow_control/__init__.py`). Wird über HACS als
benutzerdefiniertes Repository installiert – Updates gibt es nur, wenn hier eine neue Fassung eingespielt wird.

## Umbau (seit 23.09.2026, v7)
1. **Entsperren veröffentlicht den Sperrstatus sofort** (`async_unlock_integration`): der Sensor „Sperrstatus“
   steht direkt auf 0. Die HA-Automation „Arbeitstag morgens“ (D11) wartet darauf, bevor sie „Positioniere!“ drückt –
   ohne Umbau bleibt alles zu (29.12.2026).
2. **Kurze Entprellung nach dem Entsperren** (2 s statt der ganzen Fahrzeit) für die Auto-Sperre bei manueller Bedienung.
3. **Fahrschutz endet, sobald das Ziel erreicht ist** (Endlagen nur nach Höhe) – danach wird Handbedienung sofort wieder erkannt.
4. Beim Start im Log: `CRIMSON Shadow Control patch active: <version>`.

## Neue Original-Version übernehmen
```
git remote add upstream https://github.com/starwarsfan/shadow-control.git   # einmal
git fetch upstream --tags
git merge <neue-version>          # Konflikte nur in __init__.py möglich
# manifest.json: "version": "<neue-version>-crimson"
```
Testen (py_compile), pushen, in HACS aktualisieren, HA neu starten, Log prüfen.
