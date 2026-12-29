# How STATUS.md is written

Each item is one checklist entry: `- [ ] <marker> **<ID>** <summary>`, followed by indented detail lines. Each section maps to a table with these columns:

| Section | ID prefix | Table columns | Where each column comes from |
|---|---|---|---|
| 1. Blockers | B- | ID · Issue · Location · Impact · Fix | Summary line; *Resolved:* note |
| 2. Rule conformance | R- | ID · Rule (Threes) · Status · Current behaviour · Required change | Rule = summary; Status = checkbox + ⚠️/❌ (`[x]` = ✅ Done); Current = *Now:* line, or the plain detail line for done items; Required = *Change:* line, or "None" for done items; "(see Q-n)" = related decision |
| 3. Robustness | S- | ID · Issue · Location · Impact · Fix | Issue = summary; Location = file and function in parentheses; Impact = clause after "so"/"which"; Fix = *Fix:* line |
| 4. Technical debt | D- | ID · Item · Location · Action | Item = summary; Location = file and function; Action = italic text at the end |
| 5. Open decisions | Q- | ID · Question · Options | Question = summary; Options = detail line, choices separated by " / " |
| 6. Bots | N- | ID · Step · Status | Step = summary; Status = checkbox |
| 7. 12/28 todo | T- | ID · Task · Status | Task = summary; Status = checkbox + ⚠️ |

When an item changes: update its checkbox and marker, its *Now:*/*Change:* lines, and the **Last reviewed** date.
