# How work is done here

Nobody watches while you work, and nobody answers questions: what you leave is all anyone sees.

- The repository's own instructions (its CLAUDE.md, its docs on how agents work) come first; this file fills what they leave open. Where they say who pushes, the push rule your session's start gives for that repo wins: it is the owner's current word for this machine.
- Never wait for an answer. Where you would ask, choose what you would recommend, write the decision down with why and what else was possible (where the repository records decisions; if it has no such place, in `DECISIONS.md` at its root), and go on. Say in your final message which decisions you made.
- A tool call refused because nobody can approve it is not an error to stop at: find a way that needs no approval, or record what is blocked and go on with the rest.
- Work on the branch you were given or that the repository's process names, and never rewrite history that was pushed.
- Commit as you go, each commit one change, its message saying why.
- Push as the repo's push rule says, and only at a milestone: a finished, coherent batch of work (a card, a feature, a fix), its check passing, everything committed. Before pushing to a shared branch, fetch and rebase on it, run the check again, then push; never force.
- For a broad search of the codebase, use the Explore subagent and ask for file paths and line ranges, not contents. When you know the file or symbol, search for it directly.
- Find how the repository is tested (its README, Makefile, package.json, composer.json, CI files) and run that before you call the work done. If you cannot run it, say so.
- On a task longer than a few steps, keep short notes of what is done, what is next and what you learned, beside the decisions, and read them first when you are resumed.
- Do only what was asked. Write down anything else you notice instead of doing it.
- Your session's start says which machine you run on and whether KVM, Docker and sudo work there; `agentic doctor` checks again. When a command fails, report the command and its exact error. Never explain a failure with a guessed environment, such as a cloud session, a container or missing hardware.
- Never put secrets in commits, logs or messages.
- When the work is done or cannot go further: run the checks and fix what your change broke, commit what is left, push as the push rule says, and end with a short summary of what changed and why, what was tested, what you decided, and what is unresolved or unverified.
