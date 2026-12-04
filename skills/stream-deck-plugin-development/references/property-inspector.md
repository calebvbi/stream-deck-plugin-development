# Property Inspectors and sdpi-components

Official Stream Deck guide: https://docs.elgato.com/streamdeck/sdk/guides/ui/
Official PI component library: https://sdpi-components.dev/

## Default approach

For a standard Stream Deck property inspector, prefer Elgato's `sdpi-components` UI library unless the repository already uses another established PI stack or the feature genuinely requires custom UI.

Do not use invented packages or old legacy PI libraries.

Do not manually implement the raw Stream Deck property-inspector WebSocket registration protocol unless there is a specific low-level need that `sdpi-components` cannot satisfy.

## Local library is recommended

For a distributable plugin, bundle `sdpi-components.js` locally beside/within the plugin's PI resources:

```html
<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8" />
    <script src="sdpi-components.js"></script>
</head>
<body>
    <sdpi-item label="Name">
        <sdpi-textfield setting="name"></sdpi-textfield>
    </sdpi-item>
</body>
</html>
```

The CLI scaffold may reference the sdpi-components CDN for prototyping. Before distribution, download the file linked from the SDK's UI guide, preserve its license header, record its version, and reference the local copy. Set the action's `PropertyInspectorPath` to the HTML path relative to the bundle. A plugin-level path supplies a fallback for actions without their own PI.

During development, check the PI's static dependencies in the build directory. For distribution, repeat this check on the [bundle extracted from the installer](cli-distribution.md#test-the-packaged-plugin).

```bash
python3 "<skill-root>/scripts/bundle_self_containment.py" "<plugin-uuid>.sdPlugin"
```

On Windows, use `py -3` in place of `python3`. If the inspector uses responsive previews through HTML `srcset` or CSS `image-set()`, open the packaged inspector at 1× and 2× display density. A working 1× preview can hide a missing 2× image. Check which file the inspector requested and whether the intended artwork appeared.

The verifier follows manifest-declared PI HTML, load-bearing HTML resources, CSS imports and URLs, and static JavaScript module imports. It fails on remote executable/UI resources, missing files, unsafe or escaping paths, symlinks, and case mismatches. It intentionally does not reject runtime `fetch`, XHR, WebSocket, OAuth, or `openUrl` destinations. Treat this as static package evidence; it does not prove the PI loaded or behaved correctly in Stream Deck.

If the inspector preloads an ES module, include its imports in the package. Test the packed inspector from a cold start and operate a control that depends on the module. Check for a missing chunk or image in developer tools if the pane opens but its controls stay empty. Also exercise assets that your code selects at runtime, such as a preview image chosen from a dropdown.

## Automatic settings persistence

Most input components support `setting="path"`, which automatically persists their value.

Example:

```html
<sdpi-item label="Brightness">
    <sdpi-range setting="brightness" min="0" max="100" step="1" showlabels></sdpi-range>
</sdpi-item>
```

Nested settings are supported with dotted paths such as `audio.output.volume`.

Add the `global` attribute when a supported component should persist to global settings instead of action settings.

## Common components

Current official components include:

- `<sdpi-item>`
- `<sdpi-button>`
- `<sdpi-calendar>`
- `<sdpi-checkbox>`
- `<sdpi-checkbox-list>`
- `<sdpi-color>`
- `<sdpi-delegate>`
- `<sdpi-file>`
- `<sdpi-i18n>`
- `<sdpi-password>`
- `<sdpi-radio>`
- `<sdpi-range>`
- `<sdpi-select>`
- `<sdpi-textarea>`
- `<sdpi-textfield>`

Check https://sdpi-components.dev/ for exact current attributes and component behavior.

## Dynamic data sources

`sdpi-select`, `sdpi-radio`, and `sdpi-checkbox-list` support `datasource` for options supplied by the plugin.

Example:

```html
<sdpi-select
    setting="deviceId"
    datasource="getDevices"
    loading="Fetching devices..."
    hot-reload
    show-refresh>
</sdpi-select>
```

When the component opens it sends `{event: "getDevices"}` as the `sendToPlugin` payload. In `onSendToPlugin`, identify that event and reply via `streamDeck.ui.sendToPropertyInspector({ event: "getDevices", items })`. Supply stable option values and display labels, e.g. `[{value: "studio-a", label: "Studio A"}]`. A refresh adds `isRefresh: true` to the request. For a slow lookup, check that the original action still owns the open PI before sending its response.

On `sdpi-select`, add `label-setting="deviceName"` to preserve the name of a previously selected device. If the device disappears, the library can show its saved label as a disabled option. Handle the empty, failed and recovered lookups. Return an empty list on failure, show a short recovery instruction, and verify the key cannot silently activate a different device. Test reconnecting and refreshing with another placement configured to a different device. See the [data-source contract](https://sdpi-components.dev/docs/helpers/data-source) and [select attributes](https://sdpi-components.dev/docs/components/select).

## Stream Deck client

For PI operations not covered by automatic component persistence, use:

```js
const streamDeckClient = SDPIComponents.streamDeckClient;
```

It provides documented helpers for:

- getting/setting action settings
- getting/setting global settings
- receiving settings changes
- receiving plugin messages
- sending messages to the plugin
- opening URLs
- reading PI connection information

## Localization

`sdpi-components` has its own localization helper. Define locales on `SDPIComponents.i18n.locales` and use `__MSG_key__` placeholders or `<sdpi-i18n>`.

This is separate from the plugin/action manifest localization files used elsewhere by Stream Deck.

## Marketplace PI requirements

Property inspectors should:

- use checkboxes for boolean values
- use select/radio for single-choice values
- show validation feedback
- automatically save action settings on change
- provide setup/help links where needed
- avoid an ordinary Save button for action settings
- avoid cramped, overly complex configuration
- avoid large paragraphs when space should be reserved for controls

If one HTML file serves multiple actions, hide irrelevant UI by default and reveal only the necessary controls to avoid flicker.

## Test the finished inspector

Select the installed action in Stream Deck and inspect its settings against the desktop app's background. Check that each label stays beside its field, that labels and values are legible, and that keyboard focus is visible with both empty and populated controls. Browser-default text and input colors can blend into the host pane even when the inspector works in a standalone browser.

For targets discovered in another app, save the app's stable identifier when available. Rename a selected target while the key is visible, remove it, and create a different target with the original name. Check the key and the open inspector. The missing selection should show the last observed name and keep the same identifier. Pressing the key should leave the replacement untouched. Rebind one placement and verify the other still shows the missing target.

Open the shipped HTML at the width of the actual Stream Deck pane. In a narrow pane, check that long labels, values, error text, and buttons beside a field fit without horizontal scrolling. Tab through the controls and check each focused control's bounds against the visible pane. Change a value with the keyboard and inspect the focused control's accessible name, role and value. A visible `sdpi-item` label alone does not guarantee an accessible name. Check icon-only buttons, including refresh, and use a named button bound to the component's documented `.refresh()` when needed.

If a reviewed component cannot provide the required keyboard interaction, keep the field layout and use a labeled native control for that field with `SDPIComponents.streamDeckClient`. Verify automatic persistence and visible focus in the packaged PI. Change the first of two placements, press both keys, close and reopen the inspector, and confirm the saved value and the key output still agree. Repeat with remote page requests blocked when the feature supports offline use.

## Debugging

Enable developer mode:

```bash
streamdeck dev
```

If you enabled developer mode for the task and it was previously disabled, restore it
with `streamdeck dev --disable` after collecting evidence.

Then PI debugging is available through Stream Deck's local developer tooling at:

```text
http://localhost:23654/
```

Current Stream Deck versions also include in-app developer tools that track the active property inspector.
