# Änderungen

## 2.2.0 – Sommerbetrieb

**Neu**
- Schalter „Sommerbetrieb“: alle Heizkörper aus, Therme ohne Heizanforderung
  (Warmwasser unverändert). Beim Ausschalten gehen die vorher eingeschalteten
  Heizkörper wieder an. Frostschutz unter 8 °C (Substitution `frostschutz`).
  Braucht das Blueprint ab 2.1.0.
- Blueprint: Sommerbetrieb automatisch nach Wettervorhersage (Tagesmittel,
  Grenzen 16 °C ein / 13 °C aus und Anzahl Tage einstellbar).

## 2.1.0 – Heizkörper ein/aus am Regler

**Neu**
- Raumseite: langer Druck (2 s) schaltet den markierten Heizkörper ein oder
  aus. Drehen an einem ausgeschalteten Raum schaltet ihn ein.
  Neues Ereignis `esphome.vaillant_regler_modus`; das Blueprint setzt dafür
  `climate.set_hvac_mode` (Blueprint neu importieren).

**Behoben**
- Statuszeile „Abwesend …“ überdeckte die WLAN-Anzeige.

## 2.0.0 – Nachbau ohne Programmieren

**Neu**
- Eine Firmware statt zwei: [vaillant-regler.yaml](vaillant-regler.yaml) (Paket)
  mit allen Betriebsarten. Board und Pins als Substitutionen.
- Browser-Flasher (GitHub Pages, ESP Web Tools), WLAN-Einrichtung per USB
  (Improv) oder Hotspot, Übernahme in Home Assistant per Auto-Discovery,
  Updates über die Entität „Firmware“.
- Blueprint [vaillant_789_regler.yaml](blueprints/automation/vaillant_789_regler.yaml):
  Heizkörperthermostate und Raumfühler im Formular auswählen. Ersetzt alle
  Template-Helfer und Labels.
- Watchdog: In „Heizkörper-Anforderung“ meldet der Regler nach 15 min ohne
  Daten „Notbetrieb aktiv“ und regelt nach dem eigenen Raumfühler.
- Dashboard-Beispiel [examples/dashboard-karte.yaml](examples/dashboard-karte.yaml).

**Geändert**
- Die Firmware kennt keine Home-Assistant-Entitäten mehr. Home Assistant
  schreibt die Daten in neue Entitäten des Geräts:
  - `number` „Heizkörper-Anforderung“ (statt `sensor.heizkorper_anforderung`)
  - `text` „Raum 1“ … „Raum 4“ (statt `sensor.vaillant_raum_1…4`); das letzte
    Feld ist jetzt die Nummer des Thermostats im Blueprint, nicht die Entity-ID.
- Sollwerte vom Display gehen als Ereignis `esphome.vaillant_regler_sollwert`
  an Home Assistant. Die Option „Aktionen erlauben“ ist nicht mehr nötig.

**Entfernt**
- `vaillant-789.yaml` (Standard) und `vaillant-789-raeume.yaml` (Raum-Version):
  aufgegangen in `vaillant-regler.yaml`. Wer nur nach dem eigenen Raumfühler
  regeln will, nutzt die Betriebsart „Raumregelung“ und braucht kein Blueprint.
- `homeassistant/` (Labels, Template-Helfer).

**Umstieg von 1.x**
1. Firmware aufspielen: eigene YAML auf `packages: regler: !include vaillant-regler.yaml`
   umstellen (siehe [beispiel.yaml](beispiel.yaml)) und per OTA flashen. Gerätename
   und Entitätsnamen bleiben gleich, alle Einstellungen und Kalibrierwerte bleiben erhalten.
2. Blueprint importieren und eine Automation anlegen (README, Schritt 6).
3. Prüfen: „Heizkörper-Anforderung“ und „Raum 1…4“ bekommen Werte, eine
   Drehrad-Änderung auf der Raumseite kommt am Thermostat an.
4. Erst danach die alten Helfer `sensor.heizkorper_anforderung` und
   `sensor.vaillant_raum_1…4` löschen und Dashboards umstellen. Die Labels
   „Vaillant Heizkörper“ / „Vaillant Raumfühler“ können entfallen.
5. Die Option „Aktionen erlauben“ kann wieder aus.

## 1.x

- Standard- und Raum-Version, Räume über HA-Labels und Template-Helfer.
