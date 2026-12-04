# Dial and Neo Infobar Layouts

Official guide: https://docs.elgato.com/streamdeck/sdk/guides/dials/
Layout reference: https://docs.elgato.com/streamdeck/sdk/references/layouts/

## Encoder model

A dial action consists of a physical dial plus an associated region of the touch display. In the manifest, dial support is declared with the `"Encoder"` controller.

## Current dial/touch events

Use:

- `onDialDown`
- `onDialRotate`
- `onDialUp`
- `onTouchTap`

Do not use `dialPress`. Stream Deck 6.5 removed `dialPress` in favor of dial down/up events.

## Built-in layouts

Current built-in layout IDs:

- `$X1` — Icon
- `$A0` — Canvas
- `$A1` — Value
- `$B1` — Indicator
- `$B2` — Gradient indicator
- `$C1` — Double indicator

Prefer a built-in layout when it fits. Use a custom JSON layout when necessary.

## Custom layout canvas

Touch-strip action layouts use a 200×100px coordinate space.

Check each item's unique `key`, `type` and `rect`. Keep the full rectangle inside the canvas. Items on the same `zOrder` must not overlap. Give intentional overlays distinct layers. These rules also apply to the smaller Neo canvas.

Interactive touch targets should be at least 35×35px per Marketplace guidance.

## Setting/updating layouts

A default layout can be declared in the action's manifest `Encoder.layout`.

At runtime:

```ts
await ev.action.setFeedbackLayout("$B1");
await ev.action.setFeedback({
    title: "Volume",
    indicator: { value: 50 }
});
```

`setFeedback` updates layout items by their `key`. Fields not included in the update remain unchanged. Geometry belongs in the layout file; select a different layout to change an item's `rect`. In a shared event such as `onWillAppear`, narrow with `ev.action.isDial()` before sending dial feedback.

For a stepped control, apply the signed `ev.payload.ticks` delta on rotation and clamp the result to the supported range. Test a multi-tick turn in each direction, both endpoints, the documented press/touch gestures and two independent placements. Render the saved value again on appearance.

If a tap refreshes the display from an external source, change that source first and record the value still on the strip. Tap once, then check the strip and the source before pushing or turning the dial. A later push may reread the source and succeed even if the tap did nothing. In a host simulation, capture the `setFeedback` value at that same point. On hardware, read the LCD.

Reserved keys such as `title` and `icon` can be affected by user customization, so do not assume your plugin always has final display precedence.

## Neo Infobar

Declare `"Controllers": ["Neo"]` for a display-only Infobar action and set the appropriate Stream Deck 7.6 or later floor. Put user input on a companion key or in the Property Inspector. Save this custom layout as `layouts/status.json` inside the plugin bundle. Its coordinates use the 232 × 50 Infobar canvas.

```json
{
    "id": "status",
    "controller": "Neo",
    "items": [
        { "key": "status", "type": "text", "rect": [4, 4, 224, 42] }
    ]
}
```

Select the layout every time the action appears, then set its item values.

```ts
import { action, SingletonAction, type WillAppearEvent } from "@elgato/streamdeck";

@action({ UUID: "com.example.plugin.status" })
export class StatusAction extends SingletonAction {
    override async onWillAppear(ev: WillAppearEvent): Promise<void> {
        if (ev.action.isNeoInfobar()) {
            await ev.action.setFeedbackLayout("layouts/status.json");
            await ev.action.setFeedback({ status: "Ready" });
        }
    }
}
```

Verify the initial display, switch pages, and return to confirm that the layout and current values reappear. [Neo Infobar guide](https://docs.elgato.com/streamdeck/sdk/guides/neo-infobar/)

For layouts selected by code, open the exact path from the extracted installer, validate its JSON against the layout schema, and check its bounds and overlaps. CLI 1.10.6 checks layout files referenced by the manifest; a successful CLI validation can miss a missing or unusable layout selected only by `setFeedbackLayout`. Exercise the action in Stream Deck to verify the final rendering. [Layout reference](https://docs.elgato.com/streamdeck/sdk/references/layouts/)

## Trigger descriptions

Use `Actions[].Encoder.TriggerDescription` in the manifest with `Push`, `Rotate`, `Touch` and `LongTouch` for the gestures the action implements. The SDK's `setTriggerDescription` uses the corresponding lower-camel-case keys when behavior changes at runtime.

## Rendering rate

Touch strips are not intended for high-frame-rate rendering. Prefer partial feedback
updates, and use the ownership, rate, cancellation, and backpressure gates in
`animation-runtime.md` plus the Marketplace recommendation in `plugin-guidelines.md`.
