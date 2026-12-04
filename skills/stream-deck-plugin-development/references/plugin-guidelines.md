# Stream Deck Plugin Guidelines

Official current guidelines: https://docs.elgato.com/guidelines/stream-deck/plugins/

Use these for Marketplace-facing metadata and UX. When guidelines change, the live page wins.

## UUIDs

- Plugin UUID should identify organization/author and plugin.
- Action UUIDs must be prefixed by the plugin UUID.
- Never change published UUIDs.
- For deprecated actions, prefer keeping the UUID and hiding the old action with `VisibleInActionsList: false` rather than replacing its identity.

## Naming/actions

- Use concise descriptive action names, approximately 30 characters or less.
- Category should match or closely resemble plugin name.
- Prefer configurable actions over many static variants.
- Consolidate actions that share settings when doing so creates a clearer configurable action.
- Marketplace guidance recommends a reasonable action count, roughly 2–30.

## Choose artwork for its actual surface

| Manifest field | Where the user sees it | Asset to ship |
|---|---|---|
| `Icon` | Plugin identity in Stream Deck preferences | PNG at 256 × 256 and 512 × 512 (`@2x`). Choose a recognizable mark for the plugin. |
| `CategoryIcon` | Category beside its name in the action list | Transparent white SVG, or 28 × 28 and 56 × 56 PNGs. |
| `Actions[].Icon` | Individual action in the list | Transparent white SVG, or 20 × 20 and 40 × 40 PNGs. Preserve a legible silhouette at 20 px. |
| `Actions[].States[].Image` | Default image on the key | SVG, PNG or manifest GIF. For raster assets, supply 72 × 72 and 144 × 144. Design each state around what the user needs to recognize at a glance. |

Use extensionless paths for these manifest fields. For a PNG pair, insert `@2x` before the high-resolution file extension and reference the shared base name. A runtime call such as `setImage("imgs/relay.png")` takes the actual filename. See the [manifest reference](https://docs.elgato.com/streamdeck/sdk/references/manifest/).

Measure the actual exports in the installer. For example, the CLI 1.10.6 template ships a 288 × 288 preferences icon beside its 512 × 512 variant. Replace the scaffold art with the plugin's own 256 × 256 and 512 × 512 exports before submission.

## Use published Elgato glyphs

Browse the [Elgato Icons catalog](https://docs.elgato.com/resources/icons/) for a suitable symbol. The official `@elgato/icons` package supplies original SVGs under `svg/s`, `svg/m`, and `svg/l` for 16, 20, and 24 px respectively. Available sizes vary by glyph. Copy only the artwork the plugin uses into the bundle. For a list icon, export any `currentColor` fill or stroke as explicit white (`#FFFFFF`) on transparency. A standalone SVG can otherwise render black. Use Elgato's Stream Deck Templates in the Maker site's Resources menu to preview compositions. [Icon package](https://github.com/elgatosf/icons) · [Maker resources](https://docs.elgato.com/guidelines/stream-deck/plugins/)

When redistributing these glyphs, include the package's copyright and MIT permission notice in the delivered plugin. Inspect the packed installer for the notice and artwork. Check the terms of separately acquired packs or brand assets individually. [Elgato Icons license](https://github.com/elgatosf/icons/blob/main/LICENSE)

## Review the key in context

Put the action on a key. Compare its default, active and failure states at normal size, next to another placement. Give states a visible shape or text cue in addition to color. Check the title in its configured alignment with a longer user label. Verify the symbol remains recognizable and user customization still works. For programmatic animation, stay within Elgato's recommendation of 10 updates per second. See `keys.md` for image and title precedence.

Trigger setup and error messages on the installed key using its shipped font size. A numeric value may fit while a short instruction clips at both edges. Shorten the wording or insert a line break for the keypad, then repeat the failure and check that every word is visible. Check dial feedback separately against its own layout.

## Dials/touch strip

- Layout canvas: 200×100px.
- Keep items inside bounds.
- Interactive touch targets should be at least 35×35px.
- Prefer built-in layouts when suitable.
- Prefer partial layout updates.
- Elgato recommends at most 10 programmatic touch-strip updates per second.

## Temporary feedback

- Use `showAlert` for unsuccessful operations and accompany it with useful logging.
- Use `showOk` for success when there is no other persistent visual confirmation.
- Avoid redundant `showOk` when the action's visual state already confirms success.

## Property inspectors

Requirements/recommendations include:

- checkbox for boolean settings
- select/radio for single-select settings
- validation feedback
- automatically save action settings on change
- support/setup links where needed
- no ordinary Save button for action settings
- avoid donation/sponsor/copyright content in PI; use Marketplace product metadata/additional links instead
- hide irrelevant components initially if a shared PI would otherwise flicker
- avoid overly complex control density and long paragraphs

Use `sdpi-components` as the standard implementation path for these controls unless the project has an established alternative.
