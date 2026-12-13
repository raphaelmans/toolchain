import argparse
import curses
import json
import os
import platform
import sys
from dataclasses import asdict
from .catalog import ADDON, ADDONS, BLOCKS, ESSENTIAL, ROLES, TOOLS, expand, tools_for


def platform_name():
    return {'Darwin': 'darwin', 'Linux': 'linux'}.get(platform.system(), 'unsupported')

def catalog():
    return [t for t in TOOLS if platform_name() in t.platforms]

def paths(command):
    if not command:
        return []
    result = []
    for directory in os.get_exec_path():
        p = os.path.join(directory, command)
        if os.path.isfile(p) and os.access(p, os.X_OK) and p not in result:
            result.append(p)
    return result

def audit():
    rows = []
    for t in catalog():
        found = paths(t.command)
        rows.append({**asdict(t), 'paths': found, 'status': 'found' if found else 'missing'})
    return {'schema_version': 1, 'platform': platform_name(), 'tools': rows,
            'limitations': ['PATH discovery does not establish package ownership or version compliance.', 'Inspect duplicate installations and shell activation before removing anything.']}

def make_plan(selected):
    actions = []
    prerequisites = ['Install the platform package manager and mise 2026.11+ first.', 'Ensure mise is activated in the shell.', 'Review unverified packages and existing owners.']
    for t in selected:
        found = paths(t.command)
        note = t.note
        if t.requires_verification:
            argv = []
        elif t.owner == 'mise':
            argv = ['mise', 'use', '--global', f'{t.spec}@{t.pin}']
            updater_setting = {'claude': 'DISABLE_AUTOUPDATER=1', 'grok': 'GROK_DISABLE_AUTOUPDATER=1'}.get(t.spec)
            if updater_setting:
                prerequisites.append(f'Manually persist {updater_setting} in the environment used to launch {t.name} before installation or use, so mise owns updates.')
            if found and not any('/mise/' in p for p in found):
                note += ' Existing executable may have another owner; inspect before migration.'
            if t.name == 'Neovim' and platform_name() == 'linux': note += ' Check Omarchy config compatibility first.'
        elif t.owner == 'brew': argv = ['brew', 'install', t.spec]
        elif t.owner == 'pacman': argv = ['sudo', 'pacman', '-S', '--needed', t.spec]
        else: argv = []
        actions.append({'name': t.name, 'owner': t.owner, 'command': argv, 'existing_paths': found, 'note': note.strip()})
    return {'schema_version': 1, 'platform': platform_name(), 'actions': actions,
            'prerequisites': prerequisites,
            'verification': ['mise doctor', 'mise ls', 'Check command paths and versions in interactive and non-interactive shells.']}

def blocks_data():
    names = {t.name for t in catalog()}
    return {'essential': ESSENTIAL,
            'blocks': {b: {'needs': needs, 'tools': [t for t in tools if t in names]} for b, (needs, tools) in BLOCKS.items()},
            'addons': [a for a in ADDONS if a in names],
            'roles': ROLES,
            'unassigned': [t.name for t in catalog() if not t.block]}

def select(stdscr, items):
    curses.curs_set(0)
    chosen, cursor, top = set(), 0, 0
    while True:
        stdscr.erase()
        h, w = stdscr.getmaxyx()
        stdscr.addnstr(0, 0, 'Space: toggle  a: all  n: none  g: block  Enter: plan  q: quit', max(0, w-1))
        if cursor < top: top = cursor
        if cursor >= top + max(1, h-2): top = cursor - max(1, h-2) + 1
        for row, i in enumerate(range(top, min(len(items), top + max(1, h-2))), 1):
            t = items[i]
            line = f"[{'x' if i in chosen else ' '}] {t.block or 'unassigned'} / {t.name} ({t.owner}{' ' + t.pin if t.pin else ''})"
            stdscr.addnstr(row, 0, line, max(0, w-1), curses.A_REVERSE if i == cursor else 0)
        stdscr.refresh()
        key = stdscr.getch()
        if key in (ord('q'), 27): return None
        if key in (curses.KEY_DOWN, ord('j')): cursor = min(len(items)-1, cursor+1)
        elif key in (curses.KEY_UP, ord('k')): cursor = max(0, cursor-1)
        elif key == ord(' '): chosen.symmetric_difference_update({cursor})
        elif key == ord('a'): chosen = set(range(len(items)))
        elif key == ord('n'): chosen.clear()
        elif key == ord('g'):
            group = {i for i,t in enumerate(items) if t.block == items[cursor].block}
            if group <= chosen: chosen -= group
            else: chosen |= group
        elif key in (10, 13, curses.KEY_ENTER): return [items[i] for i in sorted(chosen)]

def main():
    parser = argparse.ArgumentParser(description='Audit and plan a toolchain migration.')
    sub = parser.add_subparsers(dest='action', required=True)
    for name in ('audit', 'catalog', 'blocks', 'select'):
        p = sub.add_parser(name)
        if name != 'select': p.add_argument('--json', action='store_true')
    p = sub.add_parser('plan', help='Print a plan for a role and/or blocks and add-ons (core and t3 are always included).')
    p.add_argument('--role', choices=sorted(ROLES))
    p.add_argument('--blocks', default='', help='Comma-separated block names.')
    p.add_argument('--addons', default='', help='Comma-separated add-on tool names.')
    args = parser.parse_args()
    if platform_name() == 'unsupported': parser.error('Only macOS and Linux are supported.')
    if args.action == 'catalog':
        data = [asdict(t) for t in catalog()]
        if args.json: print(json.dumps(data, indent=2))
        else:
            for t in catalog(): print(f'{t.block or "unassigned":13} {t.name:24} {t.owner:8} {t.spec} {t.pin}')
    elif args.action == 'blocks':
        data = blocks_data()
        if args.json: print(json.dumps(data, indent=2))
        else:
            for name, b in data['blocks'].items(): print(f"{name:13} needs {', '.join(b['needs']) or '-':28} {', '.join(b['tools'])}")
            print(f"\n{ADDON:13} {', '.join(data['addons'])}")
            for name, items in data['roles'].items(): print(f"role {name:18} {', '.join(items) or '(essential only)'}")
            if data['unassigned']: print(f"\nunassigned    {', '.join(data['unassigned'])}")
    elif args.action == 'plan':
        items = (ROLES[args.role] if args.role else []) + [x.strip() for x in f'{args.blocks},{args.addons}'.split(',') if x.strip()]
        try: blocks, addons = expand(items)
        except KeyError as e: parser.error(e.args[0])
        plan = make_plan(tools_for(items, catalog()))
        print(json.dumps({**plan, 'role': args.role, 'blocks': blocks, 'addons': addons}, indent=2))
        print('\nThis is a plan only. Review ownership, prerequisites and commands before running them.')
    elif args.action == 'audit':
        data = audit()
        if args.json: print(json.dumps(data, indent=2))
        else:
            for t in data['tools']: print(f"{t['group']:20} {t['name']:20} {t['owner']:8} {', '.join(t['paths']) or 'missing'}")
            print('\n' + '\n'.join(data['limitations']))
    else:
        if not sys.stdin.isatty() or not sys.stdout.isatty(): parser.error('select requires an interactive terminal')
        selected = curses.wrapper(select, catalog())
        if selected is None: return
        print(json.dumps(make_plan(selected), indent=2))
        print('\nThis is a plan only. Review ownership, prerequisites and commands before running them.')

if __name__ == '__main__': main()
