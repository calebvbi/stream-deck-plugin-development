# Keys

Official guide: https://docs.elgato.com/streamdeck/sdk/guides/keys/

## Input events

Key actions use:

- `onKeyDown`
- `onKeyUp`

Do not use dial handlers for key-only actions.

For tap and hold on one key, define the threshold and whether the effect occurs at the threshold or on release. Track each press by action instance. Measure elapsed time with a monotonic clock and ignore duplicate downs and orphan releases. On disappearance, cancel the timer and discard the gesture for that action ID. Render the current state when it next appears. Test both sides of the threshold, two placements pressed together, and navigation away mid-gesture. Returning to the page should leave the next press usable.

When tap and hold have mutually exclusive effects, record the down timestamp and defer the tap until release confirms a short press. If a timer fires the hold at the threshold, mark the gesture handled so release cannot also fire a tap. Use the recorded down timestamp when a confirmed tap needs precise timing. Check every settings write or external effect during the gesture. A hold should commit only its own effect. Disappearing before either gesture qualifies should leave the original state intact.

## Visual methods

Key action instances can update visuals with methods such as:

- `setTitle(...)`
- `setImage(...)`
- `setState(...)` where applicable
- `showOk()`
- `showAlert()`

Consult installed SDK types for exact options/signatures.

## Images

`setImage` accepts a plugin-local path, data URL, or SVG string. When using `ImageOptions`, keys can target hardware/software and a specific state.

User-customized titles/images have higher display precedence than values set by the plugin. Runtime values then take precedence over manifest defaults.

## States

All key actions require at least one state in the manifest. Stream Deck fully supports up to two key states.

Do not create a multi-state architecture that relies on more than two native manifest states. Represent more complex state in plugin data/settings and render it yourself.

If another app can change the value while a key is visible, test [keeping keys in sync with that app](platform-services.md#keeping-keys-in-sync-with-another-app).

### Two-state keys in Multi Actions

Stream Deck automatically toggles a two-state key when pressed. For a key that mirrors an external device or service, set `DisableAutomaticStates` to `true` if the plugin owns the state, and call `setState` after confirming the target's state. Give each manifest state a `Name` so the user can select the desired result in a Multi Action. When `ev.payload.isInMultiAction` is true, use `userDesiredState` when supplied. Run the same “On” step twice and confirm the target stays on.

Select the target from action settings. A key inside a Multi Action has no key coordinates. On appearance or a confirmed change, update visible placements that track that target. A failed request should alert and log the failure. If the target reports a different result, display its confirmed state and alert. Map the requested index to the manifest's state order, including index `0`. Exercise both named states, a repeated request, an offline target, and recovery. Verify two keys aimed at the same target agree and a key aimed elsewhere stays independent.

Check `SupportedInMultiActions` and `SupportedInKeyLogicActions` separately when deciding where users can place the action. Both default to true. Key Logic support starts with Stream Deck 7.0. See the [manifest reference](https://docs.elgato.com/streamdeck/sdk/references/manifest/).

## Rendering rate

Keys are not intended for high-frame-rate video. For programmatic animation, use the
ownership, rate, cancellation, and backpressure gates in `animation-runtime.md` and
the Marketplace recommendation in `plugin-guidelines.md`.

## Key icon assets

Marketplace guidance:

- Manifest key state images: SVG, PNG, or GIF.
- Raster target size: 72×72px plus 144×144px high-DPI variant.
- SVG is recommended where appropriate for scaling and dynamic visuals.
- For programmatic raster updates, provide the higher-DPI size and let Stream Deck scale down.

For runtime `setImage` updates, use SVG, JPEG, PNG or WebP. Use the manifest for animated GIFs.
