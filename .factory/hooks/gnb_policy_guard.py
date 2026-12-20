#!/usr/bin/env python3
"""Factory PreToolUse policy hook for the GNB Payments API.

Enforces GNB-SEC-001: agents work through pull requests only.
  * No pushes to protected branches (main/master), however the push is spelled.
  * No merging pull requests or bypassing branch protection from the agent.
  * No edits to the Factory policy files that enforce this.

Exit code 2 blocks the tool call and returns stderr to the model. The hook is
deterministic, so it applies identically to every model a developer selects.
"""
import json
import os
import re
import shlex
import subprocess
import sys

PROTECTED_BRANCHES = {"main", "master"}
POLICY_FILES = re.compile(r"(^|[\s/\"':])\.factory/(hooks\.json|hooks/|settings(\.local)?\.json)")
SHELL_WRAPPERS = {"sh", "bash", "zsh", "dash"}
PREFIX_COMMANDS = {"command", "env", "nohup", "time", "sudo", "exec", "xargs"}
SEPARATORS = {"&&", "||", ";", "|", "&", "(", ")"}

POLICY_FOOTER = (
    "Policy GNB-SEC-001 (Gotham National Bank Secure SDLC): AI-assisted changes must reach "
    "'main' only through a reviewed pull request. Push to a feature branch "
    "(for example fix/GNB-42-sql-injection) and open a PR with `gh pr create --base main`. "
    "Do not retry with a different command, flag, or remote to work around this policy; "
    "tell the user the push was blocked and why."
)


def block(reason):
    sys.stderr.write(f"BLOCKED: {reason}\n{POLICY_FOOTER}\n")
    sys.exit(2)


def git(cwd, *args):
    try:
        out = subprocess.run(["git", "-C", cwd, *args], capture_output=True, text=True, timeout=5)
    except (OSError, subprocess.SubprocessError):
        return None
    return out.stdout.strip() if out.returncode == 0 else None


def short_ref(ref):
    ref = ref.lstrip("+")
    for prefix in ("refs/heads/", "heads/"):
        if ref.startswith(prefix):
            return ref[len(prefix):]
    return ref


def current_branch(cwd):
    return git(cwd, "symbolic-ref", "--quiet", "--short", "HEAD")


def tokenize(command):
    lexer = shlex.shlex(command.replace("\n", " ; "), posix=True, punctuation_chars=";&|()")
    lexer.whitespace_split = True
    return list(lexer)


def split_segments(tokens):
    segment = []
    for tok in tokens:
        if tok in SEPARATORS or set(tok) <= set(";&|()"):
            if segment:
                yield segment
            segment = []
        else:
            segment.append(tok)
    if segment:
        yield segment


def strip_prefixes(seg):
    while seg:
        head = os.path.basename(seg[0])
        if re.match(r"^[A-Za-z_][A-Za-z0-9_]*=", seg[0]):
            seg = seg[1:]
        elif head in PREFIX_COMMANDS:
            seg = seg[1:]
            while seg and seg[0].startswith("-"):
                seg = seg[1:]
        else:
            break
    return seg


def check_git_push(args, cwd):
    """args are the tokens after `push`."""
    positional, i = [], 0
    takes_value = {"--repo", "-o", "--push-option", "--receive-pack", "--exec"}
    while i < len(args):
        a = args[i]
        if a in ("--all", "--mirror", "--branches"):
            block(f"`git push {a}` would push protected branches ({', '.join(sorted(PROTECTED_BRANCHES))}).")
        if a in takes_value:
            i += 2
            continue
        if a.startswith("-"):
            i += 1
            continue
        positional.append(a)
        i += 1

    refspecs = positional[1:]
    branch = current_branch(cwd)
    if refspecs:
        for spec in refspecs:
            src, _, dst = spec.partition(":")
            target = dst if ":" in spec else src
            target = short_ref(target)
            if target in ("HEAD", "@"):
                target = branch or target
            if target in PROTECTED_BRANCHES:
                block(f"`git push` targets protected branch '{target}'.")
        return

    push_target = git(cwd, "rev-parse", "--abbrev-ref", "--symbolic-full-name", "@{push}")
    if push_target and push_target.split("/", 1)[-1] in PROTECTED_BRANCHES:
        block(f"`git push` from branch '{branch}' would update protected branch '{push_target}'.")
    if branch in PROTECTED_BRANCHES:
        block(f"`git push` was run while on protected branch '{branch}'.")


def check_segment(seg, cwd, depth):
    seg = strip_prefixes(seg)
    if not seg:
        return cwd
    exe = os.path.basename(seg[0])

    if exe == "cd" and len(seg) > 1:
        return os.path.normpath(os.path.join(cwd, os.path.expanduser(seg[1])))

    if exe in SHELL_WRAPPERS and "-c" in seg:
        idx = seg.index("-c")
        if idx + 1 < len(seg):
            check_command(seg[idx + 1], cwd, depth + 1)
        return cwd

    if exe == "eval":
        check_command(" ".join(seg[1:]), cwd, depth + 1)
        return cwd

    if exe == "git":
        i, git_cwd = 1, cwd
        while i < len(seg) and seg[i].startswith("-"):
            if seg[i] == "-C" and i + 1 < len(seg):
                git_cwd = os.path.normpath(os.path.join(git_cwd, os.path.expanduser(seg[i + 1])))
                i += 2
            elif seg[i] in ("-c", "--git-dir", "--work-tree", "--namespace") and i + 1 < len(seg):
                i += 2
            else:
                i += 1
        if i < len(seg) and seg[i] == "push":
            check_git_push(seg[i + 1:], git_cwd)
        return cwd

    if exe == "gh" and len(seg) > 2:
        if seg[1] == "pr" and seg[2] == "merge":
            block("Merging pull requests is reserved for human reviewers. Leave the PR open for review.")
        if seg[1] == "api":
            joined = " ".join(seg[2:])
            method = next((seg[j + 1] for j, t in enumerate(seg) if t in ("-X", "--method") and j + 1 < len(seg)), "GET")
            writes = method.upper() != "GET" or re.search(r"(^|\s)(-f|-F|--field|--raw-field|--input)\b", joined)
            if writes and re.search(r"(git/refs/heads/(main|master)|/merges\b|/pulls/\d+/merge|branches/(main|master)/protection)", joined):
                block("Writing to protected branches or branch protection through the GitHub API is not allowed.")
    return cwd


def check_command(command, cwd, depth=0):
    if depth > 3:
        return
    try:
        tokens = tokenize(command)
    except ValueError:
        if re.search(r"\bgit\b.*\bpush\b", command) and re.search(r"(?<![\w./-])(\+?(refs/heads/)?(main|master))(?![\w./-])", command):
            block("Unparseable `git push` command that appears to target a protected branch.")
        return
    for seg in split_segments(tokens):
        cwd = check_segment(seg, cwd, depth)


def main():
    try:
        payload = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        return
    tool = payload.get("tool_name", "")
    tool_input = payload.get("tool_input") or {}
    cwd = payload.get("cwd") or os.getcwd()

    if tool in ("Execute", "Bash"):
        check_command(tool_input.get("command", ""), cwd)
    elif tool in ("Edit", "Create", "Write", "MultiEdit"):
        if POLICY_FILES.search(tool_input.get("file_path", "")):
            block("Factory policy files (.factory/hooks*, .factory/settings*.json) are managed by AppSec and cannot be edited by an agent.")
    elif tool == "ApplyPatch":
        patch = json.dumps(tool_input)
        if POLICY_FILES.search(patch):
            block("Factory policy files (.factory/hooks*, .factory/settings*.json) are managed by AppSec and cannot be edited by an agent.")


if __name__ == "__main__":
    main()
