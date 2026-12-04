# Settings

Official guide: https://docs.elgato.com/streamdeck/sdk/guides/settings/

There are two settings scopes:

- Action settings: belong to one action instance.
- Global settings: plugin-wide.

Both are persisted as JSON-compatible objects.

## Action settings

Use action settings for configuration/state that belongs to an individual action instance.

```ts
await ev.action.setSettings({ ...ev.payload.settings, count: 1 });
```

Read from event payloads when available or with `getSettings()` while the action is visible. Both action and global setters replace the object for their scope. Preserve the other saved fields when changing one preference.

Use a typed action:

```ts
type Settings = {
    count?: number;
};

class Counter extends SingletonAction<Settings> {
    // ...
}
```

Important security behavior:

- Action settings are plain text.
- Action settings are included when exporting profiles/actions.
- Never store credentials/tokens in action settings.

## Global settings

Use global settings for plugin-wide values and user-specific credentials/tokens when local storage is acceptable.

```ts
const settings = await streamDeck.settings.getGlobalSettings<MyGlobalSettings>();
await streamDeck.settings.setGlobalSettings({ ...settings, token });
```

Global settings are stored securely on the user's local machine, but the user can still access them. Therefore:

- Good: user-provided API tokens/OAuth tokens.
- Good: plugin-wide preferences.
- Bad: private developer/service secrets that must remain unknown to users.

Do not ship private service credentials inside the plugin package either.

When several keys edit the same collection, serialize the whole read, modify, and write operation in one owner. Two presses can otherwise read the same old value and overwrite each other. Preserve unrelated fields and surface malformed stored data without silently resetting it. A completed settings send does not acknowledge persistence. If the UI promises a saved change, read it back and compare before showing success. Give a failed or timed-out read a recovery path. Test overlapping presses, a failed write followed by a retry, and a fresh plugin process loading the saved result.

If a connection form keeps a saved password when the field is blank, give the user a separate way to clear it. Test a port-only edit, replacing an incorrect password, and clearing the password. Reopen the inspector and confirm ordinary action settings and unrelated global preferences survive. Keep the saved secret out of visible hints, action settings, and diagnostic output.

## Migrating to SDK 3

The default SDK 3 settings lifecycle requires Stream Deck 7.1 or later. Calling `getSettings()` or `getGlobalSettings()` no longer triggers the plugin's change handlers. Initialize from the appearance payload or the returned settings. Test startup separately from a PI edit, which triggers `onDidReceiveSettings` or `onDidReceiveGlobalSettings`.

- Define action settings on `SingletonAction<Settings>`. Its action's `getSettings()` and `setSettings(...)` use that type. Remove method-level type arguments on those action calls.
- Remove the v2 `useExperimentalMessageIdentifiers` option. An existing plugin that must support older hosts can temporarily set `streamDeck.settings.useLegacySettingsBehavior = true` before `connect()`. Verify the older host with that configuration.
- SDK 3 removed `streamDeck.system.getSecrets`. Review credential ownership before migrating its callers. Use global settings for user-provided credentials and keep private service credentials on the service.

See [Upgrading to SDK 3](https://docs.elgato.com/streamdeck/sdk/upgrading/v3/) for the action type and settings changes.

Test an upgrade in place. Install the previous package, configure two placements differently, then install the new version over it with the same plugin and action UUIDs. Check both placements before editing anything. Change one, restart the plugin, and check that its new value, the other placement, and unrelated saved fields survive. If the plugin migrates its own settings format, a second startup must safely read the migrated data.

## Property inspectors

When using `sdpi-components`, the `setting` attribute can automatically persist component values to action settings; `global` changes the persistence target to global settings.

Do not add a Save button for normal action settings. Marketplace PI guidance requires action settings to save automatically on change.

For a custom PI control, the sdpi-components 4 client returns action and global settings in different shapes. Read action settings with `const { settings } = await client.getSettings()` and global settings with `const globals = await client.getGlobalSettings()`, where `client` is `SDPIComponents.streamDeckClient`. Pass the updated settings object directly to the corresponding setter. Reopen the inspector after editing one value in each scope and verify the other saved fields survive. [PI client contract](https://sdpi-components.dev/docs/helpers/stream-deck-client)

Match the backend's default to the one the control initially displays, including when an existing placement has no stored value.
