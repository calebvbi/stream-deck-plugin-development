# Troubleshooting

Use the installed SDK types, Stream Deck CLI validation, plugin logs, and the local Stream Deck developer tools before guessing at runtime behavior.

If a custom build validates but the plugin exits at startup, extract the installer and run `node --check` on the JavaScript entry file named by the manifest, using the declared Node version. If it fails at `@action`, configure the bundler to transform decorators. For example, with esbuild and Node 24, set `target: "node24"`. Rebuild, repackage and check the extracted file again. A syntax check cannot confirm that dependencies load or actions register. Test a press from that installer.

## The host rejects the plugin or it exits before connecting

Check the Stream Deck app log before changing the bundle. For `OS/version not supported`, check both minimum versions. [Windows 11 reports NT 10.0](https://learn.microsoft.com/en-us/windows/win32/sysinfo/operating-system-version). A Windows manifest minimum of `"11"` can exclude Windows 11 itself. Check the [manifest guidance](manifest.md) and the plugin's actual requirements before changing the floor.

If the app log reports `Attempt to register unexpected connection` just after linking or restarting, let the reload finish. Check for a later connection before restarting only that plugin once. Verify a live press as well as the connection.

For a linked development bundle that exits without a plugin log, check the resolved bundle path and whether the SDK can create and write its `logs` directory. Try creating an empty `logs` folder inside the disposable development bundle, then restart only that plugin. Confirm the connection and first action. Keep logs out of the installer. If it still fails, replay the extracted entry point with [registration arguments](isolated-build.md) and inspect the process error.

## A documented method, event, or CLI option is missing

For a TypeScript error, check the installed SDK version and declarations. For a CLI option, compare the project-local executable's version and help with the `streamdeck` found on the shell path. An npm script can use a different CLI from the one in the terminal. For a missing event, open the installed SDK's `docs/references/websocket/plugin.mdx` for backend traffic or `ui.mdx` for Property Inspector traffic. Follow the page's imports to the event definitions and confirm the host version supports the event. See `official-sources.md` for older packages.

## Plugin does not appear or run

1. Run the repository's one-shot build.
2. Run `streamdeck validate <plugin-uuid>.sdPlugin`.
3. Confirm the `.sdPlugin` directory name matches the manifest `UUID`.
4. Confirm the manifest `CodePath` exists after the build.
5. Confirm the manifest action UUIDs match their `@action({ UUID })` implementations.
6. Confirm the plugin is linked/installed in the local Stream Deck development environment.
   If opening a rebuilt installer reports “already installed,” compare the installed entry point and assets with the new package. Give a revised test installer a higher manifest version, install it over the previous build, and confirm the files match before repeating the test. Preserve configured placements when testing an upgrade.
7. Inspect `*.sdPlugin/logs/` for plugin messages. If the process exits before the SDK creates its log, check the host logs under `%APPDATA%\Elgato\StreamDeck\logs\` on Windows or `~/Library/Logs/ElgatoStreamDeck/` on macOS. Match the plugin UUID and restart time. On Windows, a per-plugin process log in this directory can contain startup stderr.

If a newly linked Windows plugin shows a warning on press, inspect the first startup error. For an `ENOENT` creating the bundle's `logs` directory, use `streamdeck list` to verify the link target and confirm its manifest exists. Create the missing `logs` directory inside that source bundle, then run `streamdeck restart <plugin-uuid>`. Verify that the action displays its initial state and responds to a fresh press.

After a fresh Stream Deck install/update, the app may temporarily be running elevated on Windows; Elgato's getting-started guide notes that restarting Stream Deck can resolve a generated/linked plugin not appearing.

Before reinstalling, save the plugin logs for the failing run; uninstalling removes them. Use `streamdeck list` to inspect development links and their target paths, then `streamdeck list --all` to include normally installed plugins. Match the UUID and location to the bundle you rebuilt.

If a plugin builds locally but fails to start on a clean machine, check the manifest's Node major in the [host runtime table](https://docs.elgato.com/streamdeck/sdk/introduction/plugin-environment/). From Stream Deck 7.1, the host downloads the requested runtime. Check the host log for download or launch errors, restore network access if the initial download failed, and restart the plugin. On Mac, compare the OS minor version to the selected [runtime requirements](manifest.md#minimal-current-generation-shape). The Node version printed by your terminal describes the development machine's toolchain.

## A native dependency loads in development but fails after installation

Check the installed bundle for the native module and its binary for the target OS and CPU. A dependency in the development project's root `node_modules` can mask a missing file in the package. Elgato's [Image Resizer example](https://github.com/elgatosf/streamdeck/tree/main/examples/image-resizer) keeps `sharp` external to Rollup and installs its platform dependencies inside `.sdPlugin`. Adapt the packaging to your module and exercise the native operation from the installed artifact on each supported OS and architecture.

If a smaller architecture-specific package is necessary, retain shared JavaScript dependencies alongside the matching native binary and its libraries. For example, `sharp` 0.34.5 uses `@img/colour` on Apple silicon as well as the Darwin-specific packages. Extract the finished package outside your project, use the Stream Deck runtime to resize and decode a bundled image, then test the action in Stream Deck. These checks pinpoint whether a failure occurs while loading the module or while handling the key press.

## Plugin code changes are not reflected

For the standard scaffold, use:

```bash
npm run watch
```

The generated watch command rebuilds source changes and restarts the plugin. If not using the watcher, rebuild and restart explicitly:

```bash
npm run build
streamdeck restart <plugin-uuid>
```

Inspect `package.json` before assuming the project uses the standard scripts.

## Property inspector debugging

If the bundle checker reports `AMBIGUOUS_RESOURCE`, inspect the whole referenced path for sibling names that differ only in case or Unicode spelling. Give distinct assets distinct names and update their references. For an image missing on just one display, inspect the selected `srcset` URL and CSS in the extracted package. A copied nonbreaking space (`%C2%A0`) can be part of the filename. Repack and check both display densities.

Enable developer mode when needed:

```bash
streamdeck dev
```

If this workflow enabled developer mode and it was previously disabled, restore it
after debugging with `streamdeck dev --disable`.

With the PI visible in Stream Deck, inspect it using the local debugger:

```text
http://localhost:23654/
```

If a PI does not appear or load, isolate the first failing boundary in order:

1. HTML load: validate `PropertyInspectorPath`, path precedence, and bundled file existence.
2. Script load: inspect console/network errors and confirm local dependencies resolve.
3. Bridge readiness: verify `sdpi-components` initialization or the repository's
   established custom/legacy bridge without replacing that stack during diagnosis.
4. Action context: ensure the expected action is selected and visible; only active PI
   pages appear in the debugger.
5. Change a setting in the PI and observe the plugin's settings event. Separately read the setting and check the returned value.
6. Custom messaging: trace `sendToPlugin` and `sendToPropertyInspector` separately
   after settings persistence works.

## Dial layout does not render

- Validate the layout JSON against the current touch-strip layout reference.
- Keep every item inside the 200×100px canvas.
- Confirm layout item keys used by `setFeedback` match the layout definition.
- Prefer a built-in layout first when isolating whether the failure is custom layout JSON or action logic.
- Do not use the removed `dialPress` event; use `onDialDown`/`onDialUp`.

## Settings appear stale

- Prefer settings delivered in action event payloads where available.
- On SDK 3, use the returned value of a read for initialization. Check PI-originated changes with the matching action or global event.
- Confirm PI components persist to the intended scope (`setting`, and `global` only when intended).
- Remember action settings belong to one action instance; global settings are plugin-wide.

## Runtime debugging

Use `streamDeck.logger` for diagnostics so messages land in supported plugin logs.

If Node debugger attachment is needed, use the manifest's documented `Nodejs.Debug` configuration and developer mode rather than adding ad hoc debug servers.

## CI or agent environments without Stream Deck

If Stream Deck/CLI/hardware is unavailable:

- run build/type-check/lint/tests that exist
- inspect manifest and generated paths statically
- do not claim runtime/device verification occurred
- state the exact remaining Stream Deck/manual checks

Official references:

- https://docs.elgato.com/streamdeck/sdk/introduction/getting-started/
- https://docs.elgato.com/streamdeck/sdk/guides/ui/
- https://docs.elgato.com/streamdeck/sdk/guides/logging/
- https://docs.elgato.com/streamdeck/cli/commands/validate/
- https://docs.elgato.com/streamdeck/cli/commands/restart/
