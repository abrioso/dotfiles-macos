"""Curses selector: edit in memory, save explicitly, cancel without writes."""
import copy
import curses

from .config import MODULES, ConfigError, packages, validate

LABELS = {
    "shell": "Zsh and prompt (preserves existing configuration)",
    "git": "Git (personal values in local JSON)",
    "pwsh": "PowerShell profile (requires the pwsh group)",
    "macos": "Finder: file extensions, path bar and status bar",
}


def toggle(config, key, name):
    selection = config[key]
    if name in selection:
        selection.remove(name)
    else:
        if key == "package_groups" and name in ("colima", "docker-desktop"):
            other = "colima" if name == "docker-desktop" else "docker-desktop"
            if other in selection:
                selection.remove(other)
        selection.append(name)


def choose(config, catalog, installed=None):
    draft = copy.deepcopy(config)
    browsers = catalog.get("browsers", {}).get("casks", [])
    rows = []
    for name in catalog:
        rows.append(("package_groups", name, catalog[name]["description"]))
        if name == "browsers":
            rows.extend(("browser_selection", token, "") for token in browsers)

    def selected_browsers():
        return draft.get("browser_selection", browsers if "browsers" in draft["package_groups"] else [])
    rows += [("modules", name, LABELS[name]) for name in MODULES]

    def screen(stdscr):
        curses.curs_set(0)
        stdscr.keypad(True)
        index = 0
        message = ""
        preview = False
        while True:
            stdscr.erase()
            height, width = stdscr.getmaxyx()
            if height < 8 or width < 35:
                stdscr.addnstr(0, 0, "Enlarge the window; Q cancels.", max(1, width - 1))
                if stdscr.getch() in (ord("q"), ord("Q"), 27):
                    return None
                continue
            stdscr.addnstr(0, 0, "dotfiles-macos | Per-machine configuration", width - 1)
            stdscr.addnstr(1, 0, "↑/↓ move | Space toggle | A all/C clear browsers | P preview | S save | Q cancel", width - 1)
            stdscr.addnstr(2, 0, "[x] requested; [-] partial preset. No uninstall. Installed = Homebrew receipt only.", width - 1)
            display_rows = rows
            if preview:
                display_rows = []
                for kind, tokens in packages(draft, catalog).items():
                    for token in tokens:
                        status = "state unknown; install if missing" if installed is None else (
                            "already installed" if token in installed[kind] else "install missing")
                        display_rows.append(("preview", kind + ":" + token, status))
                display_rows += [("preview", "Module " + name, "apply") for name in draft["modules"]]
                if not display_rows:
                    display_rows = [("preview", "No packages or modules requested", "")]
            visible = height - 5
            start = max(0, min(index - visible + 1, len(display_rows) - visible))
            for line, (key, name, description) in enumerate(display_rows[start:start + visible], 3):
                selection = selected_browsers() if key == "browser_selection" else draft.get(key, [])
                checked = "x" if name in selection else " "
                if key == "package_groups" and name == "browsers":
                    selected = selected_browsers()
                    checked = "x" if browsers and set(selected) == set(browsers) else ("-" if selected else " ")
                prefix = "Module " if key == "modules" else ("Browser " if key == "browser_selection" else "")
                if key == "browser_selection":
                    description = "state unknown" if installed is None else (
                        "installed" if name in installed["casks"] else "not installed")
                text = ("" if key == "preview" else "[" + checked + "] ") + prefix + name + " — " + description
                style = curses.A_REVERSE if line - 3 + start == index else curses.A_NORMAL
                stdscr.addnstr(line, 0, text, width - 1, style)
            stdscr.addnstr(height - 1, 0, message, width - 1)
            key = stdscr.getch()
            if key in (curses.KEY_UP, ord("k")):
                index = (index - 1) % len(display_rows)
            elif key in (curses.KEY_DOWN, ord("j")):
                index = (index + 1) % len(display_rows)
            elif key in (ord("p"), ord("P")):
                preview = not preview
                index = 0
            elif not preview and key in (ord(" "), ord("a"), ord("A"), ord("c"), ord("C")):
                row_key, name, _ = rows[index]
                browser_row = row_key == "browser_selection" or (row_key == "package_groups" and name == "browsers")
                if browser_row and (row_key == "package_groups" or key != ord(" ")):
                    select_all = key in (ord("a"), ord("A")) or (
                        key == ord(" ") and set(selected_browsers()) != set(browsers))
                    draft["browser_selection"] = list(browsers) if select_all else []
                    if select_all and "browsers" not in draft["package_groups"]:
                        draft["package_groups"].append("browsers")
                    elif not select_all and "browsers" in draft["package_groups"]:
                        draft["package_groups"].remove("browsers")
                elif key == ord(" "):
                    if row_key == "browser_selection":
                        draft["browser_selection"] = list(selected_browsers())
                    toggle(draft, row_key, name)
                message = "Changes have not been saved yet."
            elif key in (ord("q"), ord("Q"), 27):
                return None
            elif key in (ord("s"), ord("S")):
                try:
                    validate(draft, catalog)
                except ConfigError as exc:
                    message = str(exc)
                else:
                    return draft

    return curses.wrapper(screen)
