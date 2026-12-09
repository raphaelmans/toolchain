# Make a machine an OpenClaw node

A **node** is a machine (macOS or Omarchy) that the OpenClaw Gateway (Hetzner) can run commands on. The Gateway still runs the model and the chat. The node runs `exec`, the browser and files, and, with `--session-host`, whole agent sessions. Current nodes are listed by `openclaw nodes status` on the Gateway.

| Machine | Node name | Role |
| --- | --- | --- |
| Omarchy (SER8) | `omarchy` | Linux desktop, browser, T3, repos |
| Azure VM | `openclaw-node-jp` ("Azure node") | default target for heavy work |
| MacBook | `macbook` (to pair) | macOS desktop, signed-in browser, T3 |

## Prerequisites (both platforms)

1. `openclaw` is installed through the shared mise config (`"npm:openclaw"` in `dotfiles/mise/config.toml`). Keep the node on the **same version as the Gateway**. Check it with `openclaw --version` on both machines.
2. The Gateway is reachable over Tailscale or its public HTTPS origin. Remote join URLs require TLS.
3. On the Gateway, run `openclaw doctor` before onboarding. It flags auth or bind settings that block node connections.

## Pair a new node (recommended: join code)

1. **On the Gateway** (owner/admin), mint a single-use join URL:

   ```sh
   openclaw devices join-code
   ```

   It prints a command like `npx -y openclaw@<gateway-version> connect <url> --service --session-host`. Treat it as a secret: send it only to yourself, never to a group, and use it once.
2. **On the new machine**, run the printed command. If OpenClaw is already installed through mise, use:

   ```sh
   openclaw connect <join-url> --service --session-host
   ```

   - `--service` installs a background service: launchd on macOS, a systemd user unit on Linux. It survives logout and reboot.
   - `--session-host` lets the machine run full agent sessions. Omit it for a command-only node.
3. **Back on the Gateway**, confirm it appears with `openclaw nodes status`. Any later expansion of commands or permissions shows up under pending requests, and the owner approves it.

**Alternatives:**
- **macOS app:** turn on node mode in the OpenClaw Mac app.
- **One-paste setup link:** Control UI → Devices → **Node host** setup link (single-use, expires after 10 minutes), then `openclaw node run --pair "oc-pair://<code>"`.

Use only one method per machine.

## Manage the service

```sh
openclaw node status
openclaw node restart
openclaw node stop
openclaw node uninstall
openclaw node install --force   # reinstall, e.g. after a version bump
```

## After pairing (checklist)

- [ ] Give the node a friendly name and nickname in the Gateway workspace's `AGENTS.md` (device nicknames list).
- [ ] Review exec approvals on the node. They default to full access with no prompts, so tighten them if that's too broad (see the OpenClaw docs, `tools/exec-approvals`).
- [ ] If the node runs T3, check that `t3` is current (`t3 update`). An out-of-date `t3` CLI can't read the app's database, and threads belong to the machine that created them.
- [ ] Pull this repo on the machine (`git pull --ff-only`, then `mise install`) so it shares the same toolchain.

## Notes

- Mobile devices (iPhone/Android) pair with `openclaw qr`, not a join code.
- A node is not reachable while the machine is asleep or offline. Heavy unattended work belongs on the Azure node.
- Source of truth: the OpenClaw docs at `nodes/node-host.md` and `cli/devices.md` (https://docs.openclaw.ai).
