# Mac acceptance before the first release

Record locally: the full commit under test, model/architecture, macOS version,
Python/Homebrew versions, selected groups/modules and each step's outcome.
Do not publish account names, email addresses, tokens, full logs or private settings.

## Checklist template

Use this template for each acceptance run. The release acceptance record below
is the owner's attestation; unchecked template items are not a pending release gate.

- [ ] Confirm macOS 15+ and a native terminal; check Intel behavior if applicable.
- [ ] Review bootstrap, install prerequisites and confirm PATH in a new window.
- [ ] Test TUI arrows/Space, cancellation without new files and explicit saving.
- [ ] Test browser individual toggles, partial/all/clear preset, installed/requested
  distinction and P preview; compare saved JSON and CLI plan. Deselect an installed
  browser and confirm setup leaves it installed. Test missing Homebrew/query failure
  as unknown status. This feature needs a new Mac acceptance run; the historical
  acceptance record below does not cover it.
- [ ] Enter Git identity only in local JSON; confirm `git status` ignores it.
- [ ] Back up profiles and settings before the first apply.
- [ ] Run text/JSON plans and confirm no changes, elevation or downloads.
- [ ] Apply the minimal selection in a test account; verify applications and the Zsh prompt.
- [ ] Repeat setup; identical files must not change or create new backups.
- [ ] Select the Nerd Font in the terminal and check prompt glyphs and path/Git segments.
- [ ] Test standalone PowerShell and the VS Code integrated terminal, if selected.
- [ ] Check `git config --global --includes --get user.name` and aliases without publishing the values.
- [ ] Simulate a marker/symlink conflict in a test account; setup must stop before installation.
- [ ] Run diagnostics with and without `--check-packages`; interpret the documented exit codes.
- [ ] Confirm Docker/Tailscale were not started/authenticated automatically.
- [ ] If using Colima, configure Compose and resources, start manually and test a disposable stack.
- [ ] If using Finder preferences, confirm values and test restoring one key.
- [ ] Test profile restoration from the manifest; preserve subsequent changes.
- [ ] Confirm updating the checkout does not alter deployed profiles or reset local JSON.
- [ ] Wait for all three CI platforms and PR review before merging the release into `main`.

## v2026.11.1 acceptance record

Physical Mac acceptance: **confirmed by the repository owner** on 2026-11-29
for the implementation at `44fc3d9768fade822fa37540df77d30f140e6e3c`, promoted
from `develop` in PR #2. The owner confirmed completing acceptance on a real Mac.
Subsequent release-preparation edits are documentation-only.

This is user-reported acceptance, not an agent-observed Mac test. Hardware,
software versions, selected optional modules and individual step results were
not supplied and are not inferred. Detailed evidence was not supplied; record
any supporting evidence locally. This attestation does not establish acceptance on both CPU architectures
or every optional package/runtime. Automated CI is separate evidence.
