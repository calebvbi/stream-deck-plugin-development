# Keys

Official guide: https://docs.elgato.com/streamdeck/sdk/guides/keys/

## Input events

Key actions use:

- `onKeyDown`
- `onKeyUp`

Do not use dial handlers for key-only actions.

For tap and hold on one key, define the threshold and whether the effect occurs at the threshold or on release. Track each press by action instance. Measure elapsed time with a monotonic clock and ignore duplicate downs and orphan releases. On disappearance, cancel the timer and discard the gesture for that action ID. Render the current state when it next appears. Use the duration shown to the user as the test boundary. For a one-second hold, verify that an 800 ms press triggers only the tap and a 1.1 s press triggers only the hold. If the maker cannot hold a key, walk through the entire task with single presses, including correction and early reset. For occasional corrections, offer an inspector control. If the maker cannot leave the task to open the inspector, offer a separate key and make its target clear. Also test two placements pressed together and navigation away mid-gesture. Returning to the page should leave the next press usable.

When tap and hold have mutually exclusive effects, record the down timestamp and defer the tap until release confirms a short press. If a timer fires the hold at the threshold, mark the gesture handled so release cannot also fire a tap. Use the recorded down timestamp when a confirmed tap needs precise timing. Check every settings write or external effect during the gesture. A hold should commit only its own effect. Disappearing before either gesture qualifies should leave the original state intact.

## Countdowns across page changes

Decide whether time should keep running while the key is hidden or the app is closed. For a countdown that continues, save a wall-clock deadline in the placement’s settings on start or resume. On pause, save the remaining duration instead. Derive the display from the saved state on each appearance and stop repainting hidden keys. A system clock change can shift a wall-clock countdown. Avoid saving settings on each tick.

Test two placements together. Pause one, hide the running one and restart the plugin after its deadline. The paused value should stay fixed and the expired key should show time is up. Make the next press predictable. Displaying expiry after restart does not guarantee an alarm while the plugin is stopped.

## Visual methods

Key action instances can update visuals with methods such as:

- `setTitle(...)`
- `setImage(...)`
- `setState(...)` where applicable
- `showOk()`
- `showAlert()`

Consult installed SDK types for exact options/signatures.

## Images

Compare the interaction with a built-in action or official sample. Show two similarly named placements side by side at actual size. Preserve the distinguishing part of each label (such as a track number), or offer a short display name with a preview. When gestures are configurable, keep static tooltips accurate across modes and show the current mapping in the inspector.

Use a plugin-local image path or a data URL with `setImage`. For generated SVG, encode the complete UTF-8 document in the plugin backend:

```ts
await key.setImage("data:image/svg+xml;base64," + Buffer.from(svg, "utf8").toString("base64"));
```

Raw SVG markup can render in a browser preview while the live key keeps its manifest image. In a simulated host, assert that the outgoing `setImage` payload for this example starts with `data:image/svg+xml;base64,`. Decode the suffix as UTF-8 and check the expected label or state, including accents. Do not wrap raw markup in the simulator. Then check the key before and after a state change in Stream Deck. Escape user text before interpolating it into SVG. With `ImageOptions`, keys can target hardware/software and a specific state.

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
