# Kanata Studio Rust

[English](README.md)

Grafischer Editor für vorhandene Kanata-Konfigurationen mit Rust-Kern,
Qt-Quick-App und einem Omarchy-Plugin. Die Mini-Tastatur im Bar-Popup unterstützt
Tastenbearbeitung, Tippen/Halten, Kanata-Code, Rückgängig und Speichern.
Der vollständige Editor bietet zusätzlich Makros und einen 30-Sekunden-Test.

## Auf einem neuen Omarchy-Rechner installieren

Für einen aktuellen Omarchy-Rechner mit Omarchy-Shell (x86_64) im Terminal:

```sh
installer=$(mktemp) && curl -fsSL https://raw.githubusercontent.com/KalEl117/kanata-studio-rust/main/install.py -o "$installer" && python3 "$installer" --setup-kanata
```

Als normaler Benutzer ausführen. Der Installer prüft die Downloads, installiert App und
Plugin und startet die Shell neu. Fehlt Kanata, installiert er `kanata-bin` aus dem AUR.
Für Paketinstallation und Gerätezugriff kann `sudo` nach deinem Passwort fragen.

1. **Neue Konfiguration anlegen** wählen, falls noch keine vorhanden ist.
   Die Datei enthält die Tasten der erkannten Tastatur mit normaler Funktion.
   Alternativ eine vorhandene `.kbd`-Datei öffnen.
2. **Kanata einrichten …** öffnen und **kanata.service anlegen** wählen,
   falls der Benutzerdienst fehlt. Ein vorhandener Dienst wird nicht ersetzt.
3. Falls auf neue Gruppenberechtigungen hingewiesen wird, einmal ab- und wieder
   anmelden. Der angelegte Dienst startet bei der nächsten Anmeldung.

Eigene Belegungen separat übertragen. Das Plugin öffnet bevorzugt
`~/.config/kanata/kanata.kbd`. Zum Testen und Speichern muss der Benutzerdienst dieselbe Datei verwenden.

Für eine Prüfung ohne Installation `--check-only` anhängen. Für Updates `--setup-kanata` weglassen.
Für die App allein unter Linux (x86_64, glibc 2.36+, Python 3.10+) durch `--app-only` ersetzen.

[Bedienung](docs/guide.de.md) · [Plugin](omarchy-plugin/README.de.md) · [Entwicklung](docs/development.md) · [Versionen](https://github.com/KalEl117/kanata-studio-rust/releases)

Eigener Projektcode: [MIT](LICENSE). Die Desktop-App verwendet Qt unter LGPLv3;
Fremdkomponenten behalten ihre jeweiligen Lizenzen. Siehe
[Lizenzhinweise](THIRD_PARTY_NOTICES.md) und [Weitergabe von Binärpaketen](LICENSING.md).
