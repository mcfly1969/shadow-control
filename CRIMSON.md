# CRIMSON-Fassung von Shadow Control

Fork von [starwarsfan/shadow-control](https://github.com/starwarsfan/shadow-control) mit einem kleinen Umbau
(`CRIMSON_PATCH_VERSION` in `custom_components/shadow_control/__init__.py`). Wird über HACS als
benutzerdefiniertes Repository installiert – Updates gibt es nur, wenn hier eine neue Fassung eingespielt wird.

## Umbau (seit 23.09.2026, v8 seit 30.12.2026)
1. **Entsperren veröffentlicht den Sperrstatus sofort** (`async_unlock_integration`): der Sensor „Sperrstatus“
   steht direkt auf 0. Die HA-Automation „Arbeitstag morgens“ (D11) wartet darauf, bevor sie „Positioniere!“ drückt –
   ohne Umbau bleibt alles zu (29.12.2026).
   **v8 (30.12.2026):** vorher die Eingänge neu lesen. Bei CRIMSON sind Sperre *und* Zwangsposition-Sperre externe
   Entitäten (`binary_sensor.beschattung_<raum>_sperre_gesamt`, `input_boolean.beschattung_global_mit_zwangsposition_sperren`)
   → es gibt keine internen Sperr-Schalter, das Ausschalten löste keine Neuberechnung aus, der Sperrstatus wurde aus dem
   Stand vom Vorabend gerechnet und blieb 1 (30.12.: alle Raffstores außer Shop blieben zu). Test: `tests/integration/test_crimson_unlock.py`.
   Grund (Vergleich mit der alten Fassung 0.13.0 + v7, lief bis 29.12.): 0.13 legte den internen Schalter „Sperre“ immer an
   (`ALWAYS_REQUIRED_SWITCHES`), die externe Sperre wurde auf ihn übertragen und sein Wechsel löste die Neuberechnung aus.
   0.14 legt ihn bei externer Sperre nicht mehr an → v8 rechnet beim Wechsel der externen Sperre direkt neu (wie 0.13).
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

## Versionen (ab 30.12.2026)
Version = `<Original-Version>-crimson.<Umbau-Nummer>`, z. B. `0.14.1-crimson.8` (Original 0.14.1, Umbau v8).
Steht in `manifest.json` **und** als GitHub-Release (Tag gleichen Namens) auf `main` – nur mit Release zeigt der
Marketplace (HACS) die Versionsnummer statt der Commit-Kennung. Jede neue Fassung: manifest anheben, mergen, Release anlegen.
