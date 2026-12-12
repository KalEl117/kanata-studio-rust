# Kanata Studio Rust

[Deutsch](README.de.md)

A graphical editor for existing Kanata configurations, with a Rust core, a
Qt Quick desktop app, and an optional Omarchy plugin. The bar popup provides a
compact keyboard editor with tap/hold actions, Kanata expressions, undo, and
saving. The full editor also includes macros and a 30-second test mode.

## Install on a new Omarchy computer

On a current x86_64 Omarchy computer with the Omarchy shell, open a terminal:

```sh
installer=$(mktemp) && curl -fsSL https://raw.githubusercontent.com/KalEl117/kanata-studio-rust/main/install.py -o "$installer" && python3 "$installer" --setup-kanata
```

Run as your regular user. The installer verifies the downloads, installs the app and plugin,
and restarts the shell. If Kanata is missing, it installs `kanata-bin` from the AUR.
Package installation and device access setup may prompt for your `sudo` password.

1. Choose **Create new configuration** if none exists. The new file contains
   the detected keyboard's keys with their normal functions. Alternatively,
   open an existing `.kbd` file.
2. Open **Set up Kanata …** and choose **Create kanata.service** if the user
   service is missing. An existing service is never replaced.
3. If prompted about group permissions, log out and back in once. The service
   you created starts at the next login.

Transfer personal keymaps separately. The plugin looks for `~/.config/kanata/kanata.kbd` first.
Saving and testing require the user service to use the same file.

Append `--check-only` to check without installing. Omit `--setup-kanata` for updates.
Replace it with `--app-only` for the standalone Linux app (x86_64, glibc 2.36+, Python 3.10+).

[User guide](docs/guide.md) · [Plugin](omarchy-plugin/README.md) · [Development](docs/development.md) · [Releases](https://github.com/KalEl117/kanata-studio-rust/releases)

Original project code: [MIT](LICENSE). The desktop app uses Qt under LGPLv3;
dependencies retain their own licenses. See [third-party notices](THIRD_PARTY_NOTICES.md)
and [binary redistribution instructions](LICENSING.md).
