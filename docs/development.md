# Build from source

Requirements: Git, Python 3.11+, Rust 1.88+, Cargo, a C++ compiler, make, qmake6,
and Qt 6.4+ with Quick, Quick Controls 2, and Concurrent.

On Debian 12 / Ubuntu 24.04:

```sh
sudo apt install git python3 build-essential qt6-base-dev qt6-declarative-dev qt6-wayland \
  qml6-module-qtquick qml6-module-qtquick-controls qml6-module-qtquick-templates \
  qml6-module-qtquick-window qml6-module-qtquick-layouts qml6-module-qtquick-dialogs \
  qml6-module-qtquick-shapes qml6-module-qtqml qml6-module-qtqml-models \
  qml6-module-qtqml-workerscript qml6-module-qt-labs-settings qml6-module-qt-labs-platform
```

On Arch/Omarchy:

```sh
sudo pacman -S --needed git python base-devel rust qt6-base qt6-declarative qt6-wayland
```

Make sure Rust 1.88+ is available, for example through an existing rustup
installation. Then clone and build:

```sh
git clone https://github.com/KalEl117/kanata-studio-rust.git
cd kanata-studio-rust
cargo fetch --locked
./build.sh
./run.sh
```

To install the Omarchy plugin as well:

```sh
python3 tools/prepare-omarchy-plugin.py
python3 tools/install-plugin.py --source dist/omarchy-plugin/zoltan.kanata-studio --enable
omarchy restart shell
```

## Checks

```sh
~/.cargo/bin/cargo test --locked --offline
~/.cargo/bin/cargo clippy --locked --offline --all-targets -- -D warnings
~/.cargo/bin/cargo fmt --check
node --test tests/keyboard-model.test.cjs
QT_QPA_PLATFORM=offscreen QT_QPA_PLATFORMTHEME= ./run.sh --self-test
QT_QPA_PLATFORM=offscreen QT_QPA_PLATFORMTHEME= qt/kanata-studio-rust --ui-check tests/fixtures/wrapped-layout.kbd
python3 tools/check-recovery.py
python3 tools/check-package.py
```

Rust tests cover parsing, editing, selection, detection, settings, atomic saving,
service failures, and recovery. The Qt self-test uses
`tests/fixtures/wrapped-layout.kbd` by default and temporary copies with a simulated
service. `check-recovery.py` activates a temporary configuration, kills the real
test process with SIGKILL, and checks recovery on the next startup, editor contents,
and protection of external changes. These tests do not modify the active keyboard
configuration or the real Kanata service.

You can run the recovery check against an extracted or installed bundle:
`python3 tools/check-recovery.py /path/to/launch.sh`. Package checks also exercise
the installer and launcher after installation in a temporary directory.

## Packages and releases

Use `./package.sh --development --install` for a private build. For redistribution,
follow [LICENSING.md](../LICENSING.md). The [Linux workflow](../.github/workflows/linux-bundle.yml)
builds on Debian 12 and tests on Debian, Ubuntu and Fedora.

Update the version in `Cargo.toml` and `Cargo.lock`, then tag the commit
`vX.Y.Z`. Review the draft and add the release notes on GitHub before publishing.
Keep the app, plugin and both checksums together.

## Diagnostics

```sh
./run.sh --display-check
QT_QPA_PLATFORM=offscreen QT_QPA_PLATFORMTHEME= ./run.sh --benchmark-ui tests/fixtures/wrapped-layout.kbd
KANATA_STUDIO_STARTUP_PROFILE=1 ./run.sh
QT_QPA_PLATFORM=offscreen QT_QPA_PLATFORMTHEME= ./run.sh --screenshot /tmp/kanata-studio-rust.png
```
