<p align="center"><img src="custom_components/contrail/brand/logo@2x.png" alt="contrail.flights" width="420"></p>

# contrail.flights für Home Assistant

Integration für die LED-Flugzeug-Anzeige **[contrail.flights](https://contrail.flights)**: steuern, Flugdaten als Sensoren nutzen und eigene Meldungen aufs Panel schicken – komplett lokal, ohne Cloud und ohne MQTT-Broker.

*English summary below.*

## Funktionen

| Entität | Wozu |
|---|---|
| **Licht** | Panel an/aus, Helligkeit |
| **Auswahl „Seite“** | Flüge, Radar, Uhr & Wetter, Smart Home, Musik, Lichteffekte |
| **Knopf „Nächste Seite“** | eine Seite weiterschalten |
| **Schalter** | Seiten Flüge / Radar / Uhr / Smart Home im Wechsel, „Über dir!“-Hinweis |
| **Auswahl Musik / Lichteffekte** | aus, im Wechsel, Vorrang |
| **Sensoren** | Flüge in der Nähe, Flugnummer, Airline, Flugzeug, Route, Höhe, Entfernung, angezeigte Seite |
| **Binärsensor „Flugzeug über dir“** | an, solange der Hinweis läuft |
| **Ereignis „Überflug“** | bei jedem „Über dir!“ – ideal als Auslöser |
| **Ereignis „Besonderer Flug“** | Notfall, Regierung, Militär, Sonderlackierung, seltener Typ … (ab Firmware 0.32.0) – mit `category`, `callsign`, `label`, `model` |
| **Firmware** | zeigt an, wenn neuere Firmware bereitliegt |

Dazu die Aktion **`contrail.notify`**: eine Meldung mit Symbol, Titel und Farbe auf dem Panel.

### Smart-Home-Seite

Eigene Seite auf dem Panel mit Werten aus Home Assistant – z. B. PV-Leistung, Temperaturen, Türen und Fenster, Müllabfuhr:

1. **Einstellungen → Geräte & Dienste → contrail → Konfigurieren**: die gewünschten Entitäten auswählen (höchstens 32). Home Assistant schickt ihre Zustände ab dann automatisch an den Tracker.
2. Auf dem Tracker **Layout bearbeiten → Smart Home**: Werte, Namen, Symbole, Texte und eine Uhrzeit frei platzieren – mit Live-Vorschau. Farben können wechseln, wenn ein Wert über/unter einer Grenze liegt oder einen bestimmten Zustand hat (z. B. Tür „on“ → rot).
3. **Speichern** – die Seite läuft dann im Wechsel mit Flügen, Radar und Uhr (Schalter „Seite Smart Home“).

## Voraussetzungen

- contrail-Firmware **0.26.0** oder neuer (Smart-Home-Seite ab **0.27.0**)
- Home Assistant **2025.2** oder neuer (Logo in der Oberfläche ab **2026.3**)
- Tracker und Home Assistant im selben Netzwerk

## Installation über HACS

1. HACS öffnen → ⋮ → **Benutzerdefinierte Repositories**
2. `https://github.com/contrailflights/ha-contrail` eintragen, Typ **Integration** → Hinzufügen
3. „contrail.flights“ suchen → **Herunterladen** → Home Assistant neu starten
4. Der Tracker wird automatisch gefunden: **Einstellungen → Geräte & Dienste → „Entdeckt“ → contrail → Konfigurieren**.
   Falls nicht: **Integration hinzufügen → contrail.flights** und die Adresse eingeben (z. B. `contrail.local` oder die IP).

## Beispiele

**Meldung, wenn die Waschmaschine fertig ist**
```yaml
action: contrail.notify
data:
  device_id: <dein Tracker>
  title: Haushalt
  message: Waschmaschine fertig
  icon: wash
  color: [79, 216, 255]
  duration: 15
```

**Panel nachts aus, morgens an**
```yaml
triggers:
  - trigger: time
    at: "23:00:00"
actions:
  - action: light.turn_off
    target:
      entity_id: light.contrail_xxxx
```

**Handy-Nachricht bei jedem Überflug**
```yaml
triggers:
  - trigger: state
    entity_id: event.contrail_xxxx_uberflug
actions:
  - action: notify.mobile_app_dein_handy
    data:
      message: "{{ trigger.to_state.attributes.callsign }} fliegt gerade über dich"
```

**Handy-Nachricht bei besonderen Flügen**
```yaml
triggers:
  - trigger: state
    entity_id: event.contrail_xxxx_besonderer_flug
actions:
  - action: notify.mobile_app_dein_handy
    data:
      message: >-
        Besonderer Flug: {{ trigger.to_state.attributes.callsign }}
        {{ trigger.to_state.attributes.label or trigger.to_state.attributes.model }}
        ({{ trigger.to_state.attributes.category }})
```
`category` ist einer der Werte `emergency`, `government`, `military`, `police_rescue`, `historic`, `special`, `special_livery`, `rare_type`, `first_type`.

Symbole für Meldungen: `info`, `bell`, `warn`, `door`, `window`, `wash`, `rain`, `trash`, `mail`, `power`, `car`, `home`, `check`, `thermo`.

## Hinweise

- Die Integration fragt den Tracker alle 5 Sekunden ab. Helligkeit, die über Home Assistant gesetzt wird, bleibt nach einem Neustart erhalten.
- Firmware-Updates installiert der Tracker selbst (automatisch oder über seine Weboberfläche).

---

## English summary

Local Home Assistant integration for **contrail.flights** LED flight displays: light (on/off, brightness), page select, switches for pages and the overhead alert, flight sensors, an *overhead* event entity, a *special flight* event entity (emergency, government, military, special livery, rare type …; firmware 0.32.0+), a firmware update entity, the action `contrail.notify` to show messages with an icon on the panel, and a *smart home page*: pick entities in the integration options and lay them out freely in the tracker's layout editor. Install via HACS as a custom repository (type *Integration*); trackers are discovered automatically via Zeroconf. Requires tracker firmware 0.26.0+ and Home Assistant 2025.2+ (the logo shows from 2026.3).
