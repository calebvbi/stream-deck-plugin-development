# Stream Deck Plugin Development

[![Validate](https://github.com/calebvbi/stream-deck-plugin-development/actions/workflows/validate.yml/badge.svg)](https://github.com/calebvbi/stream-deck-plugin-development/actions/workflows/validate.yml)

![A graphite sketch becomes a glossy Stream Deck key with a softly lit blue play icon.](docs/images/cover.webp)

**Describe what you want one press to do.** Use this independent Agent Skill to build a Stream Deck plugin with the official Node.js SDK, fix an existing plugin or prepare one for distribution.

Install the skill in your AI agent, then [try two presses](#use). The agent builds the plugin you install in Stream Deck. You can [read the instructions your agent follows](skills/stream-deck-plugin-development/SKILL.md).

## Install

**Updating an existing copy?** Back up edits and extra files inside your installed `stream-deck-plugin-development` folder. Reinstalling can replace the entire folder.

For your first plugin, open an empty folder in your agent-enabled editor. For a repair, open the existing project. With Node.js, npm, Git and internet access, run the [`skills`](https://skills.sh/) CLI in that folder’s terminal. This installs from `main`, which can change between installs.

```bash
npx --yes skills@1.5.23 add https://github.com/calebvbi/stream-deck-plugin-development/tree/main --skill stream-deck-plugin-development
```

Select your agent and the project install option. Confirm the installer reports “Installation complete”, then open the project in your agent.

<details>
<summary>Tagged, global and local installs</summary>

For a reproducible project install, use the tagged release below. It stays at `v0.1.0` even when `main` changes. If a walkthrough names a specific version, use that version.

```bash
npx --yes skills@1.5.23 add https://github.com/calebvbi/stream-deck-plugin-development/tree/v0.1.0 --skill stream-deck-plugin-development
```

To install the tagged version globally for selected agents, use the following command. Replace `/tree/v0.1.0` with `/tree/main` for the latest merged changes.

```bash
npx --yes skills@1.5.23 add https://github.com/calebvbi/stream-deck-plugin-development/tree/v0.1.0 --skill stream-deck-plugin-development --agent claude-code cursor codex grok --global
```

For an unattended global install, review the source and agent list, then append `--yes` after `--global` to accept the installer's defaults. The first `--yes` applies only to `npx`. Confirm the installer reports “Installation complete” before using the skill.

To try changes from a local checkout, open a terminal in your plugin project and pass the path to the skill repository in place of the GitHub URL. For example, if both projects share a parent directory, run:

```sh
npx --yes skills@1.5.23 add ../stream-deck-plugin-development --skill stream-deck-plugin-development --agent codex --copy
```

You can also copy `skills/stream-deck-plugin-development` into an Agent Skills directory supported by your agent.

</details>

## Use

![A Stream Deck key displays one and then two as it counts presses.](docs/images/use.webp)

For this first build, use Node.js 24 with npm and the Stream Deck desktop app. Paste this request into your agent’s chat.

```text
Use stream-deck-plugin-development to build a private, offline tally key.
Start at zero and add one per press. Each key should keep its own count.
Make the number large, high-contrast and easy to read at a glance.
Give me the installer and show me how to try it.
```

Open the resulting `.streamDeckPlugin` in Stream Deck. Drag the action onto two empty keys on your device or Virtual Stream Deck, if available. Press the first twice. It should show **1**, then **2**. The second should still show **0**.

### Make it yours

- **Build** — “During a recording I need to mark good takes. Save each press with its time in a local file. Show me if the save fails.”
- **Repair** — “My plugin loads, but turning the dial does nothing. Reproduce it and fix it without changing my saved actions or minimum supported version.”
- **Share or sell** — “Turn my private plugin into a download. Keep my existing keys working and help a new user set it up without me.” See the [product guide](skills/stream-deck-plugin-development/references/maker-launch.md).

## Requirements

- An AI agent or IDE that supports the Agent Skills format.
- Python 3.10 or newer to run the three bundled, standard-library-only helpers.
- The Stream Deck CLI, Stream Deck desktop app, and physical hardware only when the requested validation requires them.
- Node.js and Stream Deck versions appropriate to the plugin being created or maintained.

## Portable skill structure

![An instruction sheet, tabbed references, and a punched program card unfold from a paper folder.](docs/images/structure.webp)

```text
skills/stream-deck-plugin-development/
├── SKILL.md
├── references/
└── scripts/
```

The payload has no vendor-specific frontmatter, private paths, credentials, network-dependent helpers, or hidden local dependencies. The helpers inspect a selected project, create a QA matrix, and verify Property Inspector resource self-containment.

## Validate a checkout

```bash
python3 scripts/validate_publication.py
npx --yes skills@1.5.23 add . --list
```

On Windows with the Python launcher, use `py -3 scripts/validate_publication.py` for the first command. The helpers require Python 3.10 or newer.

The publication validator checks the repository allowlist, skill frontmatter, topic routing, relative links, Python syntax, helper entry points, accidental private paths, common secret formats, generated files, and duplicate long-form context.

## Compatibility status

![A recorded signal appears on a lit key beside an unfinished sketch of a physical dial.](docs/images/compatibility.webp)

- Clean explicit and organic discovery has been tested in Codex and Claude Code.
- In Grok Build CLI 2.0.9, run `grok inspect --json` from your plugin project. Under `skills`, look for `stream-deck-plugin-development`, its source path, and `userInvocable: true`.
- In the Windows editor distributed as Cursor 3.33.10 (displayed as Grok Build), open **Customize**, then search for `stream-deck-plugin-development` under **Skills**. In a blank project, the editor used the skill to build and package a plugin. After installation on Windows, its two keys worked independently on Virtual Stream Deck. The standalone CLI check covers skill discovery.
- Static and package checks do not prove installed Stream Deck behavior or physical-device behavior. Require causal runtime evidence when the task depends on it.
- Version-sensitive platform guidance should be rechecked against the official sources routed by the skill before a release.

## Support and security

Use [GitHub Issues](https://github.com/calebvbi/stream-deck-plugin-development/issues) for reproducible bugs and documentation problems. Use [private vulnerability reporting](https://github.com/calebvbi/stream-deck-plugin-development/security/advisories/new) for security-sensitive reports. Do not include credentials, private paths, customer data, or unpublished plugin packages in a public issue.

See [SUPPORT.md](SUPPORT.md), [SECURITY.md](SECURITY.md), and [CONTRIBUTING.md](CONTRIBUTING.md) before reporting or proposing a change.

## License and trademarks

The repository is available under the [MIT License](LICENSE).

Stream Deck and Elgato are trademarks of Corsair Memory, Inc. This independent community project is not affiliated with or endorsed by Elgato, Corsair, OpenAI, Anthropic, Cursor, or xAI. Product names identify compatibility targets only.
