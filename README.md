# Toolchain

An agent-friendly local toolchain audit and migration planner for macOS and Omarchy/Arch Linux. The catalog encodes the adopted [CLI Toolchain Standard](https://app.notion.com/p/4189439f148681599f1ceaaeb1b9f793), including owners, version prefixes and manual verification items. The Notion page remains the decision source; a public reader may not have access to it.

Requires Python 3.11+; no runtime dependencies. From a checkout:

```sh
python3 -m toolchain catalog
python3 -m toolchain audit
python3 -m toolchain audit --json
python3 -m toolchain select
python3 -m toolchain blocks
python3 -m toolchain plan --role agent-node --addons Grok,OpenSpec
```

Or install with `python3 -m pip install .` and use `toolchain` in place of `python3 -m toolchain`.

In the selector, move with arrows or j/k; space toggles an item, **g** toggles the current block, **a** selects all, **n** clears all, and Enter prints a reviewable JSON plan. The selector starts with nothing selected. `catalog --json` exposes the platform-filtered catalog for agents. The plan contains argument arrays, existing paths, notes, prerequisites and verification steps. It never runs commands.

## Blocks, add-ons and roles

For machines with different jobs (such as VPSes), every tool belongs to one block or is an add-on. Blocks are sets of tools that are installed together, add-ons are single optional tools, and a role is a list of blocks and add-ons. `core` and `t3` are essential and always included. Blocks and add-ons pull in the blocks they need (for example, `agents` needs `node`). `blocks` lists them all. `plan --role`, `--blocks` and `--addons` print the same reviewable JSON plan as `select`, and in the selector **g** toggles a block. The `workhorse` role takes everything; `workhorse-headless` drops the `desktop` block for servers.

## Shared mise config

The global mise config for macOS and Omarchy lives in `dotfiles/mise/config.toml`. Link `~/.config/mise/config.toml` to its absolute path in your checkout. Back up and compare any existing config before linking. Commit and push shared edits, then run `git pull --ff-only` and `mise install` on the other machine. The shared config accepts releases immediately. Version ranges and `latest` resolve at install time.

## Agent workflow

1. Run `audit --json`, inspect discovered paths and compare them with the catalog. PATH presence alone does not prove package ownership, version compliance or absence of other copies. Inspect package managers and `mise ls` as needed.
2. Ask the person to choose tools through `select`, or construct a plan from an explicit selection. Review the commands, platform, pin and notes. Install the package manager and mise 2026.11+ first.
3. Execute only approved, understood commands. The planner does not uninstall existing installations or change shell configuration: identify package ownership and dependencies first. Preserve system runtimes and services. Migrating PostgreSQL clusters requires a separate decision. Verify uncertain entries (treg and Defuddle) and Omarchy Neovim compatibility before installing. Entries marked `requires_verification` retain their recorded owner and pin but produce no installation command until the standard is reconciled.
4. Activate mise in the user's shell, then check `mise doctor`, `mise ls`, command paths and versions in interactive and non-interactive shells. Report unresolved ownership, duplicates and failures. Do not install pending, dropped or per-project tools from the reference as global tools.

`mise use --global` updates the existing global mise config; inspect it before execution. Claude and Grok plans include manual prerequisites to persist `DISABLE_AUTOUPDATER=1` and `GROK_DISABLE_AUTOUPDATER=1`, respectively, so mise owns updates. Vendor applications and tools built from our own repos (lific, herdr-viz) are manual steps; they are not reinstalled automatically. Paper on Linux is installed and updated with `scripts/paper/update-paper.sh` (see the catalog note for Remote MCP). On Linux, package commands target Arch/pacman and need adaptation on other distributions. Review every planned command, especially when select-all includes software already present.

The last synced Notion revision is recorded in [docs/notion-sync.md](docs/notion-sync.md).

## OpenClaw nodes

To make a macOS or Omarchy machine an OpenClaw node (so the Gateway can run commands, browser and agent sessions on it), follow [docs/openclaw-node.md](docs/openclaw-node.md).

## Development

```sh
python3 -m unittest discover -s tests
```

Audit results can contain local paths; review them before sharing. No telemetry is collected.
