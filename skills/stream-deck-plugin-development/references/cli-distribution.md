# CLI, Validation, Packaging, and Distribution

Official CLI docs: https://docs.elgato.com/streamdeck/cli/intro/
Official distribution guide: https://docs.elgato.com/streamdeck/sdk/introduction/distribution/

## Install CLI

Inspect and record the existing and current published versions first:

```bash
streamdeck -v
npm view @elgato/cli version
```

If the CLI is missing or needs an update, obtain authorization before changing the
global toolchain, install the resolved version explicitly, and verify it afterward.
The official docs use `@latest`; recording the resolved version makes the run
reproducible.

Current CLI development prerequisites are Node.js 24+ and Stream Deck 7.1+.

## Core commands

Create/scaffold:

```bash
streamdeck create
```

Developer mode:

```bash
streamdeck dev
streamdeck dev --disable
```

Developer mode enables Node debugger attachment and PI debugging at `http://localhost:23654/`.
Restore the prior developer-mode state after a temporary debugging session.

Link a plugin directory:

```bash
streamdeck link <plugin-uuid>.sdPlugin
```

The directory name must match the plugin UUID and end in `.sdPlugin`.

List linked plugins:

```bash
streamdeck list
streamdeck list --all
```

Restart:

```bash
streamdeck restart <plugin-uuid>
```

On Stream Deck 7.1, the app can receive a restart request and refuse it when developer mode is off. If the old code keeps running, check the Stream Deck app log for `Feature only enabled in developer mode`. With the maker's permission, run `streamdeck dev`, retry the restart and confirm the plugin reconnects and shows the changed behavior. Restore the previous mode when finished.

Stop:

```bash
streamdeck stop <plugin-uuid>
```

Unlink:

```bash
streamdeck unlink <plugin-uuid>
```

Do not use `--delete` casually; it can remove a normally installed plugin rather than merely a linked development plugin.

When removing a disposable installation, verify the result with `streamdeck list --all` and check its installed path. On Windows, `unlink --delete` can stop a plugin and still report `EPERM`, leaving its bundle on disk. Preserve any logs you need, close the inspector for that plugin, and verify its UUID and location before retrying removal.

Validate:

```bash
streamdeck validate <plugin-uuid>.sdPlugin
```

In CI, `--no-update-check` is recommended to prevent schema/rule updates during the pipeline:

```bash
streamdeck validate <plugin-uuid>.sdPlugin --no-update-check
```

Package:

```bash
streamdeck pack <plugin-uuid>.sdPlugin --output dist/
```

`pack` validates before creating the `.streamDeckPlugin` installer.

Useful options include:

```bash
streamdeck pack <plugin>.sdPlugin --dry-run
streamdeck pack <plugin>.sdPlugin --output dist/
streamdeck pack <plugin>.sdPlugin --version "1.2.3.0"
```

`--version` writes the supplied version to the manifest before packaging; do not use it casually during local validation.

Use a four-part manifest version (for example, `1.2.3.0`) before packing a release. The CLI can pad a shorter version and write it back even without `--version`. Check the manifest diff after packing. Lock the final source manifest and the resulting installer for release QA.

## .sdignore

Place `.sdignore` in the root of the `.sdPlugin` bundle next to the manifest. Syntax follows `.gitignore` conventions.

By default, pack excludes `.git`, `/.env*`, `*.log`, and `*.js.map`.

Keep development-only files and secrets out of packages.

### Test the packaged plugin

After `pack`, extract the exact installer you plan to distribute into a new, empty directory. Run the skill's resource checker on the extracted bundle. An ignore rule can omit a required script even when the source bundle and CLI validation pass. Reusing a previous extraction can hide the omission behind an older copy of the file.

```sh
python3 -m zipfile -e "dist/<plugin-uuid>.streamDeckPlugin" "<new-empty-directory>"
python3 "<skill-root>/scripts/bundle_self_containment.py" "<new-empty-directory>/<plugin-uuid>.sdPlugin"
```

If the inspector checker reports a missing resource, compare the path with the build and `.sdignore`. Correct the build or rule, repack, and repeat in another empty directory.

Install the exact candidate and trigger each action that loads files on first use. A plugin can register and display its initial title even when a module imported by the first key press is missing. Check the result of the press (for example, the count saved and the title updated). If the action alerts, inspect the plugin log for the missing path and compare it with the archive contents. For a configurable action, change a setting in the packaged inspector and repeat the action.

## Recommended validation sequence

1. Inspect `package.json` scripts.
2. Run the one-shot build (`npm run build` in the standard scaffold).
3. Run repo lint/tests when defined and relevant.
4. Run `streamdeck validate` for the plugin bundle when CLI access is available.
5. Runtime-test in Stream Deck when the behavior cannot be established statically.
6. Run `streamdeck pack` only for release/distribution work.

## DRM

Current DRM compatibility requirements include:

- Node.js plugin uses `@elgato/streamdeck` v2+.
- `SDKVersion` is `3`.
- `Software.MinimumVersion` is `6.9` or higher.

DRM-protected output is produced after upload/processing in Maker Console, not merely by local packaging.

For DRM-compatible plugins, distributed files are treated as immutable and the manifest is protected; do not design runtime behavior that modifies distributed files or depends on reading the manifest at runtime.

## Marketplace publishing

Before submitting a version to Maker Console:

1. Check the listing’s device and OS claims against the candidate and its test evidence.
2. Prepare English listing copy and media. Check the name, description, release notes, and imagery for accuracy and rights.
3. If the plugin requires hardware or integrates with a paid service, include a video demonstrating that it works.
4. Validate the bundle, pack the `.streamDeckPlugin`, and submit that version for review.

Use the live [listing guidelines](https://docs.elgato.com/guidelines/products/) and [Maker review process](https://docs.elgato.com/maker-console/review-process/) for submission requirements.
