"""What the tools share: this machine's settings, the user's state under ~/.agentic, and what works now."""

import glob
import json
import os
import socket
import subprocess
import time

CONFIG = os.environ.get("AGENTIC_CONFIG", "/etc/agentic/agentic.json")
ROOT = os.environ.get("AGENTIC_HOME", os.path.join(os.path.expanduser("~"), ".agentic"))
SESSIONS = os.path.join(ROOT, "sessions")
SETUPS = os.path.join(ROOT, "setup")
# A session whose transcript has not changed for this long is not working, whatever its record says: one killed
# without its hooks, by the OOM killer say, leaves its record at working.
STALE = 2 * 3600
# One that waits for what it left running or scheduled writes nothing meanwhile.
STALE_WAITING = 24 * 3600


def config():
    return read_json(CONFIG)


def read_json(path, default=None):
    try:
        with open(path) as handle:
            return json.load(handle)
    except (OSError, ValueError):
        return default


def write_json(path, value):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    temporary = "%s.%d.tmp" % (path, os.getpid())
    with open(temporary, "w") as handle:
        json.dump(value, handle, sort_keys=True)
        handle.write("\n")
    os.replace(temporary, path)


def docker_socket():
    host = os.environ.get("DOCKER_HOST") or "unix:///var/run/docker.sock"
    return host[len("unix://"):] if host.startswith("unix://") else None


def answers(path):
    """Whether a unix socket accepts a connection."""
    try:
        with socket.socket(socket.AF_UNIX, socket.SOCK_STREAM) as connection:
            connection.settimeout(3)
            connection.connect(path)
        return True
    except (OSError, TypeError):
        return False


def sudo_works():
    try:
        return subprocess.run(["sudo", "-n", "true"], capture_output=True, timeout=10).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def capabilities(who):
    """What the settings give the user, each checked as this process sees it: [(name, given, works, how)]."""
    sock = docker_socket()
    return [
        ("KVM", bool(who.get("kvm")), os.access("/dev/kvm", os.R_OK | os.W_OK), "/dev/kvm"),
        ("Docker", bool(who.get("docker")), answers(sock), "the machine's daemon, %s" % sock),
        ("sudo", bool(who.get("sudo")), sudo_works(), "sudo without a password, root on this machine"),
    ]


def memory():
    try:
        with open("/proc/meminfo") as handle:
            for line in handle:
                if line.startswith("MemTotal:"):
                    return "%d GB" % round(int(line.split()[1]) / 1024 / 1024)
    except (OSError, ValueError, IndexError):
        pass
    return "unknown"


def where(who):
    """What a session is told at its start: where it runs and what works there, checked now."""
    lines = [
        "You run on %s, a Debian 13 machine of the owner's, as user %s, with %s of memory. "
        "This is not a cloud session or a container." % (who.get("name"), who.get("user"), memory()),
    ]
    missing = []
    for name, given, works, how in capabilities(who):
        if given and works:
            lines.append("%s works: %s." % (name, how))
        elif given:
            missing.append(name)
            lines.append("%s is given here but does not work right now (%s); say so to the owner, do not work around it." % (name, how))
        else:
            lines.append("%s is not given here." % name)
    lines.append("Toolchains come from each repo's own files (.nvmrc, .python-version, packageManager, mise.toml) through mise, and "
                 "`agentic setup` prepares a checkout with them and the repo's bin/setup; in a new worktree, run it before you build or test.")
    for repo in who.get("repos") or []:
        status = setup_status(repo["name"])
        if status and not status.get("ok"):
            lines.append("The last setup of %s failed (see %s); its check may fail for that reason." % (repo["name"], status.get("log")))
    lines += push_rules(who)
    return "\n".join(lines), missing


PUSH = {
    "direct": "you push to %(branch)s yourself: `git fetch origin && git rebase origin/%(branch)s`, run the check again, "
    "`git push origin HEAD:%(branch)s`",
    "branch": "push the branch you work on, never %(branch)s (when you are on it, make a worktree of your own first); a person merges it",
    "none": "never push; a person does",
}


def push_rules(who):
    """What a session is told about pushing each repo: the owner's current word for this machine."""
    lines = []
    for repo in who.get("repos") or []:
        rule = PUSH.get(repo.get("push") or "branch", PUSH["branch"]) % {"branch": repo.get("branch") or "main"}
        check = " Its check: `%s`." % repo["check"] if repo.get("check") else ""
        lines.append("Repo %s (~/work/%s): %s.%s" % (repo["name"], repo["name"], rule, check))
    return lines


def processes():
    """This user's processes: [(argv, cwd)]."""
    found = []
    for pid in os.listdir("/proc"):
        if not pid.isdigit():
            continue
        try:
            if os.stat("/proc/" + pid).st_uid != os.getuid():
                continue
            with open("/proc/%s/cmdline" % pid, "rb") as handle:
                argv = [part.decode(errors="replace") for part in handle.read().split(b"\0") if part]
            found.append((argv, os.readlink("/proc/%s/cwd" % pid)))
        except OSError:
            continue
    return found


def inside(path, place):
    return bool(path) and (path + "/").startswith(place.rstrip("/") + "/")


def fresh(session, now):
    """Whether a session's transcript changed recently; a record without one counts by when its hooks last ran."""
    path = session.get("transcript")
    try:
        changed = os.path.getmtime(path) if path else session.get("seen", 0)
    except OSError:
        changed = session.get("seen", 0)
    return now - changed < (STALE_WAITING if session.get("waits") else STALE)


def working(now=None):
    """What of the user works now: sessions whose last word was a prompt, whose claude still runs in their folder and
    whose transcript is fresh, Remote Control's and the terminal's alike, and the virtual machines it runs:
    [{"what", "cwd"}]."""
    now = now or time.time()
    found = []
    running = processes()
    # A Remote Control server may host the session it reattaches to, and a session may have moved below its start.
    places = {cwd for argv, cwd in running if argv and os.path.basename(argv[0]) == "claude"}
    for path in glob.glob(os.path.join(SESSIONS, "*.json")):
        session = read_json(path) or {}
        cwd = session.get("cwd") or ""
        if session.get("state") == "working" and any(inside(cwd, place) for place in places) and fresh(session, now):
            found.append({"what": "session %s" % session.get("session"), "cwd": session["cwd"]})
    for argv, _ in running:
        if argv and os.path.basename(argv[0]).startswith("qemu-system"):
            name = argv[argv.index("-name") + 1] if "-name" in argv[:-1] else os.path.basename(argv[0])
            found.append({"what": "virtual machine %s" % name, "cwd": None})
    return found


SETUP_SECONDS = 1800
RETRY_SETUP = 3600
# mise first, so bin/setup finds the toolchain the repo's version files name.
SETUP = "mise install && if [ -x bin/setup ]; then bin/setup; fi"


def head_of(path):
    done = subprocess.run(["git", "rev-parse", "HEAD"], cwd=path, capture_output=True, text=True)
    return done.stdout.strip() if done.returncode == 0 else ""


def setup_status(name):
    return read_json(os.path.join(SETUPS, name + ".json")) or {}


def setup(path, name):
    """Prepares a checkout as its repo says, as a login shell would: the toolchain its version files name, through mise,
    then its own bin/setup. Returns whether that worked; ~/.agentic/setup/<name>.log holds what it said."""
    log = os.path.join(SETUPS, name + ".log")
    retry_at = time.time() + RETRY_SETUP
    os.makedirs(os.path.dirname(log), exist_ok=True)
    with open(log, "w") as out:
        out.write("$ %s  (in %s)\n" % (SETUP, path))
        out.flush()
        try:
            ok = subprocess.run(["bash", "-lc", SETUP], cwd=path, stdout=out, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, timeout=SETUP_SECONDS).returncode == 0
        except subprocess.TimeoutExpired:
            out.write("\nran over %d seconds\n" % SETUP_SECONDS)
            ok = False
            # Each try would hold up the servers of every repo for as long.
            retry_at = None
    write_json(os.path.join(SETUPS, name + ".json"), {"path": path, "head": head_of(path), "ok": ok, "log": log, "retry_at": retry_at})
    return ok
