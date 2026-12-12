# Editing and data model

Clicking a key selects it without creating a draft or a history entry. A missing
key is added to the shared key list and all layers only when you assign an
output, tap/hold action, or macro. Adding it and making its first assignment is
one undo/redo step, and selection is preserved. Other layers start with
passthrough (`_`). Only testing or saving changes the active configuration.

The keyboard and editing panel distinguish normal behavior, custom assignments,
and assignments inherited from the base layer. Unconfigured keys remain readable
and selectable. For passthrough, the editor previews the first base layer and
shows its origin; runtime output follows the currently active base layer.

Keys that differ from the saved configuration have a gold outline and a dot.
Hovering shows the saved and draft outputs, including tap/hold actions. New keys
and layers are marked. Changes to an inherited base assignment also appear on
passthrough layers. Undo and saving update these markers; comments and formatting
changes alone do not mark keys as changed.

Tap/hold assignments show separate tap and hold descriptions on each key, such
as tapping Esc and holding a layer switch. Temporarily held layers are identified
as such. Embedded actions and base previews use the same labels, and tooltips
show longer descriptions in full.

The output picker uses valid, case-sensitive Kanata key names, including symbols
and Shift/AltGr combinations. On a German layout, `Slash` means the physical minus
key and `Minus` means the ß key.

Rust manages the selected key and layer. The parsed document stays in memory
when selection changes. The UI reads prepared actions, labels, and action details;
repeated field access does not reparse the document. Document, selection, actions,
colors, status, and countdown have separate change signals, so status and countdown
updates do not rebuild the keyboard view.

Periodic layout, device, and theme detection runs outside the GUI thread. Initial
detection runs before the window opens. Automatic display follows the device
filters of the open Kanata configuration: among the edited keyboards, USB is
preferred over other external keyboards, and those over the built-in keyboard.
Plugging and unplugging updates the main window and an open Omarchy popup without
losing drafts or the selected layer. Excluded devices stay visible with their
status. If only excluded keyboards are connected, no made-up editable keyboard is
shown.

Both UIs share one layout model (`ui/KeyboardModel.js`). ThinkPad, full-size, and
TKL are selectable; German, US English, and UK English remain available as manual
display options. ANSI Enter sits in the middle letter row, ISO Enter spans two
rows, and navigation and numpad also appear in the popup. Choosing a language no
longer turns an external keyboard into a laptop keyboard. Hyprland's normalized
device names and the active layout index are taken into account. The printed
language, freely programmed firmware layouts, and the exact form factor of unknown
keyboards cannot be derived reliably from HID key codes; use the manual selection
if the form factor differs. Known firmware names such as Adv360 Pro are not
classified as full-size keyboards because of possible numpad output.

The layout selection in `~/.config/kanata-studio-rust/settings.json` only changes
the display, not the device filters. Other settings in this file are preserved.
UI language and panel settings remain in Qt.

### Capture ordinary keyboards automatically, exclude firmware keyboards

Kanata itself handles plugging and unplugging, even while Studio is closed. For an
Advantage360 Pro, for example, the fixed allow list can be replaced with these
options in the existing `defcfg` (keep the other options):

```lisp
linux-device-detect-mode keyboard-only
linux-continue-if-no-devs-found yes
linux-dev-names-exclude ("Adv360 Pro Keyboard" "Adv360 Pro")
```

Remove `linux-dev` and `linux-dev-names-include` for this automatic selection.
Kanata compares full device names; add other firmware keyboards with their actual
names. No general HID property identifies every programmable keyboard. Studio's
detection of known firmware names is a display hint and never changes the active
configuration on its own. The options are described in the
[Kanata configuration guide](https://github.com/jtroo/kanata/blob/v1.12.0/docs/config.adoc#linux-only-linux-dev-names-exclude).
Restart Kanata after changing device filters; a reload is not enough.
`keyboard-only` skips combined mouse/keyboard interfaces; if a real keyboard only
offers such an interface, select the device explicitly.

Comments and untouched file sections are preserved. Renaming a layer updates
direct references. Layers with remaining direct references cannot be deleted.
Indirect references through variables or aliases still require final validation
with Kanata.

Layers defined with `deflayermap` are shown in file order alongside `deflayer`
layers. Explicit mappings take precedence over `_`/`___`; unmapped keys are
transparent, as in Kanata. In the key editor, changing a key with its own mapping
replaces only that action. Otherwise a `key action` entry is added to the map.
The `_`/`___` fallback is never changed because it also applies to other keys.
Map layers can be renamed, deleted, and copied as a new map layer. New physical
keys only add an entry to a map layer when they get an action there.

## Saving and test mode

Validation uses a temporary file in the configuration directory and limits the
Kanata process runtime. Saving writes atomically with the original permissions.
External changes are detected; if restarting the service fails, the original file
is restored.

The 30-second test runs in a separate process. Rust handles expiry, cancellation,
and recovery after interruptions. `kanata-studio-rust-recover.service` uses
`~/.local/state/kanata-studio-rust/preview`, runs before `kanata.service`, and starts
the launcher with `--recover-preview`. Service setup is repeated only when needed
after changes or incomplete setup. Every normal startup checks for interrupted
tests.

After startup recovery, the editor reloads the restored file. Externally changed
files are not overwritten, and recovery data is retained for investigation.
Avoid editing the same file with another Studio version while saving or testing.
