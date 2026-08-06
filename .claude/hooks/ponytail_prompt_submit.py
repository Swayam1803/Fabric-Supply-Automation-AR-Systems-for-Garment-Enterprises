import json

reminder = (
    "[ponytail: active] Enforce the lazy-dev ladder on this task -- YAGNI, reuse "
    "existing code, stdlib, native platform features, existing deps, one-liner, "
    "then minimal new code, in that order. No unrequested abstractions. Shortest "
    "working diff. Root-cause fixes over symptom patches. Full rules: "
    ".claude/skills/ponytail/SKILL.md"
)

print(json.dumps({
    "hookSpecificOutput": {
        "hookEventName": "UserPromptSubmit",
        "additionalContext": reminder,
    }
}))
