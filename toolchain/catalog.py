from dataclasses import dataclass, replace

@dataclass(frozen=True)
class Tool:
    name: str
    group: str
    command: str
    owner: str
    spec: str = ''
    pin: str = ''
    platforms: tuple = ('darwin', 'linux')
    note: str = ''
    requires_verification: bool = False
    block: str = ''

def mise(group, lines):
    return [Tool(name, group, cmd, 'mise', spec, pin) for name, cmd, spec, pin in (line.split('|') for line in lines.strip().splitlines())]

TOOLS = mise('Runtimes', '''Node.js|node|node|26
pnpm|pnpm|pnpm|12
Bun|bun|bun|1
Python|python|python|3.15
Ruby|ruby|ruby|4.0
Rust|rustc|rust|stable
uv|uv|uv|0.13
Go|go|go|1.27
Deno|deno|deno|2''')
TOOLS += mise('AI and agents', '''Codex|codex|npm:@openai/codex|latest
Claude Code|claude|claude|latest
Google Antigravity CLI|agy|agy|latest
Grok|grok|grok|latest
OpenSpec|openspec|npm:@fission-ai/openspec|2
Herdr CLI|herdr|github:herdrdev/herdr|latest
Agent Desktop|agent-desktop|github:vercel-labs/agent-desktop|latest
Agent Browser|agent-browser|agent-browser|latest
OpenClaw|openclaw|npm:openclaw|latest
Skillshare|skillshare|github:runkids/skillshare|latest
OpenCode|opencode|opencode|latest
nano-pdf|nano-pdf|pipx:nano-pdf|latest''')
TOOLS += [Tool('treg','AI and agents','treg','mise','pipx:tools-registry[proxy]','latest',note='Extras syntax verified 2026-11-17.'), Tool('T3 CLI','AI and agents','t3','mise','npm:t3','latest',('linux',)),
          Tool('T3 CLI and service','AI and agents','t3','vendor',platforms=('darwin',),note='t3 launcher in ~/.local/bin, versions in ~/.t3/runtime; update with t3 update. t3 service install runs the server headless; the T3 Code desktop app (own updater, same version as t3) attaches as a client with Local environment off.')]
TOOLS += mise('Developer tools', '''GitHub CLI|gh|gh|2
ripgrep|rg|ripgrep|16
fd|fd|fd|10
fzf|fzf|fzf|latest
lazygit|lazygit|lazygit|latest
Neovim|nvim|neovim|0.13
tmux|tmux|tmux|3
jq|jq|jq|1
direnv|direnv|direnv|2
Worktrunk|wt|worktrunk|latest
Turborepo|turbo|npm:turbo|2
Portless|portless|npm:portless|latest
Playwright CLI|playwright-cli|npm:@playwright/cli|latest
Modern Web Guidance|modern-web-guidance|npm:modern-web-guidance|latest
Obsidian headless|ob|npm:obsidian-headless|latest''')
TOOLS += [Tool('Defuddle','Developer tools','defuddle','mise','npm:defuddle','latest',note='Verify npm package is the intended CLI.',requires_verification=True)]
TOOLS += [Tool('Microsoft MarkItDown','Developer tools','markitdown','mise','pipx:markitdown[extras=all]','latest',note='Converts documents to Markdown in an isolated Python environment with all optional format dependencies. Local document conversion needs no API key; optional cloud features require separate configuration.')]
TOOLS += [Tool('Firecrawl Local','Developer tools','firecrawl-local','mise','cargo:firecrawl-local','latest',
               note='Scrape, crawl and map locally. Use firecrawl-local crawl <URL> --limit <pages> to crawl a site. '
                    'Requires Rust and a C compiler; Chrome/Chromium for JavaScript pages. MCP uses Node.js 22+ and '
                    'firecrawl-mcp through npx. Set FIRECRAWL_CLOUD=off for local-only scraping; register MCP separately per client.')]
TOOLS += [Tool('fnox','Developer tools','fnox','mise','fnox','1',note='Cross-repo API keys: global ~/.config/fnox/config.toml (age-encrypted); zsh loads them with eval "$(fnox activate zsh)" after mise activate. Restore ~/.config/fnox/age.txt from the password manager on a new machine, then fnox check --all.'),
          Tool('age','Developer tools','age','mise','age','1',note='Encryption backend for fnox (age-keygen creates ~/.config/fnox/age.txt). Never commit the private key.')]
TOOLS += mise('Cloud and services', '''Supabase|supabase|supabase|3
Stripe|stripe|stripe|1
AWS CLI|aws|aws-cli|2
kubectl|kubectl|kubectl|latest
gcloud|gcloud|gcloud|latest
Vercel|vercel|npm:vercel|latest
Notion CLI|ntn|npm:ntn|latest
rclone|rclone|rclone|1
dotenvx|dotenvx|dotenvx|2
Infisical CLI|infisical|infisical|0.45
yt-dlp|yt-dlp|yt-dlp|latest''')
for name, cmd, mac, linux, note in [
 ('Git','git','','git','Apple Git on macOS; retain system copy. Install Homebrew git only if a newer version is needed.'),
 ('Docker','docker','docker','docker','Engine is separate: a desktop engine on macOS, the Docker service on Omarchy.'),
 ('Docker Compose','docker-compose','docker-compose','docker-compose','Engine is separate: a desktop engine on macOS, the Docker service on Omarchy.'),
 ('PostgreSQL','psql','postgresql@15','postgresql','Existing clusters require a separate migration decision.'),
 ('ffmpeg','ffmpeg','ffmpeg','ffmpeg',''), ('ImageMagick','magick','imagemagick','imagemagick',''),
 ('GnuPG','gpg','gnupg','gnupg',''), ('SQLite','sqlite3','sqlite','sqlite',''), ('tree','tree','tree','tree',''),
 ('Powerlevel10k','','powerlevel10k','zsh-theme-powerlevel10k','Prompt; config in ~/.p10k.zsh. Source from the package share dir ($HOMEBREW_PREFIX/share on macOS, /usr/share on Omarchy), never a git clone into ~/.oh-my-zsh/custom.'),
 ('zsh-autosuggestions','','zsh-autosuggestions','zsh-autosuggestions','Source from the package share dir.'), ('zsh-syntax-highlighting','','zsh-syntax-highlighting','zsh-syntax-highlighting','Source from the package share dir; load last.'),
 ('Ghostty','ghostty','ghostty','ghostty','Terminal (libghostty). Homebrew cask on macOS, pacman on Omarchy.'), ('ngrok','ngrok','ngrok','','Verify Arch source.'),
 ('CocoaPods','pod','cocoapods','','macOS only.'), ('Tailscale','tailscale','','tailscale','macOS uses vendor app; keep the CLI paired with its service.')]:
    if mac: TOOLS.append(Tool(name,'System utilities',cmd,'brew',mac,platforms=('darwin',),note=note))
    elif name in ('Git','Tailscale'): TOOLS.append(Tool(name,'System utilities',cmd,'vendor',platforms=('darwin',),note=note))
    if linux: TOOLS.append(Tool(name,'System utilities',cmd,'pacman',linux,platforms=('linux',),note=note))
    elif name in ('ngrok',): TOOLS.append(Tool(name,'System utilities',cmd,'manual',platforms=('linux',),note=note))
TOOLS += [Tool(name,'Vendor apps',cmd,'vendor',note=note) for name,cmd,note in [
 ('mise','mise','Install from mise.run; version 2026.11 or newer required.'),
 ('Cursor Agent','cursor-agent','Install with curl https://cursor.com/install -fsS | bash; also provides agent. Grok’s own installer links an agent command over it, so Grok comes from mise only.'),
 ('Oh My Zsh','','Plugins (git) only, ZSH_THEME=""; updates through its own updater.'),
 ('Cursor CLI','cursor','Provided by the Cursor app.'),
 ('Herdr app','herdr-app','Install Herdr app and Herdr Core (herdr-app, herdr-core, hc) with curl -fsSL https://releases.herdr.dev/app/install.sh | sh; updates through the app. Separate from the mise-managed Herdr CLI.'),
 ('browse','browse','Use browse’s installer; mise fx is unrelated.'),
 ('Executor','executor','Executor (executor.sh, MCP gateway for agent apps). Preferred: no install. Add the Cloud remote MCP https://mcp.executor.sh/mcp (Streamable HTTP + OAuth) in each client: T3 Code via t3_mcp_server_update (name executor, url https://mcp.executor.sh/mcp), then Sign in on Settings > MCP servers; new T3 threads on every provider, Antigravity included, get the signed-in server (verified 2026-12-13; do not also add it to ~/.gemini/config/mcp_config.json, an unauthenticated entry there returns Unauthorized). Standalone agy only: agy mcp add executor https://mcp.executor.sh/mcp then agy /mcp > executor > Authenticate (Executor supports dynamic client registration), Claude Code via claude mcp add --transport http --scope user executor https://mcp.executor.sh/mcp; then run the client\'s connect/sign-in, choose the team, approve, and ask the agent to list Executor\'s tools. Optional local Executor 2 CLI: mise use -g \'github:UsefulSoftwareCo/executor[version_prefix=executor@]@<2.x version>\' (exact pin; GitHub latest and aqua are still v1 1.6.11, npm v2 beta fails the mise trust policy; ~160 MB download), or install with curl -fsSL https://executor.sh/docs/install.sh | sh (no Node.js; unpacks into ~/.executor/v2/runtime and links ~/.local/bin/executor). Update with executor upgrade (roll back with executor upgrade --rollback); the installer stops the background service first. Not mise: npm latest is still v1 (1.6.11) and v2 ships only as GitHub pre-releases and the npm beta tag. Local needs no sign-in; for Cloud run executor login, for Self-host executor login --host "$EXECUTOR_ORIGIN". Register the stdio bridge executor mcp in each client: T3 Code via t3_mcp_server_update (command executor, args ["mcp"]), Claude Code via claude mcp add executor -- executor mcp, Codex via [mcp_servers.executor] command = "executor", args = ["mcp"]. Verify with executor search "apps".'),
 ('Paper','paper-desktop','Linux: run scripts/paper/update-paper.sh (installs the official AppImage to ~/.local/opt/paper, or $HOME/opt/paper if that already exists; links paper-desktop and update-paper into ~/.local/bin; writes a .desktop entry). Latest URLs are https://download.paper.design/linux/appImage/x64 and .../arm64; the script compares the ETag (the file MD5) and downloads only when it changes. Pass --install-timer for a daily systemd user timer. The AppImage has no AppImageUpdate metadata; ToDesktop may self-update only while the GUI AppImage is running. Do not name the binary paper: /usr/bin/paper is libpaper on Arch. macOS: install from https://paper.design/downloads and use the in-app updater. Remote MCP (no desktop required): add https://mcp.paper.design and complete Paper OAuth at login.paper.design. Local MCP still uses Paper Desktop or the Paper CLI (paper mcp).')]]
TOOLS += [Tool(name,'Built from our repos',cmd,'manual',note=note) for name,cmd,note in [
 ('lific','lific','Build from raphaelmans/lific (our fork; cargo install lific and upstream releases install the original): cd web && bun install --frozen-lockfile --ignore-scripts && bun run build && cd .. && cargo build --release --locked, then ln -sf "$PWD/target/release/lific" ~/.local/bin/lific. Update with git pull and rebuild.'),
 ('herdr-viz','herdr-viz','Link from raphaelmans/herdr-app cloned to ~/.config/herdr-app: ln -sf ~/.config/herdr-app/mods/viz/herdr-viz ~/.local/bin/herdr-viz. Runs on mise Node; update with git pull there.')]]

# Composition for machines with different roles. Each tool belongs to exactly one block
# or is an add-on. A role lists blocks and add-ons; blocks and add-ons pull in what they need.
BLOCKS = {
    'core': ([], ['mise', 'Git', 'GnuPG', 'Tailscale', 'fnox', 'age', 'ripgrep', 'fd', 'fzf', 'jq', 'tree', 'tmux', 'direnv']),
    'node': (['core'], ['Node.js', 'pnpm', 'Bun', 'Deno']),
    't3': (['node'], ['T3 CLI', 'T3 CLI and service']),
    'python': (['core'], ['Python', 'uv']),
    'systems-lang': (['core'], ['Rust', 'Go']),
    'ruby': (['core'], ['Ruby', 'CocoaPods']),
    'shell': (['core'], ['Oh My Zsh', 'Powerlevel10k', 'zsh-autosuggestions', 'zsh-syntax-highlighting', 'Neovim']),
    'hosting': (['core'], ['Docker', 'Docker Compose', 'ngrok']),
    'data': (['core'], ['PostgreSQL', 'SQLite']),
    'secrets': (['core'], ['dotenvx', 'Infisical CLI']),
    'repo': (['node'], ['GitHub CLI', 'lazygit', 'Worktrunk', 'Turborepo', 'Portless']),
    'agents': (['node'], ['Claude Code', 'Codex', 'Google Antigravity CLI', 'OpenCode']),
    'agent-ops': (['node', 'python'], ['OpenClaw', 'Herdr CLI', 'Skillshare', 'Executor', 'treg', 'Modern Web Guidance']),
    'browser': (['node'], ['Agent Browser', 'browse']),
    'extract': (['node', 'python', 'systems-lang'], ['Defuddle', 'Microsoft MarkItDown', 'Firecrawl Local', 'nano-pdf']),
    'media': (['python'], ['ffmpeg', 'ImageMagick', 'yt-dlp']),
    'deploy': (['node'], ['Vercel', 'Supabase', 'Stripe']),
    'notes': (['node'], ['Notion CLI', 'Obsidian headless']),
    'desktop': (['core'], ['Ghostty', 'Herdr app', 'Paper', 'Agent Desktop']),
}
# Optional single tools, picked per machine on top of blocks: tool name -> blocks it needs.
ADDONS = {
    'Grok': ['core'], 'Cursor CLI': ['desktop'], 'Cursor Agent': ['core'], 'OpenSpec': ['node'],
    'herdr-viz': ['node'], 'Playwright CLI': ['node'],
    'AWS CLI': ['core'], 'gcloud': ['core'], 'kubectl': ['core'], 'rclone': ['core'],
    'lific': ['node', 'systems-lang'],
}
ADDON = 'add-on'
# Every role gets core and t3 (essential); see expand().
ESSENTIAL = ['core', 't3']
ROLES = {
    'workhorse': list(BLOCKS) + list(ADDONS),
    'workhorse-headless': [b for b in BLOCKS if b != 'desktop'] + [a for a, needs in ADDONS.items() if 'desktop' not in needs],
    'agent-node': ['shell', 'python', 'repo', 'agents', 'agent-ops', 'browser', 'secrets'],
    'scraper': ['browser', 'extract', 'media'],
    'app-host': ['hosting', 'data', 'secrets', 'deploy'],
    'media-worker': ['media'],
    'ops-box': ['shell', 'secrets', 'hosting', 'AWS CLI', 'gcloud', 'kubectl', 'rclone'],
    'minimal': [],
}

_block_of = {tool: block for block, (_, tools) in BLOCKS.items() for tool in tools}
_block_of.update({tool: ADDON for tool in ADDONS})
TOOLS = [replace(t, block=_block_of.get(t.name, '')) for t in TOOLS]

def expand(items):
    """Resolve block and add-on names into (blocks, add-ons), including ESSENTIAL and dependencies."""
    blocks, addons = [], []
    def need(block):
        if block not in BLOCKS: raise KeyError(f'unknown block {block!r}')
        if block in blocks: return
        for dep in BLOCKS[block][0]: need(dep)
        blocks.append(block)
    for item in ESSENTIAL + list(items):
        if item in BLOCKS: need(item)
        elif item in ADDONS:
            for dep in ADDONS[item]: need(dep)
            if item not in addons: addons.append(item)
        else: raise KeyError(f'unknown block or add-on {item!r}')
    return blocks, addons

def tools_for(items, tools=None):
    """Tools for a list of blocks and add-ons, in catalog order."""
    blocks, addons = expand(items)
    wanted = set(addons) | {t for b in blocks for t in BLOCKS[b][1]}
    return [t for t in (TOOLS if tools is None else tools) if t.name in wanted]
