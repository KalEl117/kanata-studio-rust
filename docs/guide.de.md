# Bedienung und Datenmodell

Jede verfügbare Taste lässt sich direkt per Klick auswählen, ohne einen Entwurf oder Verlaufseintrag zu erzeugen. Erst eine geänderte Ausgabe, ein Tap Hold oder ein Makro fügt eine bisher fehlende Taste zur gemeinsamen Tastenliste und allen Ebenen hinzu. Hinzufügen und erste Belegung bilden einen einzigen Schritt für Rückgängig/Wiederherstellen; die Auswahl bleibt dabei erhalten. Die anderen Ebenen starten mit Durchlassen (`_`). Erst Testen oder Speichern ändert die aktive Konfiguration.

Die Tastatur und das Bearbeitungspanel unterscheiden normale Funktion, eigene Belegung und von der Basis übernommene Belegung. Normale Tasten sind genauso gut lesbar und auswählbar wie konfigurierte Tasten. Bei Durchlassen zeigt der Editor die Belegung der ersten Basis als Vorschau und benennt deren Herkunft; zur Laufzeit folgt die Ausgabe der tatsächlich aktiven Basis.

Tasten mit Änderungen gegenüber der gespeicherten Belegung erhalten im Layout eine goldene Kontur und einen Punkt. Beim Darüberfahren zeigt „Vorher (gespeichert) → Nachher (Entwurf)“ die alte und neue Ausgabe, einschließlich Tipp-/Halteaktionen. Neue Tasten und neue Ebenen werden kenntlich gemacht. Änderungen an einer übernommenen Basisbelegung sind auch auf durchlassenden Ebenen sichtbar. Rückgängig und Speichern aktualisieren die Markierungen; Kommentare und reine Formatierung erzeugen keine Tastenmarkierung.

Tippen/Halten-Belegungen zeigen direkt auf jeder Taste zwei konkrete Zeilen, etwa „Tippen: Esc“ und „Halten: special wechseln“. Temporär gehaltene Ebenen werden als „special halten“ unterschieden. Eingebettete Aktionen und die Basisvorschau erhalten dieselben Beschriftungen. Ein Hinweis beim Darüberfahren zeigt längere Beschriftungen vollständig.

Die Ausgabeauswahl verwendet gültige, groß-/kleinschreibungsabhängige Kanata-Tastennamen auch für Sonderzeichen und Kombinationen mit Umschalt/AltGr. Auf deutschem Layout bedeutet `Slash` die physische Minus-Taste und `Minus` die ß-Taste.

Rust verwaltet die ausgewählte Taste und Ebene. Das geparste Dokument bleibt bei Auswahländerungen im Speicher. Die Oberfläche liest vorbereitete Aktionen, Beschriftungen und Aktionsdetails; mehrere Zugriffe auf dieselben Felder lösen kein erneutes Parsen aus. Dokument, Auswahl, Aktionen, Farben, Status und Countdown haben getrennte Änderungssignale. Die Tastaturansicht wird dadurch bei einem Statuswechsel oder Countdown-Schritt nicht neu aufgebaut.

Die regelmäßige Layout-/Geräte-/Theme-Abfrage läuft außerhalb des GUI-Threads. Die erste Erkennung erfolgt vor dem Öffnen des Fensters. Die automatische Anzeige berücksichtigt die Gerätefilter der geöffneten Kanata-Konfiguration: unter den bearbeiteten Tastaturen wird USB vor anderen externen Tastaturen und dann vor der internen Tastatur bevorzugt. An- und Abstecken aktualisiert Hauptfenster und geöffnetes Omarchy-Popup, ohne Entwürfe oder die ausgewählte Ebene zu verlieren. Ausgenommene Geräte bleiben mit ihrem Status sichtbar. Sind nur ausgenommene Tastaturen angeschlossen, wird keine erfundene bearbeitbare Tastatur angezeigt.

Beide Oberflächen verwenden dasselbe Layoutmodell (`ui/KeyboardModel.js`). ThinkPad, 100%-Tastatur und TKL sind auswählbar; Deutsch, Englisch US und Englisch UK bleiben als manuelle Anzeige verfügbar. ANSI-Enter liegt in der mittleren Buchstabenreihe, ISO-Enter belegt zwei Reihen, und Navigation/Nummernblock erscheinen auch im Popup. Die Sprachwahl macht eine externe Tastatur nicht mehr zur Laptop-Tastatur. Hyprlands normalisierte Gerätenamen und der aktive Sprachindex werden berücksichtigt. Die aufgedruckte Sprache, frei programmierte Firmware-Belegungen und die genaue Bauform unbekannter Tastaturen können nicht zuverlässig aus HID-Tastencodes ermittelt werden; bei abweichender Bauform die manuelle Auswahl verwenden. Bekannte Firmware-Namen wie Adv360 Pro werden nicht anhand ihrer möglichen Nummernblock-Ausgaben als 100%-Tastatur klassifiziert.

Die Layout-Auswahl unter `~/.config/kanata-studio-rust/settings.json` ändert nur die Anzeige, nicht die Gerätefilter. Weitere Einstellungen in dieser Datei bleiben erhalten. Die Sprach- und Panel-Einstellungen der Oberfläche bleiben in Qt.

### Gewöhnliche Tastaturen automatisch erfassen, Firmware-Tastatur ausnehmen

Kanata selbst übernimmt das An- und Abstecken auch bei geschlossenem Studio. Für beispielsweise eine Advantage360 Pro lässt sich die feste Positivliste durch folgende Optionen in der bestehenden `defcfg` ersetzen (andere Optionen beibehalten):

```lisp
linux-device-detect-mode keyboard-only
linux-continue-if-no-devs-found yes
linux-dev-names-exclude ("Adv360 Pro Keyboard" "Adv360 Pro")
```

`linux-dev` und `linux-dev-names-include` müssen für diese automatische Auswahl entfernt werden. Kanata vergleicht vollständige Gerätenamen; weitere Firmware-Tastaturen müssen mit ihrem tatsächlichen Namen ergänzt werden. Es gibt kein allgemeines HID-Merkmal, das alle programmierbaren Tastaturen identifiziert. Die Erkennung bekannter Firmware-Namen im Studio ist ein Anzeigehinweis, keine selbstständige Änderung der aktiven Konfiguration. Die Optionen sind im [Kanata-Konfigurationshandbuch](https://github.com/jtroo/kanata/blob/v1.12.0/docs/config.adoc#linux-only-linux-dev-names-exclude) beschrieben. Nach Änderungen der Gerätefilter Kanata neu starten; ein Reload allein genügt nicht. `keyboard-only` nimmt kombinierte Maus-/Tastatur-Schnittstellen aus; falls eine echte Tastatur nur so eine Schnittstelle anbietet, ist eine ausdrückliche Geräteauswahl nötig.

Kommentare und unberührte Dateibereiche bleiben erhalten. Beim Umbenennen werden direkte Ebenenverweise angepasst. Ebenen mit verbleibenden direkten Verweisen können nicht gelöscht werden. Indirekte Verweise über Variablen oder Alias-Konstruktionen benötigen die abschließende Kanata-Prüfung.

Mit `deflayermap` definierte Ebenen erscheinen in Dateireihenfolge zusammen mit `deflayer`-Ebenen. Ausdrückliche Zuordnungen haben Vorrang vor `_`/`___`; nicht zugeordnete Tasten sind wie in Kanata durchlässig. Im Tasteneditor ersetzt eine Änderung bei einer Taste mit eigener Zuordnung nur deren Aktion; sonst wird ein Eintrag `Taste Aktion` an die Map angehängt. Der Fallback `_`/`___` wird nie verändert, weil er auch für andere Tasten gilt. Map-Ebenen lassen sich umbenennen, löschen und als neue Map-Ebene kopieren. Neue physische Tasten erhalten in einer Map-Ebene nur dann einen Eintrag, wenn sie dort eine Aktion bekommen.

## Speichern und Testmodus

Prüfen verwendet eine temporäre Datei im Konfigurationsverzeichnis und begrenzt die Laufzeit des Kanata-Prozesses. Speichern schreibt atomar mit den bisherigen Dateirechten. Externe Änderungen werden erkannt; schlägt der Neustart des Dienstes fehl, wird die ursprüngliche Datei wiederhergestellt.

Der 30-Sekunden-Test läuft in einem eigenen Prozess. Ablauf, Abbruch und Wiederherstellung nach einer Unterbrechung liegen in Rust. `kanata-studio-rust-recover.service` verwendet `~/.local/state/kanata-studio-rust/preview`, läuft vor `kanata.service` und startet den Launcher mit `--recover-preview`. Die Diensteinrichtung wird nur bei Änderungen oder einer vorherigen unvollständigen Einrichtung wiederholt. Auf unterbrochene Tests wird bei jedem normalen Start geprüft.

Nach einer Wiederherstellung beim App-Start lädt der Editor die wiederhergestellte Datei neu. Extern veränderte Dateien werden nicht überschrieben; die Wiederherstellungsdaten bleiben zur Klärung erhalten. Während eines Tests oder beim Speichern sollte keine andere Studio-Version dieselbe Datei bearbeiten.
