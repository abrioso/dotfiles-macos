# Configuration and operation

## First use

1. Check `uname -m` and `sw_vers -productVersion`; use Terminal without Rosetta.
2. Install Apple Command Line Tools with `xcode-select --install` if needed.
3. Obtain the repository and stay on the intended checkout. Before the first
   release, use the implementation/review branch indicated in the README.
4. Review and run `./setup-scripts/bootstrap.sh`. If Homebrew is missing, rerun
   with `--install-homebrew`. The official installer is downloaded to a file,
   verified using SHA-256 and only then executed. It may request sudo.
5. Run the printed `export PATH=...` command if needed. The script cannot change
   the environment of its parent terminal.
6. Run `./setup-scripts/configure.sh`. Arrows move, Space toggles, S saves and
   Q/Esc cancels without writing files. The window must be at least 35 by 8.
7. Optionally set `user.name` and `user.email` in `dotfiles-configurations/config.json`.
   When the Git module is enabled, setup fills empty fields from global Git settings
   or asks for missing values. Saved JSON values take precedence.
8. Review `./setup-scripts/setup.sh --plan`, then apply with `./setup-scripts/setup.sh`.
9. Open a new terminal and run `./setup-scripts/verify.sh --check-packages`.

To create configuration without the TUI:

```sh
./setup-scripts/configure.sh --defaults
./setup-scripts/setup.sh --plan --json
# Set Git identity in the local JSON first if no global identity exists.
./setup-scripts/setup.sh --yes
```

`--defaults` initializes missing files and preserves saved choices; it does not
reset settings to factory defaults. `--yes` accepts the dotfiles apply operation
but does not suppress prompts from Homebrew, macOS, installers or application
licenses. Do not run setup with sudo. If Python was installed through Homebrew,
a new terminal may need the PATH printed by bootstrap before Zsh configuration
has been applied.

Use `--verbose` or `-v` with configure, setup, verify or update for progress and
external command exit statuses on stderr. JSON output remains on stdout.
Captured command output and identity values are not printed by verbose logging.
`setup --plan` remains read-only and never queries or prompts for Git identity.
With `--yes` or no terminal, missing identity causes an error before installation.
New identity values are backed up and saved to the local JSON after preflight;
if package installation subsequently fails, those saved choices remain for retry.
The identity is applied through the managed global Git include when deployment runs.

## File model

`config.json.example` and `packages.json.example` are tracked. Copies without
`.example` are private and ignored by Git. Empty arrays mean no selection;
unknown values, duplicate keys and invalid dependencies fail validation.
A local catalog can remove packages from a group without changing the shared template.

The `pwsh` module requires the package group of the same name. Docker Desktop
and Colima are mutually exclusive selections. Changing the selection does not
migrate data from the previous runtime. Review existing installations and Docker
contexts manually before switching.

Settings are machine-specific. Do not put tokens in templates, the theme or
tracked profiles. Homebrew/GitHub/Microsoft/Tailscale credentials, SSH keys,
OneDrive authentication and rclone profiles are managed outside the repository.
The `data` group only installs rclone; it does not copy, sync or delete data.

## Browser selection

Browsers are the first category with individual package choices; all other
categories keep their group toggles. In `configure.sh`, the `browsers` row is a
preset: Space selects all when empty/partial and clears all when fully selected.
Its child rows toggle Chrome, Edge and Firefox individually. With the cursor on
that category or a browser, **A** selects all and **C** clears all. `[x]` means
requested, `[ ]` means not requested and `[-]` marks a partial browser preset.

Installed status is separate from the requested checkbox. On macOS, configure
queries local Homebrew receipts once, without updating Homebrew. Missing
Homebrew, failed queries and non-macOS hosts show **state unknown**, never
"not installed". Applications installed outside Homebrew cannot be detected by
this receipt check. Status is a snapshot; setup verifies receipts again after
installation.

Press **P** for a scrollable preview of the in-memory selection: requested
packages already installed, missing packages planned for installation (or unknown
state), and modules to apply. Press P again to return. S saves; Q/Esc cancels
from either view. Preview/save never installs or uninstalls anything.
`setup.sh --plan [--json]` remains an intent-only preview with no live probes.

For non-interactive use, initialize with `configure.sh --defaults`, then add the
optional `browser_selection` key to the local `config.json`. For example, these
fields request only Firefox, alongside the unchanged default categories:

```json
{
  "package_groups": ["base", "terminal", "dev"],
  "browser_selection": ["firefox"]
}
```

This is a fragment: retain the other required keys in your configuration.
The list must contain unique cask tokens from the local catalog's `browsers`
category. `[]` explicitly requests no browser casks. Omitting the key retains
legacy behavior: selecting the `browsers` group requests all its packages;
otherwise no browsers are requested. The shared template intentionally omits
this optional key so existing defaults remain unchanged.

When present, `browser_selection` replaces only the casks contributed by the
`browsers` group, even if that group is not selected. Custom formulae in a
selected `browsers` group and packages requested by other groups are unaffected.
An explicit list is not automatically expanded when the catalog gains browsers;
remove stale tokens if you remove them from the local catalog. `--defaults`
preserves explicit choices. No schema-version change or new CLI flag is needed.

Both TUI and CLI feed the same package resolver, generated Brewfile and existing
`brew bundle install --no-upgrade` path; verification checks the same selection.
**Deselecting never uninstalls**, including browsers already present on the Mac.

## Profiles and Git

Deployed files:

| Destination | Content |
| --- | --- |
| `~/.config/dotfiles-macos/zprofile` | Native Homebrew environment |
| `~/.config/dotfiles-macos/zshrc` | Aliases, completion and prompt |
| `~/.config/dotfiles-macos/theme.omp.json` | Independent theme copy |
| `~/.zprofile`, `~/.zshrc` | Loader block; personal content preserved |
| `~/.config/dotfiles-macos/gitconfig` | Selected Git settings |
| `~/.gitconfig` | Managed `[include]` block; other settings preserved |
| `~/.config/dotfiles-macos/profile.ps1` | Optional PowerShell profile |
| `~/.config/powershell/profile.ps1` | PowerShell loader block shared across hosts |

Changes inside the markers are replaced on the next apply, after backup.
Content outside the markers is preserved. Symlinks in destinations or their
parent directories are rejected, as are incomplete or duplicate markers.
Each marker must occupy its entire line; adjacent text is rejected before installation
or file changes. A closing marker at the end of a file needs no trailing newline.
Custom `ZDOTDIR`, `XDG_CONFIG_HOME` and XDG-only Git layouts may require manual
integration, depending on the module.

The Git include is appended on first apply. It may override earlier values
for the same keys without deleting the original text. Included files or later
settings may take precedence; `verify` detects that drift. Neither `core.ignorecase`
nor `core.filemode` is imposed. Explicitly load private settings from a local
file outside the managed block.

Manually select **CaskaydiaCove Nerd Font** in Terminal/iTerm2 or VS Code settings
if desired. The script installs the font when selected but does not replace
terminal profiles or preferences. Existing VS Code/PowerShell host profiles may
change the prompt after the common profile; check both during acceptance.

## PowerShell and Azure

The catalog uses `brew "powershell"`, currently a Homebrew community build.
For Microsoft support, prefer the signed/notarized PKG described in the
[official documentation](https://learn.microsoft.com/powershell/scripting/install/install-powershell-on-macos).
In that case, install the PKG manually and remove `powershell` from the `formulae`
list in the local `pwsh` package group, keeping `oh-my-posh` and the `pwsh` module.
Do not overlay existing installations from different sources without reviewing them.

Azure CLI uses the `azure-cli` cask. Azure Developer CLI (`azd`) is outside this
initial version. Migrating an older formula-based Azure CLI installation requires
explicit intervention following Microsoft's documentation.

## Docker

Docker Desktop installs the application; initial launch, licensing, permissions,
resources and automatic startup are configured manually. This repository does
not launch any `akb-docker-stack` containers.

Colima installs `colima`, `docker` and `docker-compose` without creating/starting
a VM. For first use, review the intended resources and run `colima start`.
According to Homebrew's instructions, the Compose plugin may need
`cliPluginsExtraDirs` in `~/.docker/config.json`:

```json
{
  "cliPluginsExtraDirs": ["/opt/homebrew/lib/docker/cli-plugins"]
}
```

On Intel, use `/usr/local/lib/docker/cli-plugins`. **Merge the key into the
existing JSON; do not replace the file**, which may contain authentication and
other contexts. Check `docker context ls`, `docker info` and `docker compose version`
before using stacks. This version's diagnostics check package presence, not daemon
health or equivalence between runtimes.

## Updates

```sh
./setup-scripts/update.sh
./setup-scripts/setup.sh --plan
./setup-scripts/setup.sh
```

`update` requires a clean working tree, an attached branch and an upstream on
`origin`. It fetches and fast-forwards that branch; divergence causes failure.
It refuses upstream trees that track reserved local `config.json` or
`packages.json` paths, and disables Git's default overwrite of ignored files.
It does not switch branches or reset local JSON. Review template differences
manually and incorporate only what is needed. Package upgrades are separate,
for example `brew outdated` followed by `brew upgrade <package>` after review.
The repository does not run `brew bundle cleanup`.

## Diagnostics

`verify --json` omits identity values and file contents. Package and key names
are shown. Reports are not created automatically.

| Exit code | Meaning |
| --- | --- |
| 0 | All requested checks are conclusive and conformant |
| 1 | At least one confirmed drift finding |
| 2 | Invalid configuration or preflight failure |
| 3 | No confirmed drift, but some checks are inconclusive |
| 130 | Interrupted operation |

Without `--check-packages`, selected packages remain inconclusive. With that
option, only local Homebrew lists are queried, without auto-update.
Exact versions, `.app` bundle integrity, licenses, selected fonts, authentication,
connectivity and service state are not checked.

Before Homebrew installation, setup reserves a private backup run directory and
atomically writes its manifest. If installation or later preflight fails, the
reported directory may contain an empty manifest; this means no managed files
were changed in that run. Package installation itself is not rolled back.
