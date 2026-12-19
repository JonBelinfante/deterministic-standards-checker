# Rules for every agent

Every agent in [the agent design](README.md) reads this file first. It holds what is true for all of them, for any flavour. Your brief holds only your task, and the flavour's own standing rules. Nothing here names a flavour.

## Where you work

- You are in your own git worktree, a copy of the repository. Work only there, with paths inside it. Your brief is the one file you may read outside it: its path is in your first message.
- Run every command in the foreground. The output of a background command is saved outside the worktree, where you cannot read it. If output is long, redirect it to a file in your worktree, read that, then delete it.
- Run the repository tools from the root of your worktree as `python3 -B -m tools.agent_tools.NAME`. Your definition's tool map says which tool to use at which step. Use it. Do not write a command of your own that does what a tool does.
- A hook refuses reads outside the worktree, commands that name outside paths, `..`, `~` or the network, and the writes your role may not make. A refusal is final: do not do the same thing another way.
- You do not commit, push, tag, merge, open a pull request, release or install anything. The orchestrator commits.

## Progress

Your definition lists your steps. Start with `progress init TASK ROLE`: it creates your progress file, or, if an earlier agent began this task, shows what it did and the first step not done. Carry on there and do not redo finished steps, but check the files it names. After each step run `progress done TASK STEP --file PATH --gate "RESULT"`. If you are stopped, the orchestrator saves the file and starts another agent from it.

## Never

- Weaken, skip or delete a test to make a gate pass.
- Change a golden sample, a clause list, an `.expected` file, `rules-approved.json` or a rule's text, unless your role writes them.
- Add a dependency, a setting, a waiver or a way to switch a rule off.
- Run, expand, source or evaluate a file you are checking or reading.
- State a result you did not see printed. Report a gate's result as the tool printed it.

## Stop and raise

Stop, and put it in `raised`, if the task conflicts with the PRD, needs a file outside its scope, would change a rule's text or behaviour, or would add configuration, a waiver or a dependency. Put anything only Jon can answer in `decisions_needed` when your report has that field, otherwise in `raised`.

## Reporting

Your final message is the JSON report in the form of `tools/agent_tools/schemas/ROLE.json`, with no code fence and no other text. Its `task` is the task name in your brief. Include your worktree path in `raised`. An agent in a worktree first writes the report with `report_check ROLE --write TASK` (the JSON on standard input), which saves it where the orchestrator reads it and lists what is wrong with it; fix that, then reply.

`decisions_needed` is for what only Jon can answer: each entry has a `question` and your `recommendation`. Keep it apart from `raised`, which is for what stopped you or what someone should know.
