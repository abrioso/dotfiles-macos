"""Browser selection uses the existing plan, Bundle and verification paths."""
import copy
import io
import json
import shutil
import subprocess
import sys
import unittest
from unittest.mock import patch

from pathlib import Path

from test_dotfiles import Sandbox, cli, result
from lib.config import ConfigError, brewfile, validate
from lib import tui


class Screen:
    def __init__(self, keys):
        self.keys = iter(keys)
        self.frames = []

    def keypad(self, value):
        pass

    def erase(self):
        self.frames.append([])

    def getmaxyx(self):
        return 40, 160

    def addnstr(self, row, column, text, width, *style):
        self.frames[-1].append(text[:width])

    def getch(self):
        return next(self.keys)


def choose(config, catalog, keys, installed=None):
    screen = Screen(keys)
    with patch.object(tui.curses, 'wrapper', side_effect=lambda callback: callback(screen)), \
         patch.object(tui.curses, 'curs_set'):
        saved = tui.choose(config, catalog, installed)
    return saved, '\n'.join('\n'.join(frame) for frame in screen.frames)


class BrowserTests(Sandbox):
    def test_failed_browser_install_preserves_profiles(self):
        self.config.update(package_groups=[], modules=['shell'], browser_selection=['firefox'])
        profile = self.home / '.zshrc'
        profile.write_text('export KEEP=1\n')
        with patch.object(cli, 'load', return_value=(self.config, self.catalog)), \
             patch.object(cli, 'require_mac'), patch.object(cli, 'homebrew', return_value='fake-brew'), \
             patch.object(cli.subprocess, 'run', return_value=result(1)), \
             patch('sys.stdout', new_callable=io.StringIO), patch('sys.stderr', new_callable=io.StringIO):
            self.assertEqual(cli.main(['setup', '--yes']), 2)
        self.assertEqual(profile.read_text(), 'export KEEP=1\n')
        self.assertFalse((self.home / '.config').exists())

    def test_cli_defaults_preserves_browser_override_and_plan_is_read_only(self):
        checkout = self.base / 'checkout'
        for name in ('setup-scripts', 'dotfiles-configurations'):
            shutil.copytree(cli.ROOT / name, checkout / name,
                            ignore=shutil.ignore_patterns('__pycache__', 'config.json', 'packages.json'))
        local = checkout / 'dotfiles-configurations/config.json'
        self.config.update(package_groups=[], modules=[], browser_selection=['firefox'])
        local.write_text(json.dumps(self.config))

        def invoke(*args):
            return subprocess.run([sys.executable, '-B', str(checkout / 'setup-scripts/dotfiles.py'), *args],
                                  text=True, capture_output=True, timeout=10)

        output = invoke('configure', '--defaults')
        self.assertEqual(output.returncode, 0, output.stderr)
        self.assertEqual(json.loads(local.read_text())['browser_selection'], ['firefox'])
        before = {path: path.read_bytes() for path in self.base.rglob('*') if path.is_file()}
        output = invoke('setup', '--plan', '--json')
        self.assertEqual(output.returncode, 0, output.stderr)
        self.assertEqual(json.loads(output.stdout)['packages'], {'formulae': [], 'casks': ['firefox']})
        self.assertEqual(before, {path: path.read_bytes() for path in self.base.rglob('*') if path.is_file()})

    def test_configure_query_failure_is_unknown_not_missing(self):
        with patch.object(cli, 'load_for_configure', return_value=(self.config, self.catalog)), \
             patch.object(cli.platform, 'system', return_value='Darwin'), \
             patch('sys.stdin.isatty', return_value=True), \
             patch.object(cli, 'homebrew', side_effect=ConfigError('missing')), \
             patch.object(tui, 'choose', return_value=None) as selector, \
             patch('sys.stdout', new_callable=io.StringIO) as output:
            output.isatty = lambda: True
            self.assertEqual(cli.configure(type('Args', (), {'defaults': False})()), 0)
            selector.assert_called_once_with(self.config, self.catalog, None)
        self.assertEqual(list(self.home.iterdir()), [])

    def test_other_group_packages_survive_browser_override_and_are_deduplicated(self):
        self.catalog['dev']['casks'].append('firefox')
        self.config['package_groups'] = ['dev', 'browsers']
        self.config['browser_selection'] = []
        self.assertIn('cask "firefox"', brewfile(self.config, self.catalog))
        self.config['browser_selection'] = ['firefox']
        self.assertEqual(brewfile(self.config, self.catalog).count('cask "firefox"'), 1)

    def test_legacy_preset_defaults_and_explicit_empty_remain_compatible(self):
        original = brewfile(self.config, self.catalog)
        self.assertNotIn('firefox', original)
        self.config['package_groups'].append('browsers')
        validate(self.config, self.catalog)
        for token in self.catalog['browsers']['casks']:
            self.assertIn('cask "' + token + '"', brewfile(self.config, self.catalog))
        self.config['browser_selection'] = []
        validate(self.config, self.catalog)
        self.assertEqual(brewfile(self.config, self.catalog), original)

    def test_browser_selection_rejects_invalid_and_stale_tokens(self):
        for selection in ('firefox', None, [1], ['firefox', 'firefox'],
                          ['git'], ['unknown'], ['firefox"; system("bad")']):
            with self.subTest(selection=selection):
                self.config['browser_selection'] = selection
                with self.assertRaises(ConfigError):
                    validate(self.config, self.catalog)
        self.config['browser_selection'] = ['firefox']
        self.catalog['browsers']['casks'].remove('firefox')
        with self.assertRaises(ConfigError):
            validate(self.config, self.catalog)

    def test_tui_save_and_cli_use_same_bundle_without_uninstall(self):
        self.config.update(package_groups=[], modules=[])
        saved, _ = choose(self.config, self.catalog, [ord('j')] * 7 + [ord(' '), ord('s')])
        self.assertEqual(saved['browser_selection'], ['firefox'])
        commands = []

        def installer(command, **kwargs):
            commands.append(command[:-1])
            self.assertEqual(Path(command[-1]).read_text(), 'cask "firefox"\n')
            return result()

        with patch.object(cli, 'load', return_value=(saved, self.catalog)), \
             patch.object(cli, 'require_mac'), patch.object(cli, 'homebrew', return_value='fake-brew'), \
             patch.object(cli, 'installed_packages', return_value={
                 'formulae': set(), 'casks': {'firefox', 'google-chrome'}}), \
             patch.object(cli.subprocess, 'run', side_effect=installer), \
             patch('sys.stdout', new_callable=io.StringIO) as output:
            self.assertEqual(cli.main(['setup', '--plan', '--json']), 0)
            self.assertIn('firefox', output.getvalue())
            self.assertEqual(commands, [])
            self.assertEqual(cli.main(['setup', '--yes']), 0)
        self.assertEqual(commands, [['fake-brew', 'bundle', 'install', '--no-upgrade', '--file']])
        # Deselecting all does not call Homebrew at all, even with installed browsers.
        saved['browser_selection'] = []
        with patch.object(cli, 'load', return_value=(saved, self.catalog)), \
             patch.object(cli, 'require_mac'), patch.object(cli, 'homebrew') as brew, \
             patch.object(cli.subprocess, 'run') as command, patch('sys.stdout', new_callable=io.StringIO):
            self.assertEqual(cli.main(['setup', '--yes']), 0)
            brew.assert_not_called()
            command.assert_not_called()

    def test_cancel_unknown_state_and_preview_are_read_only(self):
        original = copy.deepcopy(self.config)
        saved, output = choose(self.config, self.catalog, [ord('p'), ord('j'), ord('p')] +
                               [ord('j')] * 5 + [ord(' '), ord('p'), ord('q')])
        self.assertIsNone(saved)
        self.assertEqual(self.config, original)
        self.assertIn('state unknown; install if missing', output)
        self.assertIn('state unknown', output)
        self.assertEqual(list(self.home.iterdir()), [])

    def test_browser_only_selection_is_verified_without_group_flag(self):
        self.config.update(package_groups=[], modules=[], browser_selection=['firefox'])
        with patch.object(cli, 'load', return_value=(self.config, self.catalog)), \
             patch.object(cli.platform, 'system', return_value='Darwin'), \
             patch.object(cli, 'homebrew', return_value='fake-brew'), \
             patch.object(cli, 'installed_packages', return_value={'formulae': set(), 'casks': set()}), \
             patch('sys.stdout', new_callable=io.StringIO) as output:
            self.assertEqual(cli.main(['verify', '--json', '--check-packages']), 1)
        self.assertIn('casks:firefox', output.getvalue())

    def test_configure_queries_receipts_only_for_interactive_mac(self):
        installed = {'formulae': set(), 'casks': {'firefox'}}
        args = type('Args', (), {'defaults': False})()
        with patch.object(cli, 'load_for_configure', return_value=(self.config, self.catalog)), \
             patch.object(cli.platform, 'system', return_value='Darwin'), \
             patch('sys.stdin.isatty', return_value=True), patch('sys.stdout.isatty', return_value=True), \
             patch.object(cli, 'homebrew', return_value='fake-brew'), \
             patch.object(cli, 'installed_packages', return_value=installed) as query, \
             patch.object(tui, 'choose', return_value=None) as selector, \
             patch('sys.stdout', new_callable=io.StringIO) as output:
            # StringIO is not a terminal; explicitly provide its terminal method.
            output.isatty = lambda: True
            self.assertEqual(cli.configure(args), 0)
            selector.assert_called_once_with(self.config, self.catalog, installed)
            query.assert_called_once_with('fake-brew')
        self.assertEqual(list(self.home.iterdir()), [])

    def test_preview_separates_requested_installed_missing_and_retained(self):
        self.config.update(package_groups=[], modules=[], browser_selection=['firefox', 'microsoft-edge'])
        installed = {'formulae': set(), 'casks': {'firefox', 'google-chrome'}}
        saved, output = choose(self.config, self.catalog, [ord('p'), ord('s')], installed)
        self.assertEqual(saved, self.config)
        self.assertIn('[x] Browser firefox — installed', output)
        self.assertIn('[ ] Browser google-chrome — installed', output)
        self.assertIn('casks:microsoft-edge — install missing', output)
        self.assertIn('casks:firefox — already installed', output)
        self.assertIn('No uninstall', output)
        self.assertNotIn('casks:google-chrome — install', output)

    def test_browser_preset_reselects_all_and_clear_overrides_it(self):
        self.config['browser_selection'] = ['firefox']
        keys = [ord('j')] * 4
        saved, output = choose(self.config, self.catalog, keys + [ord(' '), ord('s')])
        self.assertEqual(saved['browser_selection'], self.catalog['browsers']['casks'])
        self.assertIn('[-] browsers', output)
        cleared, _ = choose(saved, self.catalog, keys + [ord('c'), ord('s')])
        self.assertEqual(brewfile(cleared, self.catalog), brewfile(self.config, self.catalog).replace('cask "firefox"\n', ''))
        selected, _ = choose(cleared, self.catalog, keys + [ord('a'), ord('s')])
        self.assertEqual(selected['browser_selection'], self.catalog['browsers']['casks'])

    def test_tui_selects_one_browser_without_mutating_input(self):
        original = copy.deepcopy(self.config)
        # Four earlier categories, then browsers preset, then Chrome and Edge.
        saved, output = choose(self.config, self.catalog, [ord('j')] * 6 + [ord(' '), ord('s')])
        self.assertEqual(saved['browser_selection'], ['microsoft-edge'])
        self.assertEqual(self.config, original)
        self.assertIn('[x] Browser microsoft-edge', output)

    def test_explicit_browser_selection_replaces_group_preset(self):
        self.config['package_groups'] = ['browsers']
        self.config['browser_selection'] = ['firefox']
        validate(self.config, self.catalog)
        self.assertEqual(brewfile(self.config, self.catalog), 'cask "firefox"\n')
        self.config['package_groups'] = []
        self.assertEqual(brewfile(self.config, self.catalog), 'cask "firefox"\n')


if __name__ == '__main__':
    unittest.main()
