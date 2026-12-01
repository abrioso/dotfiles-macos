# Initial validation evidence

Initial validation: 2026-11-13. Local execution environment: Linux, Python 3.12.14,
the environment's Zsh and ShellCheck 0.11.0. No test applied settings to the
user's Mac, started runtimes or installed packages from the catalog.

## Completed

- **56 automated tests collected**: 55 pass locally on Linux; one native macOS
  preference test runs only on the macOS CI runners. Coverage includes a real pseudo-terminal TUI,
  cancellation without writes, saved toggles, strict validation, opt-outs,
  read-only plans/diagnostics without identity disclosure, independent copies,
  idempotency, backups, publication failures, symlinks/hardlinks, Git integration,
  installation failure before apply and fast-forward/divergent Git updates.
- PR review regressions verify complete-line profile markers, preservation of
  adjacent user content, rejection of every unexpected remote branch and safe
  publication retries with a known feature ancestor. Publication tests use local
  Git repositories and stubbed network commands; no real pushes are performed.
- Update regressions reject upstream commits that track either reserved local
  JSON file, preserving both files and HEAD. The PTY test drains output until
  process exit to avoid blocking curses redraws on macOS terminal buffers.
- Bootstrap failure tests run a copy with redirected external commands and an
  isolated Homebrew prefix. Failed downloads, checksum mismatches and checksum
  command failures never execute the installer. A simulated verified installer
  failure stops bootstrap; temporary downloads are removed and existing home
  files remain unchanged. No real downloads or installations occur in these tests.
- Configuration regressions reject regular/dangling/FIFO symlinks and direct
  FIFOs before reads in configure, plan and verify, with bounded process timeouts.
- Deployment regressions simulate edits to all four user profiles during package
  installation, preserve new unmanaged content, and reject new marker conflicts
  before writing managed files. Invalid backup ancestors stop setup before Homebrew.
- Preference regressions simulate drift during Homebrew, verify convergence and
  backups of the post-install state, and abort before managed writes on query failure.
- Destination-parent regressions cover regular files and FIFOs at three managed
  profile ancestors, confirming refusal before Homebrew with original content and
  file metadata preserved.
- Backup reservation tests cover directory/manifest write errors and real
  unwritable ancestors (non-root runners), with no Homebrew execution or profile
  changes. Install callbacks also verify that the run manifest already exists.
- Python syntax analysis using the 3.9 grammar; valid template and theme JSON.
- Bash/POSIX shell and Zsh syntax, ShellCheck without findings and Git whitespace checks.
- **34 unique catalog tokens confirmed** through the official Homebrew API, with
  no disabled/deprecated state in the observed responses. Evidence is recorded in
  `package-catalog-validation.json`. This checks availability, not installation
  or compatibility with every Mac model/macOS version.
- Homebrew installer retrieved from commit
  `7986efac25016e41eed7e471666140c06f9d97cf`; confirmed SHA-256:
  `5f333bbe53bc490e51e7ccb1df8779b3dd6ee73a1a7379efda216edb08ccb148`.

## Publication

- Private repository created by the owner; publication completed on 2026-11-11.
- `main` and `develop` initialized with only the README; implementation submitted
  in [PR #1](https://github.com/abrioso/dotfiles-macos/pull/1), from
  `feature/initial-macos` to `develop`, without a merge or release.
- The initially published implementation tree matched the locally validated tree:
  `ab24553bc6f6006b9c52ff27c2d29e927a1fe44a`. Documentation was subsequently updated
  to record publication, and repository content was translated into English.
- The CI matrix was triggered. Check the PR's checks for the current result.

## Release preparation update (2026-11-29)

- PR #1 has merged into `develop`. Release PR #2 promotes implementation commit
  `44fc3d9768fade822fa37540df77d30f140e6e3c`; release documentation is updated separately.
- The release branch starts at that exact integration commit and preserves its
  two-parent merge history. No squashed parallel implementation was introduced.
- The push and PR CI matrices passed on Ubuntu, macOS Apple Silicon and macOS Intel:
  [push run](https://github.com/abrioso/dotfiles-macos/actions/runs/46293285054),
  [PR run](https://github.com/abrioso/dotfiles-macos/actions/runs/46293291415).
  These runs include PowerShell parsing, not interactive PowerShell acceptance.
- The owner confirmed physical acceptance on a real Mac; see the scope and
  evidence limitations in [ACCEPTANCE.md](ACCEPTANCE.md).
- A fresh hosted Linux run collected 56 tests: 55 passed, one native macOS test
  skipped. Python grammar, JSON and Bash/POSIX checks passed; the validation script
  then stopped because Zsh is unavailable. Local ShellCheck and PowerShell were
  not run in that environment; use CI for those checks.
- The active GitHub ruleset prevents default-branch deletion and force-push only.
  It does not require PRs or CI and does not cover `develop`. No settings changed.

## Remaining gates and limitations

- Human review and merge authorization, release tagging/publication, and
  reconciliation of release-only documentation commits into `develop`.
- CI for any subsequent release head must be checked separately.
- Acceptance on every optional module/runtime and both physical architectures
  is not claimed. Detailed owner-run evidence was not supplied to the agent.
- Stronger branch protections remain a separate governance task.

No release tag has been created. These tests do not establish compatibility with
all macOS systems or replace review and acceptance of the published commit.

## Browser selection validation

- Added 14 browser-focused tests and extended the real pseudo-terminal test to
  select the browser preset, deselect Edge, preview/save and compare the CLI plan.
  Coverage includes legacy defaults, explicit empty choices, strict token validation,
  shared TUI/CLI Bundle generation, receipt status, query failure, cancellation,
  read-only planning, verification without the group flag, no uninstall and failed
  browser-install preservation of existing profiles.
- TDD began with an unsupported explicit selection failing validation, then passing
  after implementation. TUI selection, preset controls, preview/status, configure
  receipt plumbing and browser-only verification each had observed RED/GREEN runs.
- Running the final 14 new tests against an archived unchanged base produced
  **5 failures and 7 errors** (two existing-safety assertions also pass on the base).
  All 14 pass with the change. No real package installation was performed.
- Latest local `./tests/validate.sh` run collected **70 tests: 69 passed, one native
  macOS test skipped**. Python 3.9 grammar, JSON and Bash/POSIX syntax checks passed.
  The script then exited 127 at `zsh -n`: Zsh is absent from this hosted Linux
  environment. ShellCheck and PowerShell checks were not run locally. No validation
  tools were installed and no host preferences were changed.
- Existing CI already discovers `test_*.py` through `./tests/validate.sh` on Linux,
  Apple Silicon macOS and Intel macOS, with Zsh/ShellCheck and PowerShell parsing.
  No workflow change was needed. This local commit has not been pushed; no CI
  result for it or physical Mac acceptance is claimed.

## Technical sources consulted

- [Homebrew: installation and platforms](https://docs.brew.sh/Installation)
- [Homebrew: Bundle and the absence of a lockfile](https://docs.brew.sh/Brew-Bundle-and-Brewfile)
- [Homebrew: formula/cask API](https://formulae.brew.sh/docs/api/)
- [Homebrew: Docker Compose plugin](https://formulae.brew.sh/formula/docker-compose)
- [Microsoft: PowerShell on macOS](https://learn.microsoft.com/powershell/scripting/install/install-powershell-on-macos)
- [Microsoft: PowerShell through Homebrew](https://learn.microsoft.com/en-us/powershell/scripting/install/alternate-install-methods)
- [Microsoft: Azure CLI on macOS](https://learn.microsoft.com/cli/azure/install-azure-cli-macos)
- [GitHub: runner images](https://github.com/actions/runner-images)

These sources resolved current packaging changes and confirmed CI matrix labels.
Recheck them when updating prerequisites, packages or supported macOS versions.
