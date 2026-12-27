# Changelog

## 1.2.0 (2026-12-27)

To do before the upgrade, only if you gave a repo a key of its own through a `Host` alias in `~/.ssh/config`: use the
forge's real host in its `url` and add the repo's new key, since the machine's keys are now offered before the alias's.

- Without `agentic_git_key`, each repo gets a key of its own, so a machine works on several GitHub repos, which take a
  deploy key for one repo only. The run and `agentic key` print them, each ending in `<machine>/<repo>`. On upgrade a
  repo that has the machine's earlier key goes on working with it; add its new key only to replace that one. A new
  machine no longer makes `~/.ssh/id_ed25519`, so private submodules and dependencies need `agentic_git_key`.

## 1.1.0 (2026-12-27)

To do before the upgrade: a repo url with a user or token before its host, `https://<token>@...`, is now refused, since
every user of the machine could read it. Take it out, use `agentic_git_key` or the machine's own key, and revoke the
token. On upgrade every Remote Control server starts anew once none of its sessions works.

- A restarted server brings back every session it served and takes new ones; it came back with only one.
- A session that compacted its context, or waits for something it left running, for up to a day, counts as working:
  its server is not restarted and the machine does not reboot under it. A damaged count of nights no longer reboots at
  once.
- What works is read from Claude Code itself (`claude agents --json`), and the role's own record is removed. A session
  stopped from the app no longer counts as working.
- `CLAUDE_CONFIG_DIR` in `agentic_env` or `agentic_secrets` is refused: its sessions would not be seen working.
- A process that runs out of memory is killed alone, no longer with its repo's server and all its sessions.
- A repo with a dot in its name gets one server, not one more each minute; the extra ones are stopped.
- Sessions start from the repo's `branch`, no longer from the forge's default one.
- A failed `bin/setup` is tried again each hour, unless it ran over half an hour, and `agentic setup` in the checkout
  clears it.
- A force push is denied also when its flag comes last in the command.
- `agentic doctor` also says what is wrong with the login, each repo and the disk, and what to do. It fails when
  something is.
- The process every session is given is a third shorter. It no longer has sessions look for a way around a refusal,
  push unfinished work or keep a `DECISIONS.md`; it has them search through the Explore subagent and send a push
  notification at the end.
- Kernel samepage merging, the memory priority of SSH and the needrestart setting are no longer set, and their files
  are removed; samepage merging stays on until the next reboot.

## 1.0.1 (2026-12-26)

- A machine with no `agentic_env` and no `agentic_secrets`, or with no `agentic_authorized_keys`, is set up: the role
  stopped at the empty file. On upgrade nothing changes on a machine that is set up.

## 1.0.0 (2026-12-23)

- A Debian 13 machine where Claude Code works unattended: managed settings that start every session in one mode and
  never wait on a person, a short process given to every session, one user with tmux, git identity and key, and
  secrets, a Remote Control server per repo kept up every minute, checkouts that follow their branch and set
  themselves up through mise and `bin/setup`, and a reboot at night once nothing works. An existing account it did not make is refused.
