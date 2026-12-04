# Stream Deck Plugin Development

[![Validate](https://github.com/calebvbi/stream-deck-plugin-development/actions/workflows/validate.yml/badge.svg)](https://github.com/calebvbi/stream-deck-plugin-development/actions/workflows/validate.yml)

![A graphite sketch becomes a glossy Stream Deck key with a softly lit blue play icon.](docs/images/cover.webp)

An independent Agent Skill for creating, maintaining, testing, troubleshooting, and packaging Elgato Stream Deck plugins built with the official Node.js SDK.

The skill routes an AI agent to focused guidance for manifests, actions, keys, dials, Neo, Property Inspectors, settings, profiles, animation, troubleshooting, package validation, and evidence-based QA. It preserves an existing plugin's compatibility floor unless a requested change requires otherwise.

## Install

To use the latest changes merged into `main`, run the [`skills`](https://skills.sh/) CLI from your plugin project. This branch can change between installs.

```bash
npx --yes skills@1.5.23 add https://github.com/calebvbi/stream-deck-plugin-development/tree/main --skill stream-deck-plugin-development
```

For a reproducible project install, use the tagged release candidate below. It excludes changes merged after the tag.

```bash
npx --yes skills@1.5.23 add https://github.com/calebvbi/stream-deck-plugin-development/tree/v0.1.0-rc.4 --skill stream-deck-plugin-development
```

To install the tagged version globally for selected agents, use the following command. Replace `/tree/v0.1.0-rc.4` with `/tree/main` for the latest merged changes.

```bash
npx --yes skills@1.5.23 add https://github.com/calebvbi/stream-deck-plugin-development/tree/v0.1.0-rc.4 --skill stream-deck-plugin-development --agent claude-code cursor codex grok --global
```

For an unattended global install, review the source and agent list, then append `--yes` after `--global` to accept the installer's defaults. The first `--yes` applies only to `npx`. Confirm the installer reports “Installation complete” before using the skill.

To try changes from a local checkout, open a terminal in your plugin project and pass the path to the skill repository in place of the GitHub URL. For example, if both projects share a parent directory, run:

```sh
npx --yes skills@1.5.23 add ../stream-deck-plugin-development --skill stream-deck-plugin-development --agent codex --copy
```

You can also copy `skills/stream-deck-plugin-development` into an Agent Skills directory supported by your agent.

## Use

![A Stream Deck key displays one and then two as it counts presses.](docs/images/use.webp)

Ask your agent to use `stream-deck-plugin-development`, or make an ordinary Stream Deck request such as:

- Create a Stream Deck plugin with a key action, dial action, and Property Inspector.
- Diagnose why this existing plugin does not load.
- Add bounded animation that stops cleanly when an action disappears.
- Validate and package this plugin for distribution.

The agent should inspect the target project before making compatibility decisions, load only the references relevant to the task, and keep source, package, installed-runtime, simulated-input, and physical-hardware evidence separate.

For a first plugin, try “Create a key that counts presses and displays the count.” The agent can use the official CLI scaffold and its bundled SDK docs. Press the key twice in Stream Deck and check that the display advances twice. When the behavior is verified, ask the agent to validate and pack the installer.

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
- In the Windows editor distributed as Cursor 3.33.10 (displayed as Grok Build), open **Customize**, then search for `stream-deck-plugin-development` under **Skills**. In a blank project, the editor used the skill to build and package a two-key cue timer. We installed it on Windows and verified that each timer started and stopped independently on Virtual Stream Deck. The standalone CLI check covers skill discovery.
- Static and package checks do not prove installed Stream Deck behavior or physical-device behavior. Require causal runtime evidence when the task depends on it.
- Version-sensitive platform guidance should be rechecked against the official sources routed by the skill before a release.

## Support and security

Use [GitHub Issues](https://github.com/calebvbi/stream-deck-plugin-development/issues) for reproducible bugs and documentation problems. Use [private vulnerability reporting](https://github.com/calebvbi/stream-deck-plugin-development/security/advisories/new) for security-sensitive reports. Do not include credentials, private paths, customer data, or unpublished plugin packages in a public issue.

See [SUPPORT.md](SUPPORT.md), [SECURITY.md](SECURITY.md), and [CONTRIBUTING.md](CONTRIBUTING.md) before reporting or proposing a change.

## License and trademarks

The repository is available under the [MIT License](LICENSE).

Stream Deck and Elgato are trademarks of Corsair Memory, Inc. This independent community project is not affiliated with or endorsed by Elgato, Corsair, OpenAI, Anthropic, Cursor, or xAI. Product names identify compatibility targets only.
