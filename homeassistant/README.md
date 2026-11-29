# Home Assistant einrichten (Raum-Version)

Die Raum-Version der Firmware (`vaillant-789-raeume.yaml`) arbeitet mit den
Heizkörperthermostaten in Home Assistant zusammen. **Welche Räume dazugehören,
legst du nur in HA fest.** Die Firmware musst du dafür nicht ändern.

## 1. Labels anlegen und vergeben

*Einstellungen → Bereiche, Labels & Zonen → Labels*

| Label | vergeben an | Wirkung |
| --- | --- | --- |
| **Vaillant Heizkörper** | die `climate`-Entitäten deiner Heizkörperthermostate | Diese Räume zählen für die Heizanforderung und erscheinen auf der Raumseite (max. 4). |
| **Vaillant Raumfühler** (optional) | einen Temperatursensor im selben Bereich wie ein Thermostat | Sein Wert gilt als Ist-Temperatur dieses Raums, statt des Fühlers am Ventil, der meist zu warm misst. |

Die Labels müssen genau so heißen, die Vorlagen nutzen die IDs
`vaillant_heizkorper` und `vaillant_raumfuhler`. Als Raumname nimmt die
Firmware den **Bereich** des Thermostats.

## 2. Template-Helfer anlegen

*Einstellungen → Geräte & Dienste → Helfer → Helfer erstellen → Template → Template-Sensor*

| Name | Zustandstemplate | Einheit |
| --- | --- | --- |
| `Heizkörper Anforderung` | [heizkoerper-anforderung.jinja](heizkoerper-anforderung.jinja) | `K` |
| `Vaillant Raum 1` … `Vaillant Raum 4` | [vaillant-raum.jinja](vaillant-raum.jinja), jeweils mit `n = 1` … `4` | – |

Aus den Namen entstehen die Entitäten, die die Firmware liest:
`sensor.heizkorper_anforderung` und `sensor.vaillant_raum_1` … `_4`.

## 3. ESPHome-Gerät Aktionen erlauben

*Geräte & Dienste → ESPHome → Vaillant Thermostat → Konfigurieren →*
**„Erlaube dem Gerät, Home-Assistant-Aktionen auszuführen“** einschalten.

Ohne diese Freigabe kann das Thermostat die Sollwerte der Heizkörper nicht
ändern. Das betrifft Drehrad, Raumseite und Abwesend.

## 4. Abwesend automatisch (optional)

Die Firmware stellt den Schalter **„Abwesend (Eco)“** bereit. Er setzt alle
Räume auf die Eco-Temperatur (Standard 17 °C) und begrenzt den Vorlauf auf
„Vorlauf min“. Beim Ausschalten gehen die Räume auf die vorherigen Sollwerte
zurück. Eine Automation dazu:

```yaml
alias: "Heizung: Abwesend-Modus nach Anwesenheit"
mode: queued
triggers:
  - trigger: numeric_state
    entity_id: zone.home
    below: 1
    for: { minutes: 10 }
    id: weg
  - trigger: numeric_state
    entity_id: zone.home
    above: 0
    id: da
actions:
  - choose:
      - conditions: [{ condition: trigger, id: weg }]
        sequence:
          - action: switch.turn_on
            target: { entity_id: switch.vaillant_thermostat_abwesend_eco }
      - conditions: [{ condition: trigger, id: da }]
        sequence:
          - action: switch.turn_off
            target: { entity_id: switch.vaillant_thermostat_abwesend_eco }
```

Die Entitäts-ID des Schalters hängt davon ab, wie das Gerät in HA heißt.
Prüfe sie unter dem Gerät.

## 5. Betriebsart wählen

Am Gerät **Betriebsart → „Heizkörper-Anforderung“**. Die Therme heizt dann nur,
wenn mindestens ein Raum unter seinem Sollwert liegt:
- ab 0,3 K Abweichung: Einstellung „Heizkörper: Anforderung ab“
- Vorlauf gleitend zwischen „Vorlauf min“ und „Vorlauf max“; „max“ ab 2 K
  Abweichung, Einstellung „Heizkörper: Vorlauf max ab Abweichung“

Fällt die Verbindung zu HA aus, regelt das Thermostat nach seinem eigenen
Sensor weiter.
