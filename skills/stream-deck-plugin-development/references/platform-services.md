# Platform Services

This reference covers current Stream Deck-specific platform services that do not need their own large skill.

## Embedded resources

Official guide: https://docs.elgato.com/streamdeck/sdk/guides/resources/

Available from Stream Deck 7.1+.

Resources can be embedded into action instances so exported `.streamDeckAction`/`.streamDeckProfile` files remain portable.

Relevant SDK operations include:

- `action.setResources(...)`
- `action.getResources()`
- `SingletonAction.onDidReceiveResources(...)`

Use resources for files that belong to an action instance, such as audio/config/script files. The payload is a key-to-file-path mapping so Stream Deck can remap paths when importing/exporting.

When a user selects an asset to travel with the action, pass its path to `setResources`. At use time, await `getResources()` and open the path for that resource key. A saved file-picker setting can still contain the original machine's path after import. Update the resource when the user chooses a different file. Avoid overwriting it from a stale setting when an unrelated setting changes.

If another program reads or writes a particular file, the file's location is part of the integration. Keep that destination in settings and use the agreed path. After import on another machine, let the maker select a new destination if needed. Test the effect from the other program or by independently reading the selected file. An embedded copy can contain the right bytes while the other program still sees the old value.

For multiple placements watching one file, compare paths using the target platform's path rules. On Windows, a picker can save forward slashes while an existing placement uses backslashes. Set up one of each for the same file and a third for a different file. After a write, both matching keys should show the new value and the third should keep its own.

If a selected path can be a symbolic link, test deleting it and pointing it at a different file while the keys stay visible. Resolve the current target before sharing feedback. A broken link should show an error on its own control. A key pointing directly at the original file should still work.

When editing an existing file, check the effect on its access permissions as well as its contents. Replacing it with a temporary file can change who can read it, and a writable directory can allow replacement of a read-only file. On a POSIX filesystem, test as an ordinary user with a private file (`0600`), a group-writable file (`0660`), and a read-only file (`0444`). Check that successful edits preserve access for the intended reader and that a rejected edit leaves the original intact. If the integration relies on file identity, ACLs, or extended attributes, verify those on the target OS too.

For portable actions, choose a recognizable test file and trigger the action. Export the action, temporarily move the **test file** out of its original location, and import the action on an empty key with the plugin installed. Trigger it again and verify the file's actual content or effect. Restore the test file after the check.

## Actions that export files

Validate saved settings in the backend, including values from imported profiles. For an image export, accept only supported formats and whole positive dimensions. Reject partial numbers such as `73px` and bound the pixel count before allocating memory.

Preserve the source and existing exports unless the user explicitly chose replacement. For a bounded output buffer on a local filesystem, use `await writeFile(destination, bytes, { flag: "wx" })` from `node:fs/promises`. Handle `EEXIST` by offering a new name or explaining the conflict. Checking existence before a normal write leaves a race between keys. Exclusive creation alone cannot prevent a partial file after a write failure and may be unreliable on network filesystems. See [Node.js file system flags](https://nodejs.org/api/fs.html#file-system-flags).

If a partial export would block retries or be picked up by another app, finish and close a temporary file before exposing the final name. On a local volume that supports hard links, create a unique temporary directory beside the destination with `mkdtemp`, write inside it, then use [`link(staged, destination)`](https://nodejs.org/api/fs.html#fspromiseslinkexistingpath-newpath). This fails if the destination exists. Clean up only your temporary files and directory in `finally`. If linking is unsupported, offer a different folder. A plain rename can replace an existing file.

For an action that **replaces** a live file, establish who owns the destination and whether the reader reopens it. An imported path alone does not authorize overwriting that file. Confirm the dedicated target locally before the first write. Preserve saved choices when asking for confirmation. Group the full destination, affected keys and allow/revoke control together in the inspector. Test a long path in the real scrolled panel. If the target is ambiguous, require review of the complete path before allowing writes. If approval persists outside the plugin, explain how to remove it before uninstalling. Verify a press after revocation leaves the file unchanged.

- If the reader follows the path, stage complete bytes in a private temporary location beside it, close the file, then [rename](https://nodejs.org/api/fs.html#fspromisesrenameoldpath-newpath) over the authorized destination. Never delete the original first or fall back to truncation. Check file permissions and whether the reader follows the replacement. Serialize writes to the same target. This assumes a trusted directory and one writer. A rename can overwrite a concurrent edit and changes file identity.
- If the reader holds the original file open, prefer its update API. An in-place write can expose partial contents. Explain that constraint and provide recovery before relying on it.
- In a disposable test, inject a failure after the first few bytes. Read the original **before retrying** and compare it byte for byte. Check the failure message, retry and verify the consumer sees the complete replacement. If only the disk was checked, describe the key state as a file match.

Keep the last attempted write separate from the current file state. When a missing file returns, reread it and refresh every visible key and the open inspector. If the content matches, show that. If the failed key still needs a press, show **Retry** and explain what it will replace. A successful read cannot prove write access. Keep relevant write errors visible and never replay a failed write just because the file returned.

Show success only after the export reaches its final path. Test a missing input, denied write access, an interrupted write followed by a retry, an existing edited export and two placements targeting the same name. Verify the original bytes, open the new file independently and check that key feedback matches the outcome.

## System utilities

Official guide: https://docs.elgato.com/streamdeck/sdk/guides/system/

Use `streamDeck.system.openUrl(...)` to open an HTTP/HTTPS URL in the user's default browser.

The SDK's `openUrl` does not support arbitrary custom URL schemes.

Use `streamDeck.system.onSystemDidWakeUp(...)` to restore connections/state after system wake when needed. Visible actions also receive `onWillAppear` during the wake procedure.

## Deep links

Official guide: https://docs.elgato.com/streamdeck/sdk/guides/deep-linking/

Plugins can receive messages at:

```text
streamdeck://plugins/message/<PLUGIN_UUID>
```

Handle them with `streamDeck.system.onDidReceiveDeepLink(...)`.

From Stream Deck 7.0+, `?streamdeck=hidden` enables passive deep links that do not bring Stream Deck to the foreground.

Useful for OAuth callbacks, local IPC setup, and configuration handoff.

For account linking, start from an installed key and complete approval in the default browser, including the operating system's prompt to open Stream Deck. Give the user a clickable return link if the automatic handoff is dismissed. Correlate the callback with the pending attempt, handle cancellation and expiry, and reject mismatched or replayed callbacks. Verify the visible result on a second placement and try cancel → retry. Exercise the real form submission as well as the handler test: browser origin and referrer policies can change what the receiving endpoint sees.

## App monitoring

Official guide: https://docs.elgato.com/streamdeck/sdk/guides/app-monitoring/

Declare apps in `ApplicationsToMonitor` in the manifest, then subscribe to:

- `streamDeck.system.onApplicationDidLaunch(...)`
- `streamDeck.system.onApplicationDidTerminate(...)`

Windows entries use executable names. macOS entries use bundle identifiers.

Do not poll the process list when Stream Deck's app-monitoring API already fits the task.

Start the plugin once with the target closed and once with it already running. If the key promises current status, initialize from a supported status query when needed, then use lifecycle events to keep it current. If startup state cannot be determined, display an unknown state until it can. Test launch and quit from outside the plugin and restart just the plugin while the target remains open.

### Keeping keys in sync with another app

For a key that shows a mixer mute, playback state, or active scene, read the state from the target app on appearance and after a reconnect. Subscribe to the target's state events when available. If it only offers a status endpoint, share a bounded poll across placements watching the same target, time out requests, and stop polling when the last interested placement disappears. Stream Deck's launch and termination events tell you about the process; the target's API tells you whether playback is paused or an input is muted.

When the target is unavailable, give the key a recognizable unavailable state. On recovery, reconcile from the target before displaying success. Order conflicting commands for the same target so two quick toggle presses can both take effect.

A connected app can list objects that support different operations. For example, a mixer may list a video source alongside an audio input. Use the target API's capability information or documented per-object error to decide which objects belong in the picker. Test a mixed list on the real app. An unsupported object should leave eligible controls usable. Distinguish this from an authentication failure or a lost connection so the inspector gives the right recovery step.

To verify this, place two keys for one target. Change the state **in the other app** and leave the keys untouched. Both should update within the response time you promised. Stop and relaunch the target while both keys stay visible, then check recovery without a profile change or key press. Press both keys rapidly and compare their feedback to the target's actual state. Navigate away and check that subscriptions or polling used only by those keys stop.

## Logging

Official guide: https://docs.elgato.com/streamdeck/sdk/guides/logging/

Prefer:

```ts
streamDeck.logger.info("message");
streamDeck.logger.error("message");
```

instead of `console` for plugin logs, because the SDK logger writes to the supported log targets, including plugin log files.

Plugin log files live under the plugin's `logs/` directory.

Never log tokens, credentials, private user data, or secrets.

## Localization

Official guide: https://docs.elgato.com/streamdeck/sdk/guides/i18n/

Current Stream Deck language resource files include:

- `zh_CN.json`
- `zh_TW.json`
- `de.json`
- `en.json`
- `fr.json`
- `ja.json`
- `ko.json`
- `es.json`

Use Stream Deck's documented localization resources for plugin/action metadata and SDK-side strings.

In a language file at the bundle root, key action metadata by its UUID. Put custom SDK strings under `Localization` and read them with `streamDeck.i18n.translate(...)`. Exercise a translated string and its fallback in the packaged plugin; an English key label alone cannot verify the translated file loads.

For property inspectors built with `sdpi-components`, use the sdpi-components localization mechanism described in `property-inspector.md`.
