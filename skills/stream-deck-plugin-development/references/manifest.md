# Manifest Reference

Use the live schema as the exact source of truth:

```json
"$schema": "https://schemas.elgato.com/streamdeck/plugins/manifest.json"
```

Official reference: https://docs.elgato.com/streamdeck/sdk/references/manifest/

## Current high-level rules

- `SDKVersion` supports `2` or `3`; Elgato currently recommends `3`.
- For Stream Deck 7.1 and later, `Nodejs.Version` accepts `"20"`, `"24"` or `"26"`. Earlier Node-capable hosts use `"20"`. The current scaffold selects `"24"`.
- Action controllers are `"Keypad"`, `"Encoder"`, and/or `"Neo"`.
- `"Neo"` targets the Stream Deck Neo infobar and requires Stream Deck 7.6 or later.
- Action UUIDs must be prefixed by the plugin UUID.
- Published plugin/action UUIDs should never change.
- Action UUID characters are lowercase alphanumeric, hyphen, and period.
- Keep file path extensions exactly as the schema/reference requires. Many image fields omit extensions; `CodePath` and `PropertyInspectorPath` include extensions.

## Minimal current-generation shape

Do not blindly copy this over an existing manifest; preserve project compatibility and fields.

```json
{
  "$schema": "https://schemas.elgato.com/streamdeck/plugins/manifest.json",
  "Actions": [],
  "Author": "Example",
  "CodePath": "bin/plugin.js",
  "Description": "Example Stream Deck plugin.",
  "Icon": "imgs/plugin-icon",
  "Name": "Example",
  "Nodejs": {
    "Version": "24"
  },
  "OS": [
    { "Platform": "mac", "MinimumVersion": "13.5" },
    { "Platform": "windows", "MinimumVersion": "10" }
  ],
  "SDKVersion": 3,
  "Software": {
    "MinimumVersion": "7.1"
  },
  "UUID": "com.example.plugin",
  "Version": "1.0.0.0"
}
```

Declare the OS version your runtime and plugin dependencies require. The manifest accepts a version string including the minor version. Node 24 and 26 target macOS 13.5 or later on both Intel and Apple silicon, so this Node 24 example declares `"13.5"`. Recheck the runtime's platform table when changing majors or adding a native dependency. [Node 24 platforms](https://github.com/nodejs/node/blob/v24.x/BUILDING.md#platform-list) · [Node 26 platforms](https://github.com/nodejs/node/blob/v26.x/BUILDING.md#platform-list)

The Windows value `"10"` follows Elgato's published Counter manifest. Separately check the desktop app's support policy when promising compatibility to users. Elgato lists Windows 11 and macOS 13.0 for the current app. Test the packaged plugin on the oldest host and OS combination you claim. [Elgato Counter manifest](https://github.com/elgatosf/streamdeck/blob/main/examples/counter/com.elgato.counter.sdPlugin/manifest.json) · [Elgato system requirements](https://help.elgato.com/hc/en-us/articles/34512594204049-Elgato-Stream-Deck-Software-System-Requirements)

## Actions

Typical action metadata includes:

```json
{
  "Name": "Example Action",
  "UUID": "com.example.plugin.example-action",
  "Icon": "imgs/actions/example/action-icon",
  "Tooltip": "Does an example thing.",
  "Controllers": ["Keypad"],
  "States": [
    {
      "Image": "imgs/actions/example/key"
    }
  ]
}
```

For an action supporting dials:

```json
{
  "Controllers": ["Keypad", "Encoder"],
  "Encoder": {
    "layout": "$B1"
  }
}
```

For a Neo infobar action, declare `"Controllers": ["Neo"]` and set
`Software.MinimumVersion` to at least `"7.6"`. Initialize its layout on every appearance as shown in [Neo Infobar layouts](dials-layouts.md#neo-infobar).

The manifest accepts these built-in Encoder layouts:

- `$X1`
- `$A0`
- `$A1`
- `$B1`
- `$B2`
- `$C1`

## Property inspector paths

A PI can be defined globally at manifest root or per action via `PropertyInspectorPath`.

Action-level PI path overrides the top-level PI path.

Paths are relative to the plugin root, have no leading slash, and include `.html`/`.htm`.

## Support URL

`SupportURL` is available at plugin and action level. Action-level support can override the plugin-level destination.

## Device profile types

Current manifest `Profiles[].DeviceType` values are 0 through 13. See `devices-profiles.md` for the mapping.

## Newer action metadata

Current schema includes fields such as:

- `SupportedInKeyLogicActions`
- `SupportedInMultiActions`
- `VisibleInActionsList`
- action-level `OS`
- action-level `SupportURL`

Use the schema rather than guessing availability/minimum versions.

## DRM note

DRM protection requires:

- `@elgato/streamdeck` v2 or higher for Node.js plugins.
- `SDKVersion: 3`.
- `Software.MinimumVersion: "6.9"` or higher.

For new Node 24-based plugins, the Node runtime requirement may already imply a higher Stream Deck minimum (7.1+).
