# BRIEF R01b — map the four core trading dirs (read-only census)

You are reading FOUR directories and reporting ONE line per directory. You write NO file.
The driver writes the results. Follow every line of this brief exactly.

## Step 1 — read this file first, in full, no offset/limit
E:/1TradingApp/TradingTools v2/_plan/01_INVENTORY.md

## Step 2 — run this EXACT command four times downstream, once per directory
Replace <DIR> with each path from the list below. The command never changes otherwise:

bash -c 'P="<DIR>"; echo "FILES=$(find "$P" -type f | wc -l)"; echo "MD=$(find "$P" -type f -name "*.md" | wc -l)"; echo "TOP=$(find "$P" -maxdepth 1 -type d | wc -l)"'

Directories, in this order:
1. E:/1TradingApp/TradingTools/miniend/TradingWorkflow
2. E:/1TradingApp/TradingTools/miniend/scripts/testing_trading-11_24
3. E:/1TradingApp/TradingTools/miniend/scripts/testing_trading-11_25
4. E:/1TradingApp/TradingTools/docs

After EACH command, reply with exactly one line, nothing else for that dir:

RESULT path=<DIR> FILES=<n> MD=<n> TOP=<n>

Transcribe the numbers the command printed. Never count from a directory listing.
If a command prints nothing, reply: RESULT path=<DIR> ERROR=no output

## Step 3 — one last command, run once
bash -c 'ls "E:/1TradingApp/TradingTools/miniend/TradingWorkflow" | head -40 | tr "\n" "|"'

Then reply with this plain ASCII line only: the word SAMPLE, a space, then the command output.

Then say DONE.

## HARD RULES
- Run ONLY the commands written above. No other terminal command, ever.
- Do NOT create, write, edit, move, copy or delete any file. You are strictly read-only.
- Do NOT read any file other than 01_INVENTORY.md. Do not open the .md files you are counting.
- Do NOT run find or grep on any path other than the four listed above.
- Do NOT plan, explain, or summarise before your tool calls. Step 1 read is your first tool call.
- Maximum 6 commands total. Then stop.
- Never say a directory "does not exist". Use ERROR= only when a command actually printed an error.
