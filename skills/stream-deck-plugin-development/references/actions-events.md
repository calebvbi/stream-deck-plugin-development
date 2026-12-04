# Actions and Shared Events

Official guide: https://docs.elgato.com/streamdeck/sdk/guides/actions/

## Action model

Actions are implemented as classes derived from `SingletonAction` and identified with the `@action` decorator.

```ts
import { action, type KeyDownEvent, SingletonAction } from "@elgato/streamdeck";

@action({ UUID: "com.example.plugin.example" })
export class ExampleAction extends SingletonAction {
    override async onKeyDown(ev: KeyDownEvent): Promise<void> {
        await ev.action.setTitle("Hello");
    }
}
```

Keep the decorator UUID identical to the manifest action UUID.

## Registration order

```ts
import streamDeck from "@elgato/streamdeck";
import { ExampleAction } from "./actions/example";

streamDeck.actions.registerAction(new ExampleAction());
streamDeck.connect();
```

Register all plugin actions before connecting. As a general rule, call `streamDeck.connect()` last in the entry file.

## Add an action

1. Choose a permanent action UUID under the plugin UUID. Identify the controller, the input or appearance event, and the result the user should see.
2. Add a `SingletonAction` subclass with that decorator UUID. Import and register the class in the plugin entry point before connecting.
3. Add the matching entry in `manifest.json`. Include its name, supported controllers and assets. Set the Property Inspector path if the action needs configuration. Follow the controller-specific guide for states or layouts.
4. Run the one-shot build and CLI validator. Place a fresh instance in Stream Deck, trigger the action (or display the Neo Infobar), and check its result. The CLI can accept a manifest entry even when the plugin never registers its class.

When a background change should update multiple placements, use `this.actions` for visible instances of this action type or `streamDeck.actions` for all visible plugin actions. Check the controller before updating its surface. Test two placements with different settings and a page change to catch stale or shared state.

## Controllers

The live manifest exposes three controller surfaces:

- Key: `"Keypad"` in the manifest. Includes standard LCD keys, pedals, G-Keys, etc.
- Dial: `"Encoder"` in the manifest. Includes a dial plus its associated touch-display region.
- Infobar: `"Neo"` in the manifest. Targets the Stream Deck Neo infobar and is available from Stream Deck 7.6.

SDK 3 models `Action<Settings>` as a union. In a shared handler, narrow `ev.action` with `isKey()`, `isDial()` or `isNeoInfobar()` before calling a controller-specific method. Key and dial events identify their input surface. The Neo Infobar is display-only.

## Shared lifecycle/events

Common action lifecycle behavior includes `onWillAppear`, `onWillDisappear`, settings changes, PI visibility/messages, and controller-specific input events.

For the Infobar appearance handler and its layout file, see [Neo Infobar](dials-layouts.md#neo-infobar).

## Settings

Per-action settings can be read from event payloads or via the visible action instance and written with `ev.action.setSettings(...)`.

Use `SingletonAction<Settings>` to type action settings.

## PI messaging

Use SDK PI messaging APIs rather than implementing the raw Stream Deck WebSocket protocol for normal Node.js plugin work.

Use PI messages for data that is not simply a persisted setting, such as requesting a dynamic data source or invoking an operation.

## Global SDK namespaces

The default `streamDeck` object exposes services for actions, devices, settings, profiles, system behavior, logging, and property-inspector communication. Use the installed SDK's types as the authoritative API surface.

## Temporary feedback

For failures, use `showAlert()` where appropriate and log the underlying problem. Use `showOk()` only when a success indicator is useful and not already obvious from the action's persistent visual state.
