# Official Sources

Reviewed on 2026-12-03 against SDK 3.0.7, CLI 1.10.6 and schemas 0.6.0. Check the installed package docs for the version in the plugin’s lockfile.

## Core SDK

### Find documentation for the installed version

| Question | Where to look |
|---|---|
| How do I build my first action? | Follow the project's `AGENTS.md` to `node_modules/@elgato/streamdeck/AGENTS.md`. In SDK 3.0.7 it links to `docs/introduction/getting-started.mdx`. The worked example is alongside it in `your-first-changes.mdx`. |
| Which fields or messages does this version support? | In the SDK package, open `docs/references/manifest.mdx`, `layouts.mdx`, or the relevant page under `websocket/`. When the page imports a relative `.g.mdx` file, open that file for the generated definitions. Check the installed SDK types for the Node.js API. |
| Which flags does this CLI accept? | Open the matching `@elgato/cli/AGENTS.md`. CLI 1.10.6 links to `docs/intro.mdx` and `docs/commands/`. Compare the relevant command page with that executable's `--help`. |

If the project links are missing, check the installed packages and lockfile. A production-only install can omit the CLI. For a global npm CLI, locate its package under `npm root -g` and compare its version with `streamdeck -v`. Older releases can lack the documentation files.

On the Maker site, the current SDK and CLI use separate unversioned roots. For an older SDK, select its historical version; for example, [SDK v2 Getting Started](https://docs.elgato.com/streamdeck/sdk/v2/introduction/getting-started/). Check the version shown on the page. For patch-specific behavior, use the installed package or its corresponding upstream revision. Use the site's published navigation for versions available online.

### Current guides

- Getting Started: https://docs.elgato.com/streamdeck/sdk/introduction/getting-started/
- [Your first changes to the scaffold](https://docs.elgato.com/streamdeck/sdk/introduction/your-first-changes/)
- [SDK design guidelines for icons, layouts, feedback and inspectors](https://docs.elgato.com/streamdeck/sdk/style-guide/plugin-guidelines/)
- Plugin Environment: https://docs.elgato.com/streamdeck/sdk/introduction/plugin-environment/
- Distribution: https://docs.elgato.com/streamdeck/sdk/introduction/distribution/
- Actions: https://docs.elgato.com/streamdeck/sdk/guides/actions/
- Keys: https://docs.elgato.com/streamdeck/sdk/guides/keys/
- Dials & Touch Strip: https://docs.elgato.com/streamdeck/sdk/guides/dials/
- Settings: https://docs.elgato.com/streamdeck/sdk/guides/settings/
- Property Inspectors: https://docs.elgato.com/streamdeck/sdk/guides/ui/
- Devices: https://docs.elgato.com/streamdeck/sdk/guides/devices/
- Profiles: https://docs.elgato.com/streamdeck/sdk/guides/profiles/
- Embedded Resources: https://docs.elgato.com/streamdeck/sdk/guides/resources/
- System: https://docs.elgato.com/streamdeck/sdk/guides/system/
- Deep-Linking: https://docs.elgato.com/streamdeck/sdk/guides/deep-linking/
- App Monitoring: https://docs.elgato.com/streamdeck/sdk/guides/app-monitoring/
- Logging: https://docs.elgato.com/streamdeck/sdk/guides/logging/
- Localization: https://docs.elgato.com/streamdeck/sdk/guides/i18n/
- Manifest: https://docs.elgato.com/streamdeck/sdk/references/manifest/
- Layouts: https://docs.elgato.com/streamdeck/sdk/references/layouts/
- Neo Infobar: https://docs.elgato.com/streamdeck/sdk/guides/neo-infobar/
- SDK 3 migration: https://docs.elgato.com/streamdeck/sdk/upgrading/v3/
- [SDK 2 migration for older projects](https://docs.elgato.com/streamdeck/sdk/upgrading/v2/)
- Stream Deck Changes: https://docs.elgato.com/streamdeck/sdk/references/changelog/

When troubleshooting a message, check the reference for the side sending or receiving it. The [plugin](https://docs.elgato.com/streamdeck/sdk/references/websocket/plugin/) and [Property Inspector](https://docs.elgato.com/streamdeck/sdk/references/websocket/ui/) have different commands and events. Check the [WebSocket API changes](https://docs.elgato.com/streamdeck/sdk/references/websocket/changelog/) against the oldest supported host.

## CLI

- CLI Introduction: https://docs.elgato.com/streamdeck/cli/intro/
- create: https://docs.elgato.com/streamdeck/cli/commands/create/
- dev: https://docs.elgato.com/streamdeck/cli/commands/dev/
- link: https://docs.elgato.com/streamdeck/cli/commands/link/
- list: https://docs.elgato.com/streamdeck/cli/commands/list/
- restart: https://docs.elgato.com/streamdeck/cli/commands/restart/
- stop: https://docs.elgato.com/streamdeck/cli/commands/stop/
- unlink: https://docs.elgato.com/streamdeck/cli/commands/unlink/
- validate: https://docs.elgato.com/streamdeck/cli/commands/validate/
- pack: https://docs.elgato.com/streamdeck/cli/commands/pack/

## Property Inspector Components

- sdpi-components: https://sdpi-components.dev/
- Stream Deck Client: https://sdpi-components.dev/docs/helpers/stream-deck-client
- Data Sources: https://sdpi-components.dev/docs/helpers/data-source
- PI Localization: https://sdpi-components.dev/docs/helpers/localization

## Marketplace/design

- Plugin Guidelines: https://docs.elgato.com/guidelines/stream-deck/plugins/
- Elgato icon search and size variants: https://docs.elgato.com/resources/icons/
- Official icon files, package usage and license: https://github.com/elgatosf/icons
- Code Linting: https://docs.elgato.com/streamdeck/sdk/style-guide/linting/
- Product listing requirements: https://docs.elgato.com/guidelines/products/
- Maker Console review and demo requirements: https://docs.elgato.com/maker-console/review-process/

## Node.js compatibility

Use the [Elgato runtime table](https://docs.elgato.com/streamdeck/sdk/introduction/plugin-environment/) to check which Node.js versions a Stream Deck host can run. Use the [Node.js release schedule](https://nodejs.org/en/about/previous-releases) for toolchain support dates and the [Node-API reference](https://nodejs.org/api/n-api.html) for native-module ABI compatibility. Check native dependencies on each OS and CPU the plugin supports.

## Primary repository

- Elgato Stream Deck SDK: https://github.com/elgatosf/streamdeck
- Official plugin examples: https://github.com/elgatosf/streamdeck/tree/main/examples

Avoid old `developer.elgato.com` examples and deprecated sample repositories when current `docs.elgato.com` guidance or the current SDK repository covers the same topic.
