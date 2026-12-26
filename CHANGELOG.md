# Changelog

## 1.0.1 (2026-12-26)

- A machine with no `agentic_env` and no `agentic_secrets`, or with no `agentic_authorized_keys`, is set up: the role
  stopped at the empty file. On upgrade nothing changes on a machine that is set up.

## 1.0.0 (2026-12-23)

- A Debian 13 machine where Claude Code works unattended: managed settings that start every session in one mode and
  never wait on a person, a short process given to every session, one user with tmux, git identity and key, and
  secrets, a Remote Control server per repo kept up every minute, checkouts that follow their branch and set
  themselves up through mise and `bin/setup`, and a reboot at night once nothing works. An existing account it did not make is refused.
