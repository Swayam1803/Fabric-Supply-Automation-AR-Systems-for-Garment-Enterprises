import json
import pathlib

skill_path = pathlib.Path(__file__).resolve().parents[1] / "skills" / "ponytail" / "SKILL.md"
content = skill_path.read_text(encoding="utf-8")

context = (
    "Ponytail skill is ACTIVE for this entire session (auto-loaded via SessionStart "
    "hook, not manual /ponytail invocation or trigger words). Follow its rules on "
    "every task without being asked. Full ruleset below:\n\n" + content
)

print(json.dumps({
    "hookSpecificOutput": {
        "hookEventName": "SessionStart",
        "additionalContext": context,
    }
}))
