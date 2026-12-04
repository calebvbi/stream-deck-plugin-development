# Build and press a counter without Stream Deck

Use this for a **new** project when the desktop app is unavailable or linking isn't authorized. It uses Node 24, npm, Python 3 (for ZIP extraction) and a trusted npm registry. Run each line in order and stop on any failure. Use `npm.cmd` in Windows PowerShell if script execution is blocked, and `python3` where needed.

## Render the starter

Start in an empty scratch directory outside other Node projects. The CLI wizard links plugins. This recipe reads its version-specific template files directly. EJS executes code, so render only the trusted, pinned package. Keep both npm lockfiles for replay with `npm ci --ignore-scripts`.

```sh
mkdir tools
cd tools
npm init -y
npm install --ignore-scripts --save-exact @elgato/cli@1.10.6 ws@8.23.1
```

In the current `tools` directory, save as `render.cjs`. The example keeps the bundled ESM entry `bin/plugin.js` and its generated `bin/package.json`. It raises the [macOS minimum](manifest.md), removes debug and trace logging, and drops the remote-script inspector. The key increments by one without setup.

```js
const fs = require("node:fs");
const { createRequire } = require("node:module");
const cli = require.resolve("@elgato/cli/package.json");
const ejs = createRequire(cli)("ejs");
if (require(cli).version !== "1.10.6") throw Error("Review changed template");
const t = "node_modules/@elgato/cli/template";
const uuid = "com.example.count";
const data = { uuid, author: "Example", name: "Count", description: "Count key presses.",
  npm: { cli: "1.10.6", streamDeck: "3.0.7" }, isPreBuild: false };
const render = file => ejs.render(fs.readFileSync(t + "/" + file + ".ejs", "utf8"), data);
const p = "../counter";
const bundle = p + "/" + uuid + ".sdPlugin";
const base = "com.elgato.template.sdPlugin";
fs.mkdirSync(p); // Refuse to overwrite a project.
fs.mkdirSync(p + "/src/actions", { recursive: true });
fs.cpSync(t + "/" + base + "/imgs", bundle + "/imgs", { recursive: true });
fs.copyFileSync(t + "/AGENTS.md", p + "/AGENTS.md");
fs.copyFileSync(t + "/_.gitignore", p + "/.gitignore");
for (const file of ["tsconfig.json", "rollup.config.mjs"])
  fs.writeFileSync(p + "/" + file, render(file));
fs.writeFileSync(p + "/src/actions/increment-counter.ts", `
import { action, KeyDownEvent, SingletonAction, WillAppearEvent, WillDisappearEvent } from "@elgato/streamdeck";

type Settings = { count?: number | string; incrementBy?: number | string };

function integer(value: unknown, fallback: number): number {
  if (value === undefined) return fallback;
  if (typeof value === "string" && /^[+-]?[0-9]+$/.test(value.trim())) value = Number(value);
  return typeof value === "number" && Number.isSafeInteger(value) ? value : NaN;
}

@action({ UUID: "${uuid}.increment" })
export class IncrementCounter extends SingletonAction<Settings> {
  private counts = new Map<string, number>();

  override async onWillAppear({ action, payload }: WillAppearEvent<Settings>) {
    if (!action.isKey()) return;
    const count = integer(payload.settings.count, 0);
    if (Number.isNaN(count)) {
      this.counts.delete(action.id);
      await action.setTitle("Check");
      return;
    }
    this.counts.set(action.id, count);
    await action.setTitle(String(count));
  }

  override async onKeyDown({ action, payload }: KeyDownEvent<Settings>) {
    const { settings } = payload;
    const incrementBy = integer(settings.incrementBy, 1);
    const count = (this.counts.get(action.id) ?? integer(settings.count, 0)) + incrementBy;
    if (!Number.isSafeInteger(count)) {
      await action.setTitle("Check");
      await action.showAlert();
      return;
    }
    this.counts.set(action.id, count);
    await Promise.all([action.setSettings({ ...settings, incrementBy, count }), action.setTitle(String(count))]);
  }

  override onWillDisappear({ action }: WillDisappearEvent<Settings>) {
    this.counts.delete(action.id);
  }
}
`);
const entry = fs.readFileSync(t + "/src/plugin.ts", "utf8");
fs.writeFileSync(p + "/src/plugin.ts", entry.split("\n").filter(l => !l.includes('"trace"')).join("\n"));
const pkg = JSON.parse(render("package.json"));
delete pkg.scripts.watch; // The template restarts a live plugin after each rebuild.
fs.writeFileSync(p + "/package.json", JSON.stringify(pkg, null, 2));
const m = JSON.parse(render(base + "/manifest.json"));
m.OS.find(os => os.Platform === "mac").MinimumVersion = "13.5";
delete m.Nodejs.Debug;
delete m.Actions[0].PropertyInspectorPath;
fs.writeFileSync(bundle + "/manifest.json", JSON.stringify(m, null, 2));
```

From `tools`, build, validate and unpack your own archive into a fresh sibling directory. Keeping both dependency trees outside the extraction path helps catch missing bundled modules.

```sh
node render.cjs
cd ../counter
npm install --ignore-scripts
npm exec --no -- tsc --noEmit
npm run build
npm exec --no -- streamdeck validate com.example.count.sdPlugin --no-update-check
npm exec --no -- streamdeck pack com.example.count.sdPlugin --no-update-check
mkdir ../extracted
python -m zipfile -e com.example.count.streamDeckPlugin ../extracted
cd ../tools
```

The generated `counter/AGENTS.md` points to documentation shipped with the installed SDK and CLI. Run `npm audit` in both projects before reuse.

## Exercise the packaged backend

In `tools`, save as `press.mjs` and run `node press.mjs`. The loopback server supplies synthetic registration and key events. It records settings by placement and feeds them back on subsequent events.

```js
import { WebSocketServer } from "ws";
import { spawn } from "node:child_process";
import { on, once } from "node:events";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

const cwd = "../extracted/com.example.count.sdPlugin";
const m = JSON.parse(readFileSync(cwd + "/manifest.json"));
const device = { id: "deck", name: "Deck", type: 0, size: { columns: 5, rows: 3 } };
const info = { application: { version: "7.1.0", language: "en", platform: "windows" },
  plugin: { uuid: m.UUID, version: m.Version }, devices: [device] };
const server = new WebSocketServer({ host: "127.0.0.1", port: 0 });
await once(server, "listening");
const child = spawn(process.execPath, [m.CodePath, "-port", String(server.address().port),
  "-pluginUUID", "session", "-registerEvent", "registerPlugin", "-info", JSON.stringify(info)],
  { cwd, stdio: "inherit" });
const signal = AbortSignal.timeout(10000);
try {
  const [socket] = await once(server, "connection", { signal });
  const messages = on(socket, "message", { signal });
  async function next(event, context) {
    for (;;) {
      const msg = JSON.parse((await messages.next()).value[0]);
      if (!["registerPlugin", "setSettings", "setTitle", "showAlert"].includes(msg.event)) continue;
      assert.equal(msg.event, event);
      assert.equal(msg.context, context);
      return msg;
    }
  }
  assert.equal((await next("registerPlugin")).uuid, "session");
  const saved = { A: { count: "0", incrementBy: "1" }, B: {} };
  function send(event, context) {
    socket.send(JSON.stringify({ event, context, device: device.id, action: m.Actions[0].UUID,
      payload: { controller: "Keypad", isInMultiAction: false, settings: saved[context],
        coordinates: { column: context === "A" ? 0 : 1, row: 0 } } }));
  }
  async function check(event, context, count) {
    if (event === "keyDown") {
      saved[context] = (await next("setSettings", context)).payload;
      assert.equal(saved[context].count, count);
    }
    assert.equal((await next("setTitle", context)).payload.title, String(count));
    console.log(event, context, count);
  }
  for (const key of "AB") {
    send("willAppear", key);
    await check("willAppear", key, 0);
  }
  for (const key of "ABA") send("keyDown", key);
  await check("keyDown", "A", 1);
  await check("keyDown", "B", 1);
  await check("keyDown", "A", 2);
  saved.A.incrementBy = "bad";
  send("keyDown", "A");
  assert.equal((await next("setTitle", "A")).payload.title, "Check");
  await next("showAlert", "A");
  saved.A.incrementBy = 1;
  send("willDisappear", "A");
  send("willAppear", "A");
  await check("willAppear", "A", 2);
} finally {
  child.kill();
  for (const socket of server.clients) socket.terminate();
  server.close();
}
```

Expect exit 0 with counts A0, B0, A1, B1, A2, then an alert without a settings write and A2 on reappearance. The first two presses of A carry the same old settings. The action owns the count while visible, advances it before sending updates and reloads it from settings on appearance. Other settings come from each press. Decimal integer strings are accepted. `Check` means an invalid value or unsafe sum. The action leaves stored settings alone. Correct the input, then reload the placement. For a disposable test key, place a fresh copy.

Keep the transcript and archive hash. Verify installation, persistence and rendering on a real host with permission. This local example has not been cleared for redistribution. For your own action, replace every occurrence of `com.example.count` before rendering and assert its user-visible effect independently.
