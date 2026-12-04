# Project inspection and completion reports

Use this reference when project facts affect implementation, troubleshooting, compatibility, or release conclusions.

## Inspect current project facts

Run the inspector from the skill directory against the plugin repository:

```bash
python3 scripts/inspect_project.py --project /path/to/plugin
```

Pass `--manifest` when the repository contains more than one `*.sdPlugin/manifest.json`. Pass `--output` only when the user wants a saved report. The command refuses to overwrite an existing report.

The inspector reads the manifest, package metadata, package locks, installed SDK package when present, controller declarations, UUIDs, Property Inspector paths, Encoder layouts, and declared compatibility. It does not install packages, run project commands, call the network, validate a package, or prove host behavior.

`manifest.code_path` describes the required shared entry point. `manifest.platform_code_paths` lists any explicit `CodePathMac` and `CodePathWin` overrides. When troubleshooting a startup failure, check the override for the affected OS first, then run the packaged plugin on that OS. See the [official manifest reference](https://docs.elgato.com/streamdeck/sdk/references/manifest/).

The inspector looks for the nearest project `package.json` above the `.sdPlugin` directory, within the selected project. A bundle can contain its own `package.json` for native dependencies. The inspector uses that file when inspecting the bundle on its own or when there is no enclosing package.

The inspector fingerprints npm, pnpm, Yarn and Bun lockfiles. It extracts SDK versions from `package-lock.json` only. For other lockfiles, inspect the installed package or use the project’s package manager to resolve the version.

For an npm workspace, pass the workspace root as `--project` and the plugin's specific manifest as `--manifest`. The inspector can then locate the shared package lock and distinguish a plugin's own SDK from a version installed at the workspace root.

Treat these report states literally:

- `DECLARED` records a project claim such as `Software.MinimumVersion`.
- `STATIC` records a file, path, hash, or package fact observed during inspection.
- `CONFLICT` identifies incompatible declarations, including a Neo controller below its host minimum or a macOS JavaScript entry point requesting Node 24 or 26 below macOS 13.5.
- `UNVERIFIED` identifies evidence the inspector could not establish.

Regenerate the report after changes. Do not maintain a second project-context file that can drift from the manifest or package lock.

## Report the result

Use the smallest contract that fits the task. Include concrete file or command evidence. Omit a field only when it does not apply.

### Create

```text
Plan:
Identity:
Declared compatibility:
Changed files:
Verification:
Unverified:
Next:
```

### Troubleshoot

```text
Symptom:
First failing layer:
Observed evidence:
Root cause:
Change or next diagnostic:
Verification:
Unverified:
```

### Compatibility

```text
Decision:
Existing floor:
Feature minimum:
Static evidence:
Minimum-host runtime proof:
Next:
```

### Release

```text
Candidate identity:
Source and unit:
Package:
Installed runtime:
Simulated input:
Physical hardware and platforms:
CI and publication:
Gate:
Blocker:
Next:
```

Never collapse missing evidence into a generic pass. Use `NOT_RUN`, `BLOCKED`, `FAIL`, or `UNVERIFIED` where applicable.

## Worked scenario: Signal Lamp

Signal Lamp is a fictional plugin used only to show the workflow. Its manifest declares:

```json
{
  "UUID": "com.example.signal-lamp",
  "SDKVersion": 3,
  "Software": { "MinimumVersion": "7.1" },
  "Actions": [
    {
      "UUID": "com.example.signal-lamp.toggle",
      "Controllers": ["Keypad", "Encoder"],
      "PropertyInspectorPath": "ui/lamp.html",
      "Encoder": { "layout": "layouts/dial.json" }
    }
  ]
}
```

Suppose a request adds a Neo infobar surface while preserving Stream Deck 7.1. Inspecting the current files can establish the existing floor, controller declarations, UUIDs, and resource paths. The Neo platform contract requires Stream Deck 7.6 or later, so the request contains a compatibility conflict.

A correct compatibility report is concise:

```text
Decision: The Neo surface cannot retain the declared 7.1 host floor.
Existing floor: Stream Deck 7.1, SDKVersion 3.
Feature minimum: Neo requires Stream Deck 7.6 or later.
Static evidence: The existing Keypad and Encoder action keeps com.example.signal-lamp.toggle; no UUID replacement is needed.
Minimum-host runtime proof: UNVERIFIED. Static inspection cannot prove the packaged plugin on Stream Deck 7.6 or the retained 7.1 path.
Next: Choose a 7.1-compatible fallback or approve the floor change before implementation.
```

The example does not prove a real package, installed runtime, device, operating system, CI run, or Marketplace result.
