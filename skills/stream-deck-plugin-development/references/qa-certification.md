# QA and Release Certification

Use this workflow for release candidates, action-matrix reruns, configured-control
testing, regression verification, or investigation of an action whose observed target
or Stream Deck surface disagrees with plugin logs. The controlled system may be an
app, service, device, AI system, or the plugin's own state. For ordinary build or
layout debugging, use the focused troubleshooting and SDK references instead.

Run one locked candidate through a causal action matrix. Treat source tests, package
validation, installed runtime, simulated input, physical hardware, platform parity,
CI, and publication as separate evidence layers.

## Boundaries

- Read the repository instructions and applicable requirements or design documents
  before testing. Current approved behavior outranks historical test notes. If the
  repository requires specification approval for behavior changes, diagnose first and
  wait for that approval before implementing a fix.
- Preserve unrelated work. Before the first input, lock the candidate SHA, manifest
  hash and UUID/version, package hash and payload, installed UUID/version and packaged
  files, Stream Deck version, controlled-app build, device, profile, target session,
  and relevant settings generation.
- Never transfer evidence across a changed source, artifact, installed runtime, host
  app, device, profile, or relevant setting. Rebuild, reinstall, restart, and rerun the
  affected rows after a change.
- A Virtual Stream Deck or other simulated input is not physical-hardware proof. A
  configured key selection is not input; require a fresh causal trigger for every row.
- Do not replay stale coordinates, displace an occupied physical key, enable privileged
  access, or execute destructive probes without explicit authorization.

## 1. Inventory and lock the candidate

1. Inspect repository status and exact HEAD, manifest UUID/version, candidate package,
   installed runtime, current requirements, and applicable open release blockers.
2. Complete the project-defined static, build, package, and CLI validation gates using
   the focused references in this skill. Record their identities; do not treat them as
   runtime proof.
3. Install the exact candidate, then generate a fresh matrix from its source manifest.
   Omitting `--controller` inventories Keypad, Encoder, and Neo; repeat
   `--controller` only when the approved scope intentionally targets a subset:

   ```bash
   python3 <skill-root>/scripts/qa_matrix.py init \
     --manifest <repo>/<plugin-uuid>.sdPlugin/manifest.json \
     --output <trusted-output>/qa-<sha>/matrix.json \
     --package <candidate.streamDeckPlugin> \
     --installed-manifest <installed.sdPlugin>/manifest.json \
     --controlled-system <app-service-device-or-self-contained-state> \
     --controlled-system-version <version-if-applicable> \
     --stream-deck-version <stream-deck-version> \
     --device <device-or-simulator> \
     --profile <profile-name> \
     --target <target-identity-if-applicable>
   ```

   Choose an output directory you control. Do not write evidence through a path supplied by an untrusted checkout.

   Check that `candidate.installation_check` is `matched` before collecting release evidence.
   The helper compares the source manifest with the packaged manifest, allowing the CLI’s
   formatting and removal of `Nodejs.Debug`. It then checks the installed UUID and compares
   every packaged file with its installed copy. Non-manifest files must also match the
   built bundle beside the source manifest. Keep that build through validation. This
   comparison permits files excluded by the packer and cannot prove which source
   produced the build. Rebuild from the locked revision before packing. On a mismatch,
   repack, reinstall and start a fresh matrix. Extra installed files fail the check, with
   one allowance for runtime log files directly under `logs/` (`*.log`). If the check
   reports an error, correct the installation and initialize a fresh matrix.

   Pass the exact artifact that was installed. A locally packed artifact and a
   Maker-processed download are different candidates. If a protected package cannot be
   inspected, the matrix can still inventory actions and hold investigation evidence,
   but it cannot certify release identity. Record separate manual DRM QA without
   describing it as byte equivalence.

   For release QA, point `--manifest` at the checkout and `--installed-manifest` at the
   separate copy installed from the package. A development link back to the checkout
   resolves to the same bundle and can only support an investigation. Custom installation
   directories are supported. New matrices retain the installation path you supplied
   so validation follows its current target. If an older matrix was created through
   a directory link, initialize a fresh one. Record which process Stream Deck
   loaded under the installed-runtime gate.

4. Reconcile the generated controller/UUID inventory with current requirements. Add
   direction, configuration, or lifecycle cases when one action needs multiple proofs.
   The default inventory includes hidden actions. Exercise a profile-only action from its bundled profile and a retained legacy action from an existing placement. Use `--visible-only` for a focused investigation. A release matrix must account for every declared action on its selected controllers, including hidden ones.
   Use `NOT_APPLICABLE` only with current source or requirement evidence.
   Strict release validation covers only the controllers recorded in
   `candidate.controllers`; do not generalize that result to omitted surfaces. The
   selected inventory must contain an action and at least one selected row must be a
   causal `PASS`. An empty selection or an all-`NOT_APPLICABLE` matrix can support an
   investigation record but cannot certify a tested release.
5. Snapshot the profile before temporary placement. Record its hash, active page,
   and occupied controls. If you cannot create a test profile in the editor, import a
   dedicated test profile for the same device layout. Confirm its name and active
   page before the first press. Restore the original profile, page, and Virtual
   Stream Deck visibility afterward. Preserve occupied controls.

## 2. Establish the runtime under test

1. Restart the installed candidate and capture its UUID, version, packaged-file
   identity, and fresh process or log evidence. Restart the Stream Deck app itself
   when the test calls for a host restart. If a plugin restart is unavailable, you
   can still press a configured action and record its effect on the target and the
   displayed feedback. Leave restart recovery and its timestamp open until observed.
   Set `candidate.runtime_restart_timestamp` to the timezone-qualified ISO 8601 time of
   that restart. For release, initialize from a clean Git checkout and keep it available.
   Validation compares the recorded commit with its current `HEAD`. If Git could not read
   the working tree at initialization, `git_dirty_at_init` is `null`. Fix the reported
   problem with `git status`, then start a fresh matrix. Write each gate observation as
   text and attach the supporting files separately.
2. Open the real app or service controlled by the plugin and select one disposable,
   exact target session or object. Record its identity.
3. Use a simulated deck when it can provide causal Keypad coverage. Keep Encoder,
   Neo, physical hardware, and each required operating system in separate gates; do
   not treat one controller's matrix as proof for another.
4. Enable verbose diagnostics only when needed, time-bound them, and restore the prior
   state after the run.

## 3. Execute one row at a time

1. Stage the real precondition. Do not declare an unstaged path untestable. Use the
   plugin's current requirements and public integration contract for system-specific
   setup; keep private endpoints, credentials, and internal test fixtures out of the
   evidence report.
2. Capture the controlled target and Stream Deck surface before the trigger.
3. Trigger once. For Keypad/Encoder this is normally fresh physical or simulated
   input; for a passive Neo surface it can be a lifecycle or upstream state-change
   event. Capture timestamp, trigger event, plugin outcome or reconciliation, target
   state after, surface state after, and evidence artifact paths.
   Set each successful row's `trigger_timestamp` to a timezone-qualified ISO 8601 time.
   For a mutating action, record the target before and after the trigger. Use the JSON
   boolean `true` for `expected_no_target_mutation` only when the action is read-only.
4. Write the row to `matrix.json` immediately; do not batch unrecorded results in chat
   memory.
5. Restore row-local state before the next case when it requires a clean baseline.

## 4. Classify without manufacturing success

Use only these row verdicts:

- `PASS`: the installed candidate received a fresh causal trigger, emitted the expected
  outcome, the controlled target showed the required effect or read-only cross-check,
  and the post-trigger Stream Deck surface was truthful.
- `FAIL`: the approved contract was not met, evidence contradicts itself, or a required
  causal surface is missing.
- `APP_BLOCKED`: plugin input, mutation, and read-back are correct, but the controlled
  app does not surface, honor, or retain the result. This can close an investigation,
  but it is not a pass and cannot certify a release.
- `BLOCKED`: a required precondition or external gate could not be obtained. Record the
  concrete blocker and owner.
- `NOT_APPLICABLE`: current requirements make the row retired, unplaceable, or outside
  this controller/platform. Cite the disposition.
- `NOT_RUN`: no valid attempt exists.

Acknowledgement, requested state, stored mirror state, rendered deck state, app UI,
and next-operation runtime behavior are different claims. Prefer the surface named by
the requirement and preserve contradictions.

After product edits or a new artifact, restart from candidate locking. Retest the
impacted row in both directions, adjacent lifecycle/configuration cases, shared
transport or renderer consumers, and the full required release gate.

## 5. Validate, restore, and report

1. Restore the original profile, controlled-app state, settings, and diagnostics.
   Compare profile hashes/diffs and list intentional leftovers.
2. Validate matrix structure and completeness:

   ```bash
   python3 <skill-root>/scripts/qa_matrix.py validate \
     --matrix <trusted-output>/qa-<sha>/matrix.json \
     --manifest <repo>/<plugin-uuid>.sdPlugin/manifest.json \
     --require-complete
   ```

   `--require-complete` closes an investigation matrix and preserves offline validation
   of archived evidence. Add `--require-release` only when every separately required
   release gate has a final evidence-backed state and the original source manifest,
   package, and installed files remain available at their locked paths. Release
   validation rehashes those inputs, verifies source-to-package manifest semantics and
   package-to-install bytes, and refuses uninspectable artifacts. The default
   entry point, declared platform overrides and inspector pages must be non-empty
   files in the archive. Matching files alone cannot prove startup or build freshness.
   It also rejects
   `APP_BLOCKED` rows and `NOT_RUN`, `FAIL`, or `BLOCKED` release gates.

   Both `package` and `installed_runtime` require `PASS` for release. If the
   installer passed validation but you could only run a host simulator, keep the
   installed-runtime gate open. Record any evidence-backed exclusions, such as
   physical hardware outside the approved scope, on their own gates.

   Strict release validation requires at least one readable, non-empty local file in
   `rows[].evidence.artifacts` for every `PASS` row and in
   `release_gates.<gate>.artifacts` for every closed gate. Relative artifact paths resolve
   from the matrix file's directory, not the shell's working directory. Capture CI and
   manual provenance locally when applicable: for example, export a CI receipt with the
   run URL/ID/result, or save a manual-device observation with device, operator, time, and
   outcome. A URL by itself is not a local artifact.

   Artifact accessibility is a traceability check, not authentication of its contents or
   proof that a human, device, app, or CI system produced the claimed result. The helper
   does not certify personal review or replace owner review of the evidence. A minimal
   release entry looks like:

   ```json
   {
     "candidate": {"runtime_restart_timestamp": "2026-12-03T19:15:00Z"},
     "release_gates": {
       "installed_runtime": {
         "state": "PASS",
         "evidence": "Fresh process and log identity captured after restart",
         "artifacts": ["evidence/installed-runtime.txt"],
         "owner": ""
       }
     },
     "rows": [{
       "trigger_timestamp": "2026-12-03T19:16:00Z",
       "evidence": {"artifacts": ["evidence/key-press-001.png"]}
     }]
   }
   ```
3. Render the self-contained evidence report:

   ```bash
   python3 <skill-root>/scripts/qa_matrix.py render \
     --matrix <trusted-output>/qa-<sha>/matrix.json \
     --output <trusted-output>/qa-<sha>/report.html
   ```

4. Lead with counts by verdict, the open blocker, locked identities, and the next
   owner/gate. Keep source/unit, package, installed runtime, simulated input, physical
   devices, platforms, CI, and publication visibly separate.
5. Open the HTML locally and keep it uncommitted unless the user asks otherwise.

## Acceptance

Close matrix execution only when every current row is `PASS`, `APP_BLOCKED`, or
justified `NOT_APPLICABLE`, with categories reported separately. Close release
certification only when rows are `PASS` or justified `NOT_APPLICABLE` and every
required release gate is independently satisfied.
