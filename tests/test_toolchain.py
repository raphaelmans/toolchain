import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
from toolchain.__main__ import audit, catalog, make_plan
from toolchain.catalog import ADDONS, BLOCKS, ROLES, TOOLS, expand, tools_for

class ToolchainTest(unittest.TestCase):
    @patch('toolchain.__main__.platform_name', return_value='darwin')
    def test_platform_owner_and_unique_names(self, _):
        tools = catalog()
        self.assertEqual(len({x.name for x in tools}), len(tools))
        self.assertEqual(next(x.owner for x in tools if x.name == 'Git'), 'vendor')
        self.assertFalse(any(x.spec == 'npm:t3' for x in tools))

    @patch('toolchain.__main__.paths', return_value=[])
    def test_opencode_is_mise_owned_latest_on_every_platform(self, _):
        for platform in ('darwin', 'linux'):
            with self.subTest(platform=platform), patch('toolchain.__main__.platform_name', return_value=platform):
                tool = next(t for t in catalog() if t.name == 'OpenCode')
                self.assertEqual((tool.owner, tool.spec, tool.pin), ('mise', 'opencode', 'latest'))

    @patch('toolchain.__main__.paths', return_value=[])
    def test_paper_is_vendor_owned_on_every_platform(self, _):
        for platform in ('darwin', 'linux'):
            with self.subTest(platform=platform), patch('toolchain.__main__.platform_name', return_value=platform):
                tool = next(t for t in catalog() if t.name == 'Paper')
                self.assertEqual((tool.owner, tool.command, tool.group), ('vendor', 'paper-desktop', 'Vendor apps'))
                action = make_plan([tool])['actions'][0]
                self.assertEqual(action['command'], [])
                self.assertIn('update-paper.sh', action['note'])
                self.assertIn('https://mcp.paper.design', action['note'])
                self.assertIn('download.paper.design/linux/appImage', action['note'])

    @patch('toolchain.__main__.paths', return_value=[])
    def test_executor_is_vendor_owned_with_mcp_bridge(self, _):
        for platform in ('darwin', 'linux'):
            with self.subTest(platform=platform), patch('toolchain.__main__.platform_name', return_value=platform):
                tool = next(t for t in catalog() if t.name == 'Executor')
                self.assertEqual((tool.owner, tool.command, tool.group), ('vendor', 'executor', 'Vendor apps'))
                action = make_plan([tool])['actions'][0]
                self.assertEqual(action['command'], [])
                self.assertIn('https://executor.sh/docs/install.sh', action['note'])
                self.assertIn('executor mcp', action['note'])
                self.assertIn('https://mcp.executor.sh/mcp', action['note'])

    @patch('toolchain.__main__.platform_name', return_value='linux')
    @patch('toolchain.__main__.paths', return_value=[])
    def test_plan_uses_pins_and_leaves_manual_items_manual(self, _, __):
        tools = catalog()
        chosen = [next(t for t in tools if t.name == n) for n in ('Node.js','Defuddle','Git')]
        actions = make_plan(chosen)['actions']
        self.assertEqual(actions[0]['command'], ['mise','use','--global','node@26'])
        self.assertEqual(actions[1]['command'], [])
        self.assertEqual(actions[2]['command'], ['sudo','pacman','-S','--needed','git'])

    @patch('toolchain.__main__.paths', return_value=[])
    def test_audit_schema(self, _):
        data = audit()
        self.assertEqual(data['schema_version'], 1)
        self.assertTrue(all(t['status'] == 'missing' for t in data['tools']))

    def test_npm_executable_discovery_and_planning(self):
        packages = {
            'Playwright CLI': ('playwright-cli', 'npm:@playwright/cli'),
            'Obsidian headless': ('ob', 'npm:obsidian-headless'),
        }
        with TemporaryDirectory() as directory:
            for command, _ in packages.values():
                executable = Path(directory) / command
                executable.write_text('#!/bin/sh\nexit 0\n')
                executable.chmod(0o755)
            for platform in ('darwin', 'linux'):
                with self.subTest(platform=platform), \
                     patch('toolchain.__main__.platform_name', return_value=platform), \
                     patch.dict('os.environ', {'PATH': directory}):
                    rows = {row['name']: row for row in audit()['tools']}
                    selected = [t for t in catalog() if t.name in packages]
                    actions = {action['name']: action for action in make_plan(selected)['actions']}
                    for name, (command, spec) in packages.items():
                        expected_paths = [str(Path(directory) / command)]
                        self.assertEqual(rows[name]['status'], 'found')
                        self.assertEqual(rows[name]['paths'], expected_paths)
                        self.assertEqual(actions[name]['existing_paths'], expected_paths)
                        self.assertEqual(actions[name]['command'], ['mise', 'use', '--global', f'{spec}@latest'])
                    self.assertNotIn('playwright-cli', rows)

    @patch('toolchain.__main__.platform_name', return_value='linux')
    @patch('toolchain.__main__.paths', return_value=[])
    def test_updater_prerequisites_follow_selection(self, _, __):
        settings = {'Claude Code': 'DISABLE_AUTOUPDATER=1', 'Grok': 'GROK_DISABLE_AUTOUPDATER=1'}
        for names in ((), ('Node.js',), ('Claude Code',), ('Grok',), ('Claude Code', 'Grok')):
            with self.subTest(selected=names):
                plan = make_plan([t for t in catalog() if t.name in names])
                words = ' '.join(plan['prerequisites']).split()
                for name, setting in settings.items():
                    self.assertEqual(setting in words, name in names)
                    if name in names:
                        prerequisite = next(p for p in plan['prerequisites'] if setting in p.split())
                        self.assertIn('Manually persist', prerequisite)
                        self.assertIn(name, prerequisite)
                self.assertEqual(len(plan['actions']), len(names))
                self.assertTrue(all(a['command'][:3] == ['mise', 'use', '--global'] for a in plan['actions']))

    @patch('toolchain.__main__.paths', return_value=[])
    def test_standard_sync_entries(self, _):
        for platform in ('darwin', 'linux'):
            with self.subTest(platform=platform), patch('toolchain.__main__.platform_name', return_value=platform):
                tools = {t.name: t for t in catalog()}
                actions = {a['name']: a for a in make_plan(list(tools.values()))['actions']}
                self.assertEqual(actions['Notion CLI']['command'], ['mise', 'use', '--global', 'npm:ntn@latest'])
                self.assertFalse(tools['treg'].requires_verification)
                self.assertEqual(actions['treg']['command'], ['mise', 'use', '--global', 'pipx:tools-registry[proxy]@latest'])
                self.assertTrue(tools['Defuddle'].requires_verification)
                self.assertEqual((tools['Defuddle'].owner, tools['Defuddle'].spec), ('mise', 'npm:defuddle'))
                self.assertEqual(actions['Defuddle']['command'], [])
                self.assertNotIn('autojump', tools)
                for name in ('lific', 'herdr-viz'):
                    self.assertEqual((tools[name].owner, actions[name]['command']), ('manual', []))

    def test_every_tool_has_one_block_or_is_an_addon(self):
        placed = [t for _, tools in BLOCKS.values() for t in tools] + list(ADDONS)
        self.assertEqual(len(placed), len(set(placed)))
        names = {t.name for t in TOOLS}
        self.assertLessEqual(set(placed), names)
        self.assertFalse([t.name for t in TOOLS if not t.block])
        self.assertFalse({'cmux', 'playwright-cli'} & names)
        for needs in [n for n, _ in BLOCKS.values()] + list(ADDONS.values()):
            self.assertLessEqual(set(needs), set(BLOCKS))

    def test_addons(self):
        self.assertEqual(set(ADDONS), {'Grok', 'Cursor CLI', 'Cursor Agent', 'OpenSpec', 'herdr-viz', 'Playwright CLI',
                                       'AWS CLI', 'gcloud', 'kubectl', 'rclone', 'lific'})
        self.assertTrue(all(t.block == 'add-on' for t in TOOLS if t.name in ADDONS))

    def test_roles_always_include_core_and_t3_with_dependencies(self):
        for role, items in ROLES.items():
            with self.subTest(role=role):
                blocks, addons = expand(items)
                self.assertEqual(blocks[:3], ['core', 'node', 't3'])
                for b in blocks: self.assertLessEqual(set(BLOCKS[b][0]), set(blocks[:blocks.index(b)]))
        self.assertEqual(expand(['Cursor CLI'])[0][-1], 'desktop')
        self.assertNotIn('desktop', expand(ROLES['workhorse-headless'])[0])
        with self.assertRaises(KeyError): expand(['cmux'])

    @patch('toolchain.__main__.paths', return_value=[])
    def test_t3_is_essential_on_every_platform(self, _):
        for platform, name in (('darwin', 'T3 CLI and service'), ('linux', 'T3 CLI')):
            with self.subTest(platform=platform), patch('toolchain.__main__.platform_name', return_value=platform):
                self.assertIn(name, [t.name for t in tools_for([], catalog())])

if __name__ == '__main__': unittest.main()
