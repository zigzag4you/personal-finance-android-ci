# Private Android Source CI Runner

This repository is a **public CI control plane only**. It must never become a mirror or distribution location for the private application source.

## Source of truth

- Private application repository: `zigzag4you/personal-finance-android`
- Shared project memory for all projects: `zigzag4you/project-continuity`

## Room schema recovery workflow

The manual-only workflow at `.github/workflows/room-schema-recovery.yml` generates historical Room schema snapshots from exact, allowlisted private source commits. Versions v1-v3 have already been recovered and verified; the matrix now covers v1-v8:

| Schema | Source commit | Generated identity hash | Entities |
|---|---|---|---:|
| v1 | `61c2cf0ebbe99071c0cc16ad0dda6510a81b515f` | `b2862079fb29b46c2602a70c832883c1` | 6 |
| v2 | `1f814fda9f36fa1a3b2f60be25d5d8c33fa30db4` | `7c750a989b6ae29ac1ea05f3fa099784` | 7 |
| v3 | `016232db8bb587efd204a35ebb611c62e9eb65d9` | `702fba4d99cf12e95553a5414dcd0082` | 8 |

Generation succeeded across runs `45813789254` and `45814635637`. v2 required a temporary compile-only `LegacyImportDao` shim because the historical v2 commit references the DAO but omits its source file. The shim exists only in the ephemeral CI checkout, is never committed, and does not alter the Room database entity declaration or schema. All three artifacts were downloaded, parsed, SHA-256 checked against GitHub metadata and committed to the private app branch under `app/schemas/.../FinanceDatabase/`.

The workflow checks out only the fixed historical revisions, runs the configured Room KSP task, validates version, generated identity hash and exact entity set, removes the private checkout and Gradle state, then publishes only one allowlisted schema JSON per short-lived artifact (one-day retention).

**Schema v4-v8 recovery is configured but has not been dispatched.** The historical source revisions are pinned to the commits that declare Room database versions 4 through 8:
- v4: `89a0cb9852696777a13d724112eb827cb2662bcd` — 12 entities
- v5: `42afa59bf1d296c542bf2f7b720d2fcf45320861` — 12 entities
- v6: `d691f9dd94739bd0e6657ff3ee561ba547265a5c` — 12 entities
- v7: `7f913791488167ee98ef9b6bc236d3e96eaae05f` — 15 entities
- v8: `a651ca7efaceba8ee81f3a65a9ab39b2c95e577e` — 16 entities

The exact historical `FinanceDatabase.kt` declarations were re-read at all five source anchors. The workflow validates the expected entity table set, generated schema version and generated identity hash. These are source-verified pins, not evidence that schemas v4-v8 have already been generated. Dispatch remains manual-only and requires explicit authorization; the workflow publishes only generated schema JSON artifacts with one-day retention.


## Room migration validation workflow

The manual-only workflow at `.github/workflows/room-migration-validation.yml` checks out the exact private app commit containing all three snapshots, runs the Quality Guardian Python unit suite and repository quality-profile/register validation, then runs the host-side Kotlin unit tests, lint, APK builds, and `FinanceDatabaseMigrationIntegrationTest` on an Android emulator. It covers v1→v2→v3 data preservation and the v2→v3 conversion-stage uniqueness constraint.

- Run `45815632959` failed before tests because the initial emulator profile identifier was invalid (`Pixel_2`).
- Run `45815670625` used the same initial profile and also failed during emulator setup.
- Run `45815906563` uses the corrected AVD identifier `pixel_2` and is the current migration-validation attempt.

Do not claim migration tests passed until the corrected run completes successfully.

## Security invariants

- No application source, source archives, source-bearing caches, or source-bearing artifacts are committed or uploaded here.
- No credentials, signing keys, personal financial data, production databases, or real backups are stored here.
- The private-source checkout credential remains read-only and restricted to the single private application repository. A separate, optional PFLITE delivery credential may have `Contents: read and write` only on that same private repository; it is used only after all verification gates pass, and only to write the APK plus its checksum manifest to a dedicated private delivery branch.
- Never expose tokens in logs, URLs, shell tracing, caches, artifacts, or job summaries.
- Never execute untrusted pull-request code while a private-source credential is available.
- Third-party Actions are pinned to full commit SHAs.
- Gradle output is suppressed in the schema-generation workflow; only the allowlisted Room JSON is published.
- The migration workflow uses only synthetic integration-test data and publishes no artifacts.

## Current verification status

**Schema recovery: complete and committed to the private development branch. Migration validation: awaiting a user-dispatched run against private source SHA `c4d9b497e43f2a48546959278828008bed67fa43`.** The workflow runs on standard GitHub-hosted runners in this public repository, checks out the private source ephemerally with the read-only `PRIVATE_REPO_READ_TOKEN`, and removes the checkout/build state at the end. Quality Guardian tests are now included before Gradle. No run has been dispatched by the assistant.


## Latest full verification checkpoint — 2026-11-27

Run #25 (`45958376919`) checked out private source `1235d466ad085d7e64823822b06c36c752d64ed6`. Quality Guardian (16/16), JVM tests (685/685), Lint, and both APK assemblies passed. Android instrumentation did not execute: APK installation failed with ADB `Broken pipe (32)`, and the JUnit summary contained zero test cases. Gradle nevertheless returned success, so the green GitHub conclusion is an invalid verification result; no Android or Room migration pass is claimed.

The full-verification workflow now fails closed on missing/invalid Android JUnit reports, zero executed cases, any failed case, or an all-skipped suite. Fix commit: `533801ac2cbcb9c21934b818d9c3e916dafa6008`. A retry was triggered against the same exact private source via signal commit `0f0091d944bbf54c1c39354dddb4d2b96c513501`; its run ID is not yet confirmed. The private checkout remains ephemeral and no source-bearing artifacts are uploaded.


## Emulator failure diagnostics

The latest workflow revision `1875484fae8d49a0b424aed5fcaf9ff3995cb731` also captures bounded crash/system logcat entries, emulator memory information, and `/data` disk capacity after the instrumentation command but before the emulator is shut down. This is diagnostic-only and does not publish source or raw test-report artifacts. The currently triggered retry remains pinned to workflow `533801ac2cbcb9c21934b818d9c3e916dafa6008`; this newer diagnostic revision is for a subsequent attempt if needed.


## PFLITE native Android verification

PFLITE is a separate product branch in the private source repository; it is not FINCORE. Its workflow is `.github/workflows/pflite-verification.yml` and is triggered only by the explicit source-pin file `.ci/trigger-pflite-verification` (or manual dispatch). It uses the standard `ubuntu-24.04` GitHub-hosted runner, checks out the exact private PFLITE source commit with a read-only token, and removes the private checkout/build state before job completion.

- Private source: `zigzag4you/personal-finance-android`, branch `product/pflite-native-android`.
- Public CI controller: this repository.
- Run #14: `48781627805`, exact source SHA `2559b603a9830e32de36e7cad87a88b6c0f087d1`.
- JVM tests, lint, Kotlin/Compose compilation and debug APK assembly passed. TCG emulator boot and ADB registration passed, but `:app:connectedDebugAndroidTest` timed out after 35 minutes without a JUnit result. This is not evidence of a specific application test failure.
- Latest workflow commit: `79ee23643b8edc04043f05234175ed2ef4be6f73`. It adds bounded filtered logcat capture, always-run diagnostics, a 55-minute instrumentation timeout/90-minute job cap, and a fail-closed JUnit report gate.
- Report gate implementation: `scripts/summarize_android_test_reports.py`; regression fixtures: `tests/test_android_report_gate.py`. Seven cases cover valid, missing, malformed, zero-test, all-skipped, failed-test, and failed-action-with-green-report conditions. The same script/fixture logic passed 7/7 in an isolated Python 3.13 harness; the updated GitHub workflow has not yet run.
- No PFLITE APK or source-bearing artifact is uploaded. APK assembly is ephemeral only; private delivery remains unresolved. Room schema exports v4–v6 and migration instrumentation remain unverified.
- The source-pin trigger was not changed by the workflow/report-gate commits, so no run was dispatched. Do not mix PFLITE status with the FINCORE Room recovery/migration workflows described above.


### PFLITE Run #15 result and next verification design — 2026-12-11

Run #15 (`48803233150`, job `150046573896`) tested private source SHA `e637722bf37099568d6ff5abe15b46fc39030e58`.

- Kotlin/Compose compilation, JVM tests (**714 passed, 0 failed, 0 skipped**), lint, debug APK assembly and Android test APK assembly passed.
- The Google ATD emulator booted and AndroidJUnitRunner started. Instrumentation timed out at the 55-minute step limit before the suite completed; no JUnit XML was produced, so the fail-closed report gate rejected the run. No artifact was uploaded.
- The Room duplicate-column failure was traced to the test manually applying migrations without advancing SQLite `user_version` and Room identity metadata, then reopening through Room and replaying the chain. The migration test now uses `MigrationTestHelper.runMigrationsAndValidate`; fix commit `026fedb87555ce773035b4cba3e4763539f39a61` (not yet executed).
- The Android SQLCipher snapshot/restore test no longer performs the full PBKDF2 workload under TCG. It now has a lightweight Android provider smoke test; full 600000-iteration crypto round trips remain in JVM tests, which assert the production work factor. Test commits: `5bc1cf7dc9db90519ed6a03ba58a12296ef2799f` and `aa3dd0316c0ac356171a3e3493a44bda2dabd917` (not yet executed). Production crypto code is unchanged.
- Logcat yielded 23 matched test durations with a 1.71-minute mean and 3.65-minute 90th percentile. With 61 instrumentation methods, the old 55-minute step limit was insufficient even after removing the PBKDF2 test from instrumentation.
- Workflow timeout configuration is now 135 minutes for the emulator/instrumentation step and 165 minutes for the job. This is a configuration-only commit; the source-pin trigger was not changed and no run was dispatched.
- Current PFLITE source HEAD: `0065f501b0890e54675d4eda3e213412ee0ecd4b`. The test-only fixes have not been run. Next verification requires explicit authorization and must report complete nonempty JUnit XML with zero failures/skips.
- Room schema v4-v6 recovery remains a separate manual workflow requiring separate authorization. No APK is retained or uploaded; private delivery remains unresolved.


## Private PFLITE APK delivery — 2026-12-11

The PFLITE verification workflow now supports a private-repository-only APK delivery path. It never uploads an APK or source-bearing artifact to this public CI repository.

- Destination repository: `zigzag4you/personal-finance-android` (must remain private).
- Dedicated orphan delivery branch: `delivery/pflite-internal-apk` (contains delivery files only, not a second copy of application source).
- Destination folder: `releases/internal/`.
- Each successful verified build is stored as `PFLITE-debug-<source-SHA>.apk` with a matching JSON manifest containing the exact source SHA, workflow run, byte size and SHA-256.
- Delivery runs only after the JVM, lint, APK assembly, Android instrumentation and fail-closed JUnit report gate all succeed.
- APKs larger than 90 MiB are rejected before any private-repository write.
- The existing `PRIVATE_REPO_READ_TOKEN` remains read-only and is never used for delivery.

### One-time credential setup

The repository owner must create a fine-grained personal access token restricted to `zigzag4you/personal-finance-android`, with repository permission `Contents: Read and write` (and the mandatory metadata read access), then add it as the Actions repository secret `PFLITE_PRIVATE_REPO_WRITE_TOKEN` in this public CI controller repository. Do not paste the token into chat, source files, workflow YAML, URLs or logs. The workflow checks only whether the secret is present; it never prints its value. If the secret is absent, verification continues but private APK delivery is skipped.

The delivery token is exposed only to the post-verification delivery step, not to Gradle, application tests or emulator instrumentation. The delivery step writes to the private repository's dedicated branch; it does not change repository visibility, create a GitHub Release, or publish an APK in this public CI repository.

The workflow implementation is in `.github/workflows/pflite-verification.yml`. Its delivery path has been configured but is not active until the owner adds the secret and a complete verification run succeeds.


## PFLITE experience-redesign verification and delivery correction — 2026-12-13

The active PFLITE source branch is `product/pflite-experience-redesign` in the private application repository. It is separate from `product/pflite-native-android`; do not merge or conflate the branches.

- Current source pin: `a088a562991fdcf7796e8d8b266bcce867c54e83`.
- Run #39 (`49151066193`) tested the older source checkpoint `b25ae6926ced192688c6f49887dff29f422626c7`: **743 JVM tests passed**, lint and debug APK assembly passed, and **64 Android instrumentation tests passed** (0 failed, 0 skipped; one complete JUnit report).
- Run #39 failed only at private APK delivery. Test/report tooling had modified tracked `docs/quality/INCIDENTS.json` in the temporary source checkout; the delivery step attempted to switch to `delivery/pflite-internal-apk` before restoring the worktree, so Git refused the checkout. The separate delivery credential was present; this was not a credential or permission failure. No APK was committed.
- Fixed in workflow commit `6ccd26d340379383d12dffe8ffe2c4599254fb91`: after copying the APK and manifest to the runner's temporary delivery directory, the workflow runs `git reset --hard "$SOURCE_SHA"` and `git clean -fdx` before fetching/switching to the private delivery branch.
- Added a regression policy test in `da2323f2fbcc971f61e04d496df1b82bea49a8c8` to require cleanup before branch switching and verify the APK is staged outside the checkout first.
- Run #40 (`49153953859`) targets exact current source SHA `a088a562...`; it started before the workflow fix was merged into the public CI control branch, so its delivery step still uses the previous workflow revision. It remains useful for app/build/instrumentation verification but cannot prove the delivery fix.
- A repeat of the same exact source pin was requested after the workflow fix. Do not report success until its run is identified and every gate, including private delivery read-back, passes.

- Run #46 (`49155359287`) is queued against exact redesign source `537fbe676fa03be55a649fad4d527f481bbaa028`, after the People & Payees historical-name resolution fix and QP-0010 incident linkage. It uses the corrected delivery workflow and is the current exact-head gate.
- Shared preventive pattern `QP-0010` records the reusable control: stage the verified APK/manifest outside the source checkout, then reset/clean the pinned source worktree before switching to the private delivery branch. Local supporting incident: `PFLITE-Q-0019`.
- No APK or source-bearing artifact is uploaded to this public CI repository.


## PFLITE read-only exact-SHA verification

The workflow `.github/workflows/pflite-readonly-verification.yml` is the no-delivery verification path. It is triggered by updating `.ci/trigger-pflite-readonly-verification` on `main` or by manual dispatch. The marker pins one exact 40-character private source SHA and names the source branch.

- Runner: standard `macos-15-intel` GitHub-hosted runner.
- Private source access: `PRIVATE_REPO_READ_TOKEN` only, read-only and restricted to the private PFLITE source repository.
- Workflow permissions: `contents: read`.
- Gates: public control-file tests, exact source checkout/identity, case-fold path collision check, JVM tests, Lint, debug app/test APK assembly, Google ATD instrumentation, fail-closed JUnit report validation and private-checkout cleanup.
- It uploads no artifacts, performs no private APK delivery, and uses no write-capable private-repository credential. APK assembly is local and ephemeral.
- Approved source branches: `feature/pflite-iso4217-currency`, `product/pflite-experience-redesign`, `work/pflite-iso4217-integration`, and `work/pflite-profile-currency-backup-hardening`.
- Current Q0038 backup-hardening candidate inventory gate: 801 JVM tests and 80 Android instrumentation tests. The prior ISO integration candidate was verified by read-only Run #5 (`49613164710`) on SHA `c86da38f8495314effc86aeb3f71bd36ea83a8ff` with 792/792 JVM and 80/80 Android tests, zero failures/skips, Lint, local APK assemblies, complete reports and cleanup all passing; no artifacts were uploaded.
- Draft PR #2 is open for ISO integration review only: https://github.com/zigzag4you/personal-finance-android/pull/2. It remains unmerged.
- Update both expected counts whenever authored test inventory changes, and review the workflow's exact-source/cleanup behavior before dispatch.

Do not confuse this read-only workflow with `.github/workflows/pflite-verification.yml`, which includes the separately authorized private APK delivery path. Use the read-only workflow for routine exact-SHA validation unless a distinct delivery run has been explicitly authorized.


## PFLITE read-only verification inventories

The read-only exact-SHA workflow selects a fail-closed expected test inventory from the allowlisted source branch. The branch mapping is duplicated in `tests/test_pflite_readonly_contract.py` so the CI control suite detects drift:

| Private source branch | JVM cases | Android instrumentation cases |
|---|---:|---:|
| `feature/pflite-iso4217-currency` | 792 | 80 |
| `product/pflite-experience-redesign` | 779 | 82 |
| `work/pflite-iso4217-integration` | 792 | 80 |
| `work/pflite-profile-currency-backup-hardening` | 801 | 80 |

All branches use the same read-only private-source token, exact 40-character source pin, zero-failure/zero-skip report gates, no artifact upload and no private APK delivery.


## PFLITE experience-redesign verification runner — 2026-12-16

The exact-SHA PFLITE read-only verification workflow runs on `ubuntu-24.04`, not macOS. This is an Android-only Kotlin/Compose project; Linux is the appropriate standard runner for Gradle, Android SDK, x86_64 Google ATD instrumentation, and APK assembly. GitHub-hosted Ubuntu runners expose `/dev/kvm` as `root:kvm` mode `0660`, which may exclude the runner process. On this disposable hosted runner only, the workflow grants local processes access to that device with `sudo chmod 666 /dev/kvm`, then independently verifies read/write access before emulator startup. This does not change repository permissions or credentials. The emulator uses the Linux SwiftShader software-rendering path headlessly, and the concurrency group is versioned for Ubuntu.

Security boundaries are unchanged: the workflow has `contents: read`, checks out the exact private source SHA with the dedicated read-only token, disables persisted checkout credentials, removes the private checkout/build state, and does not upload artifacts or write to the private repository. The source SHA remains pinned by `.ci/trigger-pflite-readonly-verification`; a new run is dispatched only after this workflow change is in place.
