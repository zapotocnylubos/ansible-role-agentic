# Ansible role: agentic

[![CI](https://github.com/zapotocnylubos/ansible-role-agentic/actions/workflows/ci.yml/badge.svg)](https://github.com/zapotocnylubos/ansible-role-agentic/actions/workflows/ci.yml)

A Debian machine where Claude Code works on your repos while nobody watches. You start or follow a session from
the Claude app on your phone or laptop, or SSH in and attach to its tmux. Meant for a machine of its own, a VM or a
spare box, that you manage like any other server.

## What you get

- **A Remote Control server per repo.** Each repo is cloned to `~/work/<repo>` and listed in the Claude app as
  `<machine>/<repo>`. From there you start a session, each in a worktree of its own, or follow one that runs; the one
  already there works in the checkout itself. A
  timer checks every minute that each server is up, and starts it again if it stopped.
- **Sessions that never wait on you.** Managed settings start every session in one permission mode (`auto` by
  default, where a classifier blocks what is risky). What would ask a person is refused, and the session picks a
  way, writes the decision down and goes on. Bypassing permissions is off, and no MCP server starts.
- **A short process every session is given**: commit as you go, run the repo's tests, push only at a milestone and
  never force (the common forms of a force push are denied), and end with what changed, what was decided and what is
  unfinished. Each repo says who pushes: the
  session to the branch itself, its own branch for you to merge, or nobody.
- **Each session told where it runs**: the machine, whether KVM, Docker and sudo work there, and each repo's push
  rule, checked live. A session stops guessing that it is in a cloud container when a command fails.
- **Checkouts that stay current.** Each one follows its branch while no session works in it. Its toolchain comes
  from its own files (`.nvmrc`, `packageManager`, `.python-version`, `mise.toml`) through
  [mise](https://mise.jdx.dev), and its `bin/setup` runs after each new commit.
- **One user that works**, `agent`, with tmux, a git identity, a key per repo, an environment with secrets from your vault,
  and optionally sudo, Docker and KVM. Everything in its home is written as that user, never as root.
- **Updates and a reboot that waits.** Claude Code comes from Anthropic's apt repository; each run and unattended
  upgrades keep it on the stable channel, or it stays at the version you pin. When an update needs a reboot, the
  machine reboots at night once no session and no virtual machine works, waiting at most a week.
- **`agentic doctor`** says why a repo is not in the app or its sessions cannot work, and what to do.
- Safe to run again; check mode neither fails nor changes anything, on a new machine too.

The role leaves out SSH hardening, the firewall, security updates, Docker and the VPN: those are for roles such as
[`zapotocnylubos.baseline`](https://github.com/zapotocnylubos/ansible-role-baseline),
[`zapotocnylubos.docker`](https://github.com/zapotocnylubos/ansible-role-docker) and
[`zapotocnylubos.headscale`](https://github.com/zapotocnylubos/ansible-role-headscale).

## Requirements

- Debian 13, amd64 or arm64; KVM needs amd64.
- A Claude subscription with Remote Control (Pro, Max, Ultra, Team or Enterprise; not an API key). You log in on the
  machine, and again when the login ends.
- The machine can reach Anthropic, your git forge and the package registries your repos use.
- Unattended upgrades, such as the baseline role sets up, for Claude Code to stay current between runs and for an
  update to ask for a reboot.

## Install

```yaml
# requirements.yml
roles:
  - name: zapotocnylubos.agentic
    src: git+https://github.com/zapotocnylubos/ansible-role-agentic.git
    version: v1.2.0
```

The role needs no collection.

## Quick start

```yaml
# host_vars/devbox.yml
agentic_authorized_keys:
  - ssh-ed25519 AAAA... you@laptop
agentic_repos:
  - name: shop
    url: git@github.com:you/shop.git
    check: pnpm test
    push: branch
```

```yaml
# site.yml
- hosts: devbox
  become: true
  roles:
    - zapotocnylubos.agentic
```

The run prints a public key for each repo, ending in `<machine>/<repo>`. Add each to its repo as a deploy key, with
write access where sessions push. Then log Claude in:

```sh
ssh agent@devbox
tmux attach -t main
claude          # then /login
```

In the same `claude`, turn on *Push when Claude decides* in `/config`, and your phone hears when work is done or stuck.
Within a minute each repo shows up in the Claude app as `devbox/<repo>`; if one does not, `agentic doctor` says why.

## Options

| Variable                  | Default                       | What it does                                                          |
| ------------------------- | ----------------------------- | --------------------------------------------------------------------- |
| `agentic_repos`           | `[]`                          | The repos: `name`, `url`, `branch` (`main`), `check`, `push` (`branch`, `direct` or `none`). |
| `agentic_authorized_keys` | `[]`                          | Public SSH keys that may log in as the user.                          |
| `agentic_name`            | the short inventory hostname  | The machine's name in the Claude app and the status line.            |
| `agentic_user`            | `agent`                       | The Linux user Claude Code works as.                                  |
| `agentic_permission_mode` | `auto`                        | The mode sessions start in: `auto`, `default`, `acceptEdits`, `plan` or `dontAsk`. |
| `agentic_remote_control`  | `true`                        | A Remote Control server per repo.                                     |
| `agentic_sudo`            | `false`                       | Sudo without a password: root on the machine.                         |
| `agentic_docker`          | `false`                       | The docker group; Docker itself is another role's. Also root.        |
| `agentic_kvm`             | `false`                       | QEMU, and `/dev/kvm` for the user.                                    |
| `agentic_apt`             | `[]`                          | Debian packages the repos need that only root can install.           |
| `agentic_env`             | `{}`                          | Environment of sessions and shells, `NAME: value`.                    |
| `agentic_secrets`         | `{}`                          | The same, for secrets; never logged, readable only by the user.       |
| `agentic_git_name`        | `<name> (agentic)`            | Who its commits are by.                                               |
| `agentic_git_email`       | `<user>@<name>.invalid`       | Their email.                                                          |
| `agentic_git_key`         | `""`                          | A private SSH key for git. Empty: the machine makes one per repo.     |
| `agentic_claude_version`  | `""`                          | An exact claude-code version. Empty: the stable channel, kept current. |
| `agentic_reboot_auto`     | `true`                        | Reboot at night for an update, once nothing works.                    |
| `agentic_reboot_at`       | `"03:30"`                     | When, as `HH:MM`.                                                     |
| `agentic_reboot_defer`    | `7`                           | Nights it waits for work to end before it reboots even so.            |

`push` is said to every session for that repo, and holds at each milestone, a finished batch of work with its check
passing: `branch` pushes the session's own branch for you to merge, `direct` pushes to `branch` itself after a
rebase, `none` never pushes, and the checkout's push URL refuses.

## Using it

| You want to                          | You do                                                                    |
| ------------------------------------ | ------------------------------------------------------------------------- |
| Start or follow a session            | The Claude app, on the repo's `<machine>/<repo>` server                   |
| Work in the terminal                 | `ssh agent@<machine>`, `tmux attach -t main`; each server is a window `rc-<repo>` |
| Find out why a repo is not in the app | `agentic doctor`: the login and when it ends, each repo, KVM, Docker, sudo, the disk |
| Log Claude in again                  | `claude auth login`                                                       |
| See each repo's public key again     | `agentic key`                                                             |
| See what works right now             | `agentic busy`: exits 0 and says what while something works, 3 when nothing does |
| Set up a checkout or worktree        | `agentic setup` in it: the toolchain through mise, then its `bin/setup`   |
| Change anything                      | The variables, then run the role again                                    |

A server is started anew when the settings, the secrets or Claude Code change, once none of its sessions works, and
brings its sessions back; tmux itself is never restarted. A failed `bin/setup` is tried again each hour. Remote
Control's worktrees untouched for a week, with nothing unpushed, are removed.

## Recipes

### On a VPN, reachable only from your devices

With [`zapotocnylubos.baseline`](https://github.com/zapotocnylubos/ansible-role-baseline) and
[`zapotocnylubos.headscale`](https://github.com/zapotocnylubos/ansible-role-headscale), SSH listens only on the VPN
and the user that works may log in:

```yaml
# host_vars/devbox.yml
baseline_ssh_from:
  - tailscale0
baseline_ssh_users:
  - agent
```

```yaml
# site.yml
- hosts: devbox
  become: true
  roles:
    - zapotocnylubos.baseline
    - zapotocnylubos.headscale
    - zapotocnylubos.agentic
```

The VPN's policy says what the machine itself may reach; give it a tag of its own that reaches nothing of yours.

### A repo that runs containers or virtual machines

```yaml
agentic_docker: true    # with zapotocnylubos.docker before this role
agentic_kvm: true
```

A virtual machine the user runs (any `qemu-system-*` process) holds the nightly reboot back, like a working session.

## Good to know

- **Sudo or Docker is root.** A session with either can change the managed settings. Give them on a machine that
  serves only repos you trust each other with.
- **No sandbox.** Claude Code's Bash sandbox is off, since inside it `/dev/kvm`, the Docker socket and sudo do not
  work. The machine is the boundary.
- **The internet is open** to the machine: Anthropic, your forge and the package registries are needed. Whatever runs
  there, a repo's hooks and dependencies too, can read the secrets, every repo's git key and the Claude login.
- **A session that left something running** or scheduled, such as a build or a `/loop`, counts as working for a day after
  its last turn. Then its server may be restarted, which ends what it left.
- **The push rule is what sessions are told**, and only `none` is held to on the machine. Protect the branch on the
  forge to be sure.
- **A process that runs out of memory** is killed alone; its server and the other sessions go on.
- **A repo's own key is used in its checkout only.** A private submodule or dependency that is not in `agentic_repos`
  needs `agentic_git_key`, a key that reaches them all. Without Remote Control nothing is cloned for you:
  `git -c core.sshCommand='ssh -i ~/.ssh/agentic_repos/shop.key' clone <url> ~/work/shop`.
- **Repo hooks run**; no MCP server does, a repo's or yours.
- **The managed settings and the process bind every user** of the machine, an admin's own `claude` included. Only the
  user that works gets the shell setup: mise's tools, the secrets and the mode.
- **Taking Docker or KVM away** takes effect at the next reboot: the running tmux and its sessions keep the groups
  they started with, and the role never restarts them. Sudo goes at once.
- **Claude Code is not pinned by default.** It changes often, and a session wants the current one; Anthropic's stable
  channel is the pin. Set `agentic_claude_version` to hold one.
- **A repo removed from `agentic_repos`** loses its server at the next minute, once no session works in it; its
  checkout and its key stay. Remove its deploy key on the forge.

## Development

```sh
bin/setup                   # the pinned tools in .venv, and the collections
.venv/bin/yamllint .
.venv/bin/ansible-lint
.venv/bin/molecule test     # a Debian 13 container on Docker
```

Molecule boots a Debian 13 container with systemd and applies the role over real SSH through an "operator"
container, as an admin who becomes root and the user that works. The operator is also the forge the repos are cloned
from. Check mode runs on the fresh host and on the converged one. The tests cover:
- logging in as the user with the person's key, and finding tmux;
- Claude Code installed, and the managed settings: the mode, nothing waiting on a person, no bypass, no MCP servers,
  no force push;
- one server per repo, named `<machine>/<repo>` and serving every session, each in a checkout cloned with the
  git key and set up by its `bin/setup`, a failing setup recorded, and Remote Control's first questions answered;
- a push refused from a repo set to `none`;
- without a key in the settings, a key per repo, a repo cloned and pushed to with its own, and one that knows only the
  machine's earlier key still reached;
- the secrets in a login shell, readable only by the user and nowhere else;
- what a session is told at its start, and what `agentic doctor` finds broken;
- a process out of memory not ending its server;
- a stopped server started again by the timer;
- the nightly reboot: done when nothing works, waiting while a session works, whose server is left
  alone too, while a virtual machine runs and when the state cannot be read;
- settings it refuses: root, the admin's own account, bypassed permissions, a token in a repo's url;
- a folder of the user's swapped for a link to root's, and nothing written through it;
- sudo given, with no keys, environment or secrets set, then taken away.

The container has no Claude login, so no server connects; a real machine shows that.

## License

MIT
