---
name: stream-deck-plugin-development
description: Create, develop, test, troubleshoot, package, and certify Elgato Stream Deck plugins that use the Node.js SDK. Use for Stream Deck repository or runtime work involving manifests, actions, keys, dials, Neo, Property Inspectors, settings, profiles, animation, Marketplace validation, or causal QA. Do not use for general TypeScript or third-party API work unless it changes Stream Deck behavior.
license: MIT
---

# Stream Deck plugin development

Use this skill for end-to-end Stream Deck plugin work with the official `@elgato/streamdeck` Node.js SDK.

Keep third-party APIs, OAuth providers, app-specific IPC, testing frameworks, and general TypeScript in the project's existing architecture. Apply this skill only where those systems meet Stream Deck.

## Use the right source

When sources conflict, use this order and report unresolved conflicts:

1. Approved project requirements and repository instructions define intended behavior.
2. The manifest, package lock, and existing implementation define the compatibility contract.
3. Follow the project's `AGENTS.md` to the installed SDK and CLI guides. Each package has its own version and entry point. For a missing guide, an older plugin, or a CLI that disagrees with its documentation, use the version lookup in `references/official-sources.md`.
4. Check the live manifest and layout schemas, runtime table, and migration guide for a proposed compatibility change.
5. This skill's references provide workflow guidance and maintained summaries.

Use current Node.js SDK APIs. Do not copy legacy SDK examples into a current plugin.

Bundled helpers require Python 3.10 or newer. Use the host's Python 3 launcher
(`python3`, `python`, or `py -3`); if none is available, perform the equivalent read-only
checks manually and report that the helper was not run.

## Choose a workflow

- Start with the task the maker is interrupting. Agree on the gesture, expected result, how soon feedback is useful, and what to do if it fails. Check the project before asking. If a consequential choice remains, ask one question with a recommendation and its tradeoff. Pick reversible defaults. Offer one useful refinement and make added setup, permissions or cost optional.
- For personal use, get one useful interaction working early. Give the maker a short, safe way to try it and say exactly what should change and what should stay untouched. Keep private workflows local when possible. Show how to change the most useful setting. For free or paid distribution, or converting a personal tool, use `references/maker-launch.md`.
- When the wizard must leave the installed app untouched, use `references/isolated-build.md` for a standalone build and packaged key test. Follow the template’s Windows OS version convention. Windows 11 reports NT 10.0.
- For dynamic key artwork, send a plugin-local path or an encoded image data URL. Check the actual outgoing value and two visibly different states on the key. See `references/keys.md`.
- For a new plugin, read `references/getting-started.md`, `references/manifest.md`, and `references/cli-distribution.md`. Define what the maker should see or control on the first use, what confirms success, and how a user recovers from an unavailable target. Choose the controller, settings, integration, compatibility floor, destination, distribution intent, and permanent plugin UUID before scaffolding.
- For interaction or visual design, read `references/plugin-guidelines.md` for artwork roles, Elgato's icon catalog and sizes. Use `references/property-inspector.md` to choose configuration controls. Before calling the design finished, view the populated action list, the key or feedback layout at its intended size, and the inspector with real settings. Try adjacent keys with the same long name ending in 1 and 2. Keep the distinguishing characters visible. Exercise the main interaction and a failure or empty state. If a resource goes missing, restore it. Before pressing again, check that the key and open inspector distinguish recovery from a pending retry.
- For a new action in an existing plugin, follow **Add an action** in `references/actions-events.md`. Exercise the new action after rebuilding.
- For implementation work, inspect `package.json`, the manifest, the package lock, and installed SDK types. When a manifest exists, run the skill’s `scripts/inspect_project.py` with `--project .` from the plugin root to get a fresh snapshot. Read only the references routed for the feature, then use the repository's existing build and test commands.
- For troubleshooting, reproduce the failure at the lowest available evidence layer. Run `scripts/inspect_project.py`, then read `references/troubleshooting.md` and the reference for the failing feature before changing source.
- For release or causal QA, read `references/qa-certification.md`. Lock the candidate identity before runtime testing, run the bundled Property Inspector closure verifier when a PI exists, and keep each evidence layer separate.

Treat inspector output as generated evidence, not a context file. Do not copy it into the project unless the user asks for an artifact.

Register every action and global event handler before `streamDeck.connect()`. Treat `connect()` as the final initialization step.

## Route by task

| Task | Read |
|---|---|
| Setup, scaffold, runtime requirements, file structure | `references/getting-started.md` |
| Manifest fields, UUIDs, compatibility, paths | `references/manifest.md` |
| Action registration and shared lifecycle/events | `references/actions-events.md` |
| Key behavior, states, images, temporary feedback | `references/keys.md` |
| Dials, touch strip, Neo Infobar layouts and feedback | `references/dials-layouts.md` |
| Animation, frame scheduling, lifecycle quiescence | `references/animation-runtime.md` |
| SDK 3 migration, settings events and credential storage | `references/settings.md` |
| Property Inspectors and sdpi-components | `references/property-inspector.md` |
| Device types, device events, profiles | `references/devices-profiles.md` |
| Controlling another app, keeping keys in sync, reconnecting, app monitoring, deep links, embedded resources, file exports and safe replacement, logging, localization | `references/platform-services.md` |
| CLI, validation, packaging, DRM, distribution | `references/cli-distribution.md` |
| Marketplace UX, images, and Property Inspector requirements | `references/plugin-guidelines.md` |
| Runtime, build, Property Inspector, and layout failures | `references/troubleshooting.md` |
| Causal action-matrix QA, candidate identity, evidence reports, release gates | `references/qa-certification.md` |
| Project inspection, completion-report contracts, synthetic worked scenario | `references/project-inspection.md` |
| Current official documentation links | `references/official-sources.md` |

## Preserve these invariants

- Preserve an existing plugin's declared compatibility unless the task requires a change. Map every new API or manifest field to its official introduction version before raising or relying on a minimum.
- Use documented SDK APIs, event names, manifest fields, layouts, controllers, and device types. Use installed types and official sources instead of guessing.
- Keep plugin and action UUIDs stable after publication. Keep manifest action UUIDs synchronized with `@action({ UUID })` implementations.
- Treat `Keypad`, `Encoder`, and `Neo` as distinct controller surfaces. Match every declared controller to its supported input and feedback contract.
- Store per-instance configuration in action settings and plugin-wide configuration in global settings. Keep developer and service secrets out of distributed plugins.
- Follow the Marketplace recommendation of at most 10 programmatic key or touch-strip updates per second. For periodic visuals, use one owner per `action.id`, bounded work, deduplication, backpressure, lifecycle cancellation, and idle quiescence. Read `references/animation-runtime.md` before implementing animation.
- Edit source and rebuild generated files under `*.sdPlugin/bin/`. Do not hand-edit compiled output.
- Distributed Property Inspector resources must close inside the plugin bundle. Reject remote executable/UI assets, missing local dependencies, unsafe paths, and symlinks; do not confuse runtime API calls with static dependencies.
- Keep source and unit tests, package validation, installed runtime, simulated input, physical hardware, platform, CI, and publication evidence separate. Identity changes invalidate downstream evidence.

## Prove completion

1. Record the inspected manifest, package, SDK version, and applicable repository instructions.
2. Build and type-check. Run the type checker separately if bundling can succeed with type errors. Run defined lint and tests when relevant.
3. For a plugin with a Property Inspector, bundle its static dependencies locally. Run `streamdeck validate <plugin-uuid>.sdPlugin` when the CLI is available. Before distribution, [test the packaged plugin](references/cli-distribution.md#test-the-packaged-plugin), including inspector resources and actions that load files on first use.
4. Confirm manifest and implementation UUIDs, settings paths, declared controllers, and generated output match.
5. For compatibility work, test the packaged plugin on the declared minimum host. An unchanged manifest is not compatibility proof.
6. For runtime work, install the packed candidate. On a first install, start on an empty key or controller. For an upgrade, start with configured placements from the previous package. Trigger the main action and check both its feedback at actual size and the promised result, such as a changed setting or the target app opening. Test a second placement if state can be shared, recovery from a likely interruption, and a plugin restart if state should persist. Record any remaining host or device checks.
7. For release certification or app-controlling actions, run the QA workflow and report every verdict and evidence layer separately.
8. Hand the maker the installer or requested source, the shortest setup path, the expected first result, and how to recover from the tested failure. Use the matching completion contract in `references/project-inspection.md` for the evidence.
