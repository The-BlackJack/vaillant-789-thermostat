# Vaillant 7-8-9 Smart-Home-Thermostat für Home Assistant (ESPHome)

**Smart Home für alte Vaillant-Thermen:** Ein selbst gebautes WLAN-Wandthermostat
für **Vaillant-Gasthermen ohne eBUS**. Es ersetzt den alten Raumregler (hier einen
**calorMATIC 332**) an seinem Platz an der Wand und steuert die Therme stufenlos
über die analoge **7-8-9-Schnittstelle**. In **Home Assistant** erscheint es als
ESPHome-Gerät mit Thermostat, Betriebsarten und Abwesend-Modus. Mit smarten
Heizkörperthermostaten (beliebige Marke) heizt die Therme nur, wenn ein Raum
wirklich Wärme braucht. Vor Ort gibt es ein E-Paper-Display und einen Drehknopf.

**Nachbau ohne Programmieren:** Firmware im Browser flashen, WLAN im Browser
eintragen, in Home Assistant übernehmen, ein Blueprint importieren, kalibrieren.

![Platine (THT-Version, Vorschau JLCPCB)](pcb-tht/fertigung/jlcpcb-schraeg.png)

*English summary:* A DIY room thermostat for Vaillant gas boilers with the analog
7-8-9 interface (no eBUS). An ESP32-C3 drives terminal 7 through an optocoupler,
RC filter and op-amp; supply comes from terminal 8. E-paper display, rotary
encoder, SHT3x/SHT4x sensor, ESPHome with PID room control. A Home Assistant
blueprint connects any brand of radiator thermostats. Browser flasher, KiCad
files, Gerbers, perfboard layout and a 3D-printable enclosure are included.
Documentation is in German.

---

## Inhalt

1. [Passt das zu meiner Therme?](#1-passt-das-zu-meiner-therme)
2. [Sicherheit und Haftung](#2-sicherheit-und-haftung)
3. [Platine bestellen und bestücken](#3-platine-bestellen-und-bestücken)
4. [Firmware flashen und WLAN einrichten](#4-firmware-flashen-und-wlan-einrichten)
5. [In Home Assistant übernehmen](#5-in-home-assistant-übernehmen)
6. [Blueprint importieren und Thermostate auswählen](#6-blueprint-importieren-und-thermostate-auswählen)
7. [Kalibrieren](#7-kalibrieren)
8. [Betriebsarten und Bedienung](#8-betriebsarten-und-bedienung)
9. [Dashboard-Karte einfügen](#9-dashboard-karte-einfügen)
10. [Fehlersuche](#10-fehlersuche)

Anhang: [Schaltung](#schaltung) · [Gehäuse](#gehäuse-3d-druck) ·
[Selbst kompilieren](#selbst-kompilieren) · [Ordnerstruktur](#ordnerstruktur) ·
[Ähnliche Projekte](#ähnliche-projekte) · [Lizenz](#lizenz)

---

## 1. Passt das zu meiner Therme?

Das Projekt ist für **Vaillant-Thermen mit analoger 7-8-9-Schnittstelle**, also
mit den drei Klemmen für einen stetigen Raumregler:

| Klemme | Bedeutung |
| --- | --- |
| **7** | Stellsignal: Spannung bestimmt die Vorlauf-Solltemperatur |
| **8** | Versorgung für den Regler (ca. 24 V) |
| **9** | Masse |

- **Passt:** Geräte, an denen ein analoger Regler wie calorMATIC 330/332 an
  7-8-9 hängt. **Getestet** an einer atmoTEC VCW 194/3-C-HL mit calorMATIC 332.
- **Passt nicht:** Thermen, die nur **eBUS** haben (Klemmen „BUS“, Regler wie
  calorMATIC 350/430/470, VRC 700), und reine Ein/Aus-Kontakte (Klemmen 3-4).
  Für eBUS gibt es eigene Projekte (z. B. ebusd).

**So funktioniert es:** Der Regler zieht Klemme 7 herunter. Je niedriger die
Spannung, desto niedriger die Vorlauftemperatur. Unter etwa 10 V ist die
Heizung aus. Die Therme nimmt immer das **Minimum** aus Klemme 7 und ihrem
eigenen Drehknopf, der Knopf bleibt also eine harte Obergrenze.

An meiner Therme gemessen:

| Messung | Wert |
| --- | --- |
| Klemme 8 gegen 9 | 23,6 V |
| Klemme 7 offen (kein Regler) | 22 V |
| Klemme 7, keine Wärmeanforderung | 10,1 V |
| Kennlinie (Sollwert laut Diagnose d.09) | 11,2 V → 25 °C · 13,2 V → 44 °C · 15,6 V → 71 °C · 16,0 V → 77 °C |

Andere Thermen weichen ab. Deshalb wird jedes Gerät [kalibriert](#7-kalibrieren).

> [!WARNING]
> **Klemmenbelegung vorher nachmessen.** Nicht jede Vaillant-Therme belegt 7-8-9
> so wie oben. Bei manchen älteren Geräten (z. B. thermoblock VC/VCW … E) liegen
> die 24 V an **Klemme 7**, und das Stellsignal an **Klemme 8** muss der Regler
> selbst erzeugen. Daran passt diese Schaltung nicht ohne Umbau.
> Vor dem Anschließen ohne Regler gegen Klemme 9 messen: Hier gehören ca. 24 V
> an Klemme 8 und ca. 22 V an Klemme 7. Misst du etwas anderes, nicht
> anschließen, sondern ein [Kompatibilitäts-Issue](https://github.com/The-BlackJack/vaillant-789-thermostat/issues/new?template=kompatibilitaet.yml)
> mit den Messwerten anlegen.

**Funktioniert es an deiner Therme (oder nicht)?** Bitte über das Formular
[Kompatibilität melden](https://github.com/The-BlackJack/vaillant-789-thermostat/issues/new?template=kompatibilitaet.yml),
jede Rückmeldung hilft den nächsten Nachbauern.

## 2. Sicherheit und Haftung

> [!WARNING]
> **Nachbau auf eigene Gefahr.** Du arbeitest an einer Gasheizung.
> - **Lebensgefahr durch 230 V:** Die 7-8-9-Klemmen selbst führen Kleinspannung
>   (ca. 24 V), aber **direkt daneben** liegen in der Therme Klemmen mit
>   **230 V Netzspannung** (Netzanschluss, Pumpe, Speicher u. a.). Arbeiten an
>   der Therme und an den Klemmen **nur bei ausgeschalteter Sicherung** bzw.
>   gezogenem Netzstecker – der Schalter an der Therme allein reicht nicht.
>   Spannungsfreiheit vorher prüfen.
> - Nur die Klemmen des Raumreglers anfassen, nichts im Gerät verändern.
>   Arbeiten an gasführenden Teilen sind Fachbetrieben vorbehalten; bei
>   Unsicherheit eine Fachkraft beauftragen.
> - Ein Eingriff kann die **Herstellergarantie** und Gewährleistung berühren.
> - Ein Fehler in der Steuerung kann die Heizung abschalten oder heißer laufen
>   lassen. Der Drehknopf an der Therme bleibt immer die obere Grenze.
>
> **Haftungsausschluss:** Dies ist ein privates Bastelprojekt ohne jede
> Gewähr. Es wird **keinerlei Haftung** übernommen – weder für Schäden an der
> Therme, der Heizungsanlage, dem Gebäude oder sonstigem Eigentum noch für
> Personen-, Folge- oder Vermögensschäden (z. B. Frostschäden, Wasserschäden,
> Ausfall der Heizung, erhöhter Energieverbrauch). Nachbau, Einbau und Betrieb
> erfolgen ausschließlich auf eigene Verantwortung. Das Projekt steht in keiner
> Verbindung zu Vaillant; Markennamen dienen nur der Beschreibung der
> Kompatibilität.

**Eingebaute Sicherungen:**
- **Fail-safe in der Hardware:** Läuft der ESP nicht (kein Strom, Neustart,
  noch nicht geflasht), sperrt der Optokoppler. Klemme 7 bleibt bei etwa 20 V,
  und die Therme heizt nach ihrem eigenen Drehknopf. Hängt dagegen die Firmware,
  während die PWM weiterläuft, bleibt der letzte Pegel stehen – das erkennt die
  Schaltung nicht. Die Obergrenze setzt dann weiter der Drehknopf der Therme.
- **Notbetrieb in der Firmware:** Fällt der eigene Raumfühler aus, fährt der
  Regler eine feste Vorlauftemperatur („Notbetrieb Vorlauf“, 45 °C). Bekommt er
  in der Betriebsart „Heizkörper-Anforderung“ 15 Minuten lang keine Daten aus
  Home Assistant, meldet er „Notbetrieb aktiv“ und regelt nach dem eigenen
  Raumfühler weiter.

## 3. Platine bestellen und bestücken

Die Schaltung ist in allen drei Varianten gleich ([Schaltplan](#schaltung)):

| Variante | Ordner | Beschreibung |
| --- | --- | --- |
| **A – Platine zum Selbstlöten (empfohlen)** | [`pcb-tht/`](pcb-tht/) | Nur die Leiterplatte bei JLCPCB o. ä. fertigen lassen (Gerber-ZIP liegt bei). Alle Bauteile bedrahtet, nur zwei Kondensatoren als SMD 1210 mit Handlöt-Pads. **Aufgebaut und im Betrieb.** |
| B – Platine mit SMD-Bestückung | [`pcb/`](pcb/) | Komplett bei JLCPCB bestückt (BOM/CPL im JLCPCB-Format). Bequemer, aber teurer. |
| C – Lochraster | [`lochraster/`](lochraster/) | 70 × 50 mm Lochrasterplatine mit Bestückungs- und Verdrahtungsplan. Ein Skript prüft alle Verbindungen. |

| THT-Platine (oben) | SMD-Variante | Lochraster (Lötseite) |
| --- | --- | --- |
| ![](pcb-tht/fertigung/jlcpcb-oben.png) | ![](pcb/fertigung/render-schraeg.png) | ![](lochraster/layout-loetseite.png) |

**Teile:** Alle bei **Reichelt**, den ESP32-C3 SuperMini z. B. bei Blinkyparts
oder AliExpress. Bestelllisten mit Links:
[Variante A](pcb-tht/Einkaufsliste.md) · [Variante B](Einkaufsliste.md) ·
[Variante C](lochraster/README.md#einkaufsliste). Kosten Ende 2026 für Variante A: etwa
57 € bei Reichelt, ca. 5 € für den ESP, ein paar Euro für 5 Leiterplatten.

**Bestücken und prüfen:**
1. Einbaurichtungen stehen in [pcb-tht/README.md](pcb-tht/README.md) bzw.
   [lochraster/README.md](lochraster/README.md).
2. **Ohne Therme testen:** etwa 24 V an Klemme 8/9 (Labornetzteil, Strom auf
   100 mA begrenzen). Erwartet: +V ca. 23 V, +9V 9 V, 5 V am ESP.
3. **Peripherie anschließen:**

   | Teil | Anschlüsse |
   | --- | --- |
   | E-Paper Waveshare 2,9" V2 (8-polig) | DIN GPIO6, CLK GPIO4, CS GPIO7, DC GPIO5, RST GPIO10, BUSY GPIO1 |
   | Sensor SHT31-D | SDA GPIO8, SCL GPIO9 – **nach Beschriftung verdrahten, nicht nach Position** |
   | Drehgeber EC11 mit Taster | A GPIO21, B GPIO20, Taster GPIO0 |

   Ein falsch angeschlossener Sensor kann den Start des ESP verhindern (GPIO8/9
   sind Boot-Pins). Die Therme heizt dann nach Drehknopf (Fail-safe).

## 4. Firmware flashen und WLAN einrichten

1. **Browser-Flasher öffnen:**
   **https://the-blackjack.github.io/vaillant-789-thermostat/**
   (Chrome oder Edge am Computer).
2. ESP32-C3 per USB-C anstecken, **„Mit Browser flashen“** klicken, den Port
   wählen (meist „USB JTAG/serial debug unit“).
3. Nach dem Flashen fragt der Assistent nach dem **WLAN**. Eintragen, fertig.
4. Alternativ ohne USB: Mit dem Handy den Hotspot **`Vaillant-789 Fallback`**
   wählen, im Browser `192.168.4.1` öffnen und das WLAN eintragen.

Spätere Versionen installierst du direkt in Home Assistant über die
Update-Entität **„Firmware“** des Geräts.

## 5. In Home Assistant übernehmen

1. Home Assistant meldet unter *Einstellungen → Geräte & Dienste* ein
   **neues ESPHome-Gerät** („Vaillant Thermostat“). **Hinzufügen** klicken.
2. Einen Bereich wählen (z. B. Flur), fertig.
3. Optional: Das Gerät erscheint auch im ESPHome Device Builder als
   „übernehmbar“ (*Adopt*). Dort setzt du auf Wunsch einen eigenen
   Verschlüsselungsschlüssel und passt Pins an.

Die Option „Erlaube dem Gerät, Home-Assistant-Aktionen auszuführen“ wird
**nicht** gebraucht. Sollwerte vom Display schickt der Regler als Ereignis,
das Blueprint setzt sie.

## 6. Blueprint importieren und Thermostate auswählen

Nur nötig, wenn du smarte Heizkörperthermostate hast. Ohne sie nutzt du die
Betriebsart „Raumregelung“ und kannst diesen Schritt überspringen.

1. **Import-Link:**
   [![Blueprint importieren](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FThe-BlackJack%2Fvaillant-789-thermostat%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fvaillant_789_regler.yaml)
2. *Einstellungen → Automationen & Szenen → Blueprints →
   „Vaillant 7-8-9 Regler – Heizkörper“ → Automation erstellen.*
3. Im Formular auswählen:

   | Feld | Was |
   | --- | --- |
   | Regler – Heizkörper-Anforderung | die Zahl „Heizkörper-Anforderung“ deines Reglers |
   | Regler – Raum-Plätze | „Raum 1“ … „Raum 4“, **in dieser Reihenfolge** |
   | Heizkörperthermostate | alle Thermostate, die Wärme anfordern dürfen (beliebige Marke). Die ersten vier erscheinen auf dem Display. |
   | Raumfühler (optional) | externe Temperatursensoren. Liegt einer im **selben Bereich** wie ein Thermostat, gilt sein Wert als Ist-Temperatur. |

4. Speichern. Auf dem Display (Doppelklick → Raumseite) stehen jetzt die Räume
   mit ihrem **Bereichsnamen**.

## 7. Kalibrieren

Einmalig, direkt an der Therme. Alle Werte stehen auf der Geräteseite unter
*Konfiguration* und werden dauerhaft gespeichert. Du brauchst ein Multimeter.

1. **PWM → Spannung:**
   - Betriebsart **„Pegel manuell (Kalibrierung)“** wählen.
   - **„Kalibrierung: PWM-Pegel manuell“** auf **50 %**, Spannung zwischen
     Klemme 7 und 9 messen → in **„Kalibrierung: Spannung bei Pegel 50 %“**.
   - Dasselbe mit **85 %** → **„Kalibrierung: Spannung bei Pegel 85 %“**.
2. **Spannung → Vorlauf (Kennlinie der Therme):**
   - Die Therme zeigt den Sollwert, den sie aus Klemme 7 errechnet, im
     Diagnosemodus an. Bei atmoTEC/turboTEC: **„i“ und „+“ gleichzeitig**
     drücken, mit „+“/„–“ zu **d.09** blättern (Anleitung deiner Therme prüfen).
   - In „Pegel manuell“ zwei Pegel einstellen, z. B. **60 %** und **80 %**, und
     jeweils Klemme 7 messen und d.09 ablesen.
   - Den niedrigen Punkt in **„Kalibrierung: Spannung/Vorlauf unterer Punkt“**,
     den hohen in **„… oberer Punkt“** eintragen. Für Vorläufe über dem oberen
     Punkt rechnet die Firmware nicht weiter, der obere Punkt sollte also
     mindestens „Raumregelung Vorlauf max“ erreichen.
3. **„Kalibrierung: Spannung Heizung aus“:** etwa 0,5 V unter der Spannung, bei
   der die Therme nicht mehr heizt (bei mir 10,1 V → 9,6 V).
4. **„Kalibrierung: Temperatur-Offset“:** Eigenerwärmung im Gehäuse ausgleichen,
   mit einem Referenzthermometer vergleichen.
5. **Vorlaufgrenzen:** **„Raumregelung Vorlauf min/max“**. Bei einer
   Heizwerttherme (wie der atmoTEC) den Vorlauf nicht zu niedrig wählen
   (Kondensat), z. B. 45–75 °C.
6. Betriebsart zurückstellen.

## 8. Betriebsarten und Bedienung

| Betriebsart | Was passiert |
| --- | --- |
| **Aus** | Klemme 7 auf „Heizung aus“. |
| **Raumregelung** | PID-Regler nach dem eigenen Raumfühler. In HA ein normales Thermostat („Heizung“). Wärmebedarf 0–100 % → Vorlauf zwischen min und max. |
| **Vorlauf manuell** | feste Vorlauftemperatur („Vorlauf-Soll manuell“). |
| **Pegel manuell (Kalibrierung)** | PWM-Pegel direkt vorgeben, siehe [Kalibrieren](#7-kalibrieren). |
| **Heizkörper-Anforderung** | braucht das [Blueprint](#6-blueprint-importieren-und-thermostate-auswählen). Die Therme heizt nur, wenn mindestens ein Heizkörper um „Heizkörper: Anforderung ab“ (0,3 K) unter seinem Soll liegt. Vorlauf gleitend, „max“ ab „Heizkörper: Vorlauf max ab Abweichung“ (2 K). Ohne Daten aus HA regelt der Regler nach dem eigenen Fühler. |

**Abwesend (Eco)** (Schalter in HA oder Taste 2 s): alle Räume auf die
„Eco-Temperatur“ (17 °C), Vorlauf nur „min“. Beim Ausschalten bekommen die Räume
ihre alten Sollwerte zurück. Automatisch beim Verlassen der Wohnung z. B. mit
einer Automation auf `zone.home` (Anzahl Personen = 0 → einschalten).

**Sommerbetrieb** (Schalter in HA): schaltet alle Heizkörper aus und gibt der
Therme keine Heizanforderung mehr – Warmwasser läuft normal weiter. Beim
Ausschalten gehen genau die Heizkörper wieder an, die vorher an waren.
Frostschutz: fällt die Temperatur am Regler unter 8 °C (Substitution
`frostschutz`), heizt die Therme trotzdem mit „Vorlauf min“.
Automatisch nach Wetter: im Blueprint unter „Sommerbetrieb nach Wetter“ den
Schalter und eine Wetter-Entität wählen. Jeden Morgen (Prüfzeit) wird das
Tagesmittel aus Höchst- und Tiefstwert der Vorhersage gebildet: ein, wenn es
heute und an den nächsten Tagen (Standard 3) über 16 °C liegt, aus, wenn es
heute unter 13 °C liegt. Grenzen und Tage sind im Blueprint einstellbar.

**Bedienung am Gerät:**

| Aktion | Hauptseite | Raumseite |
| --- | --- | --- |
| Drehen | „Heizkörper-Anforderung“: alle Räume ±0,5 K, sonst eigener Sollwert | Sollwert des markierten Raums (ist er aus: einschalten) |
| Kurz drücken | Boost: 30 min voller Vorlauf, an/aus | nächster Raum |
| Lang drücken (2 s) | Abwesend (Eco) an/aus | markierten Heizkörper ein/aus |
| Doppelklick | zur Raumseite | zurück |

Die Raumseite zeigt bis zu 4 Räume, `*` = fordert Wärme an, „aus“ = Heizkörper
ausgeschaltet. Nach 30 s ohne
Bedienung springt die Anzeige zurück.

![Display-Simulation](display-sim.png)

## 9. Dashboard-Karte einfügen

[examples/dashboard-karte.yaml](examples/dashboard-karte.yaml) ist ein fertiger
Abschnitt für ein Sections-Dashboard: Betriebsart, Therme (nur bei
„Raumregelung“), Vorlauf-Soll mit Verlauf, Wärmebedarf, Abwesend, eine Liste
der Heizkörper, die Wärme anfordern, und Badges für Status und Notbetrieb.

*Dashboard bearbeiten → Abschnitt hinzufügen → ⋮ → Im Code-Editor bearbeiten*,
Inhalt einfügen und `vaillant_thermostat` durch den Namen deines Geräts
ersetzen (steht in den Entitäts-IDs).

## 10. Fehlersuche

| Symptom | Ursache / Abhilfe |
| --- | --- |
| **„Notbetrieb aktiv“** | In „Heizkörper-Anforderung“: seit 15 min keine Daten aus HA. Läuft die Blueprint-Automation? Ist sie aktiviert, und sind die richtigen Regler-Entitäten gewählt? Sonst: eigener Raumfühler ausgefallen (Raumtemperatur „unbekannt“), Verkabelung prüfen. |
| **Vorlauf-Soll „unbekannt“** | Normal, wenn keine Wärme angefordert wird: Klemme 7 steht auf „Heizung aus“. |
| **Raumseite: „Keine Räume“** | Blueprint noch nicht eingerichtet oder „Raum-Plätze“ nicht gewählt. |
| **Drehrad am Regler ändert die Heizkörper nicht** | Blueprint-Automation aktiv? Trace der Automation ansehen (Auslöser „sollwert“). |
| **Therme heizt wärmer/kälter als „Vorlauf-Soll aktiv“** | Kennlinie [kalibrieren](#7-kalibrieren), mit d.09 vergleichen. Drehknopf der Therme ganz aufdrehen (er begrenzt nach oben). |
| **Kein WLAN, „Auth Expired“** | ESP32-C3 SuperMini mit schwacher Antenne: Die Firmware setzt schon `output_power: 8.5dB`. Gerät näher an den Router oder WLAN-Passwort prüfen. |
| **ESP startet nicht, Klemme 7 ≈ 20 V** | Fail-safe, Firmware läuft nicht. Häufig: Sensor an GPIO8/9 falsch angeschlossen. |
| **Display griesselig** | Ältere 8-polige 2,9"-V2-Module brauchen `model: 2.90inv2-r2` (ist eingestellt). Neuere Module ggf. `2.90inv2` ([selbst kompilieren](#selbst-kompilieren)). |
| **Werte prüfen** | Geräteseite in HA: „Steuerspannung Klemme 7 (Soll)“, „PWM-Pegel“, „Wärmebedarf“, „Heizkörper-Anforderung“, „Raum 1…4“. |

---

## Schaltung

Schaltplan als PDF: [pcb-tht/fertigung/schaltplan.pdf](pcb-tht/fertigung/schaltplan.pdf)

```
VERSORGUNG (aus Klemme 8, Masse = Klemme 9 = ESP-GND)
  Kl.8 ─►|─ D1 1N5819 ─┬─ +V (ca. 23 V) ─ C1 100µF ─ GND
                       ├─ U2 78L09 ─ +9V  (C3 am Eingang, C4 100n am Ausgang)
                       └─ R7 100Ω ─┬─ C7 220µF ─ GND
                                   └─ U4 TRACO TSR 0.5-2450 ─┬─ C8 1000µF ─ GND
                                                             └─ ESP32-C3 SuperMini „5V“
STEUERUNG KLEMME 7 (fail-safe: ESP aus → Opto aus → +9 V am Tiefpass → Klemme 7 frei)
  GPIO3 ─ R1 330Ω ─ PC817 (Anode)            PC817 Kathode, Emitter ─ GND
  PC817 Kollektor ─ R2 10k ─ +9V
  PC817 Kollektor ─ R3 100k ─┬─ LM358 IN+
                             └─ C5 4,7µF X7R (kein Elko) ─ GND
  LM358 IN− ─ R4 100k ─ GND,  IN− ─ R5 120k ─ OUT   → Verstärkung 2,2
  Kl.7 ─ R6 220Ω ─►|─ LM358 OUT   (D2 1N4148, Kathode zum OPV)
```

- **PWM und Optokoppler:** PWM 500 Hz, der Optokoppler zieht einen 9-V-Pegel
  taktweise auf Masse. Der RC-Tiefpass macht daraus 0–9 V.
- **OPV:** verstärkt mit Faktor 2,2 auf 0–19,8 V und zieht Klemme 7 über die
  Diode herunter. Hochziehen kann er die Klemme nicht.
- **Strombedarf:** im Mittel 12–15 mA aus Klemme 8.

## Gehäuse (3D-Druck)

![Front](druck/front-ansicht.png)

![Druckteile](druck/uebersicht.png)

**Druckdateien (STL, direkt herunterladen)** – auch auf [Printables](https://www.printables.com/model/1935470):

| Teil | Datei | Druck |
| --- | --- | --- |
| Rückplatte | [vaillant-789-back.stl](https://github.com/The-BlackJack/vaillant-789-thermostat/raw/main/druck/vaillant-789-back.stl) | flach, Wandseite nach unten |
| Front | [vaillant-789-front.stl](https://github.com/The-BlackJack/vaillant-789-thermostat/raw/main/druck/vaillant-789-front.stl) | Sichtseite nach unten (liegt so in der Datei), keine Stützen |
| Drehknopf | [vaillant-789-knob.stl](https://github.com/The-BlackJack/vaillant-789-thermostat/raw/main/druck/vaillant-789-knob.stl) | Öffnung nach unten |

### Optimierte Version mit Halterungen (noch nicht probegedruckt)

![Optimiertes Gehäuse](druck-optimiert/ansicht.png)

Gleiche Außenmaße, Wandlöcher und Platinenlöcher wie oben, dazu Halterungen für
Display und Sensor, mehr Zuluft und Schrägen statt Überhängen. Bisher nur am
3D-Modell geprüft. Wer auf Nummer sicher gehen will, nimmt die Dateien oben.

| Teil | Datei | Druck |
| --- | --- | --- |
| Alles zusammen | [gehaeuse-komplett.3mf](https://github.com/The-BlackJack/vaillant-789-thermostat/raw/main/druck-optimiert/gehaeuse-komplett.3mf) | alle Teile auf dem Druckbett angeordnet |
| Rückplatte | [rueckplatte.stl](https://github.com/The-BlackJack/vaillant-789-thermostat/raw/main/druck-optimiert/rueckplatte.stl) | 1× |
| Front | [front.stl](https://github.com/The-BlackJack/vaillant-789-thermostat/raw/main/druck-optimiert/front.stl) | 1×, Sichtseite nach unten |
| Drehknopf | [drehknopf.stl](https://github.com/The-BlackJack/vaillant-789-thermostat/raw/main/druck-optimiert/drehknopf.stl) | 1× |
| Displayklammer | [displayklammer-4x-drucken.stl](https://github.com/The-BlackJack/vaillant-789-thermostat/raw/main/druck-optimiert/displayklammer-4x-drucken.stl) | 4× |

- **Druck:** Die Teile liegen schon richtig herum, Stützen sind nicht nötig.
- **Zusätzlich nötig:** sechs Schrauben M2×6, vier für die Displayklammern und
  zwei für den Sensor. Sie schneiden sich ihr Gewinde selbst.
- **Display:** Die Klammern rechnen mit 2,7 mm Gesamtdicke (Glas und Platine).
  Sitzt es locker, einen Streifen Schaumstoff unter die Klammern legen.
- **Sensor:** Adafruit SHT31-D (2857), mit oder ohne STEMMA-QT-Buchsen.
- **Anpassen:** Die `.scad` erzeugt nur die Version oben, nicht diese.

### Maße und Montage

![Maßbild](gehaeuse-massbild.png)

- **Modell:** parametrisch in OpenSCAD,
  [vaillant-789-gehaeuse.scad](vaillant-789-gehaeuse.scad), 150 × 100 × 36 mm.
  Fertige STLs in [`druck/`](druck/): Rückplatte (Langlöcher an den Positionen
  der calorMATIC-Halterung, Haken oben zum Einhängen), Front mit Displayfenster,
  belüfteter Sensorkammer, verrundeten Kanten und eingeprägtem Hunde-Logo
  ([tools/logo_svg.py](tools/logo_svg.py) erzeugt `logo-hund.svg`), Drehknopf
  mit Schürze, die Mutter und Gewinde abdeckt.
- **Verschraubung:** ruthex-Gewindeeinsätze, M2 für die Platine, M3 für Front
  und Rückplatte. Maße oben in der `.scad` als Parameter.
- **Material:** PETG oder ASA (PLA wird in Heizungsnähe weich). 0,2 mm
  Schichthöhe, 3 Wände, 20 % Füllung.
- **Wandmontage:** Wandschrauben 110 mm waagerecht auseinander (links
  senkrechtes, rechts waagerechtes Langloch, je ±7 mm). Andere Halterung:
  `screw_ur` und `screw_ll` in der `.scad` ändern; das Maßbild erzeugt
  [tools/massbild.py](tools/massbild.py) aus der `.scad`.
- **Montage:** Front oben an den Haken der Rückplatte einhängen, unten an die
  Wand schwenken, mit zwei M3-Schrauben von unten sichern.

## Selbst kompilieren

Wer Pins, Sensor oder Display ändern will:

1. [secrets.example.yaml](secrets.example.yaml) nach `secrets.yaml` kopieren und
   ausfüllen.
2. [beispiel.yaml](beispiel.yaml) im ESPHome Device Builder oder per
   `esphome run beispiel.yaml` bauen.
3. Board und Pins stehen als Substitutionen oben in
   [vaillant-regler.yaml](vaillant-regler.yaml) und lassen sich in
   `beispiel.yaml` überschreiben. Sensor SHT40 statt SHT31-D: `sht3xd` → `sht4x`.

Die GitHub-Action [.github/workflows/firmware.yml](.github/workflows/firmware.yml)
baut bei jedem Tag `v*` die Factory-Firmware, hängt `.factory.bin` und
`.ota.bin` an das Release und aktualisiert den Browser-Flasher.

## Ordnerstruktur

```
vaillant-regler.yaml          ESPHome-Firmware (Paket mit der ganzen Regelung)
vaillant-regler-factory.yaml  Build für den Browser-Flasher (ohne Zugangsdaten)
beispiel.yaml                 eigener Build mit secrets.yaml
secrets.example.yaml          Vorlage für die Zugangsdaten
blueprints/automation/        Home-Assistant-Blueprint (Heizkörper ↔ Regler)
examples/                     Dashboard-Karte
docs/                         Browser-Flasher (GitHub Pages)
.github/                      Firmware-Build, Formular „Kompatibilität melden“
vaillant-789-gehaeuse.scad    Gehäuse (OpenSCAD), STLs in druck/
druck-optimiert/              Gehäuse mit Display- und Sensorhalterung (STL, 3MF)
tools/display_sim.py          erzeugt display-sim.png aus dem Display-Code
pcb-tht/  pcb/  lochraster/   Hardware-Varianten A, B, C
Einkaufsliste.md              Bestellliste für Variante B (A: pcb-tht/Einkaufsliste.md)
CHANGELOG.md                  Änderungen und Umstieg von älteren Versionen
```

## Ähnliche Projekte

- [C3rb3rus2050/vaillant-789-esp](https://github.com/C3rb3rus2050/vaillant-789-esp):
  ESP8266 mit MQTT/Node-RED an einer Vaillant thermoblock VCW A 182 E. Dort ist
  die Klemmenbelegung andersherum (24 V an Klemme 7, Stellsignal an Klemme 8),
  der Regler erzeugt die Steuerspannung selbst. Mit Messreihe Spannung →
  Vorlauftemperatur, die gut zu der Kennlinie oben passt.
- [ebusd](https://github.com/john30/ebusd): für neuere Vaillant-Thermen mit eBUS.

## Lizenz

[MIT](LICENSE). Nutzung, Nachbau und Änderung sind ausdrücklich erwünscht. Die
KiCad-Bibliotheksteile unterliegen der KiCad-Bibliothekslizenz (CC-BY-SA 4.0
mit Ausnahme für erzeugte Platinen).
