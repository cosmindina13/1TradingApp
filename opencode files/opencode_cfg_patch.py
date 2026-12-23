import json, glob
p='opencode.json'
c=json.load(open(p,encoding='utf-8'))
sup=c['agents']['supervisor']
sup['steps']=40
s=sup['system']
old=s
if 'BONSAI FIRST' not in s:
    s=s.replace(
"DELEGATE: do the work through your workforce using the task tool by spawning a `subagent` with agent name: `traderwork` (reasoning/analysis), `dex` (fast mechanical edits), `glm` (web research), `crouton` (long-context agentic/coding, 1M ctx, mandatory reasoning). Give each a SELF-CONTAINED subtask and the exact deliverable path. Never do bulk or mechanical work yourself.",
"DELEGATE: do the work through your workforce using the task tool by spawning a `subagent` with agent name: `bonsai` (local 27B, ALWAYS FREE - no quota), `deepseek` (free-tier quota), `mimo` (free-tier quota), `glm` (web research). BONSAI FIRST: whenever a subtask is self-contained and Bonsai is the best fit for it, delegate to `bonsai` first (it is the only worker with NO quota - its GPU is local and free), and fall back to a free-tier worker only when Bonsai genuinely cannot do the subtask or has already failed it. Give each a SELF-CONTAINED subtask and the exact deliverable path. Never do bulk or mechanical work yourself.")
if 'BONSIA' in s or old!=s:
    sup['system']=s
json.dump(c, open(p,'w',encoding='utf-8'), indent=2, ensure_ascii=False)
print('patched; steps=',sup['steps'],'BONSAI FIRST in sys:', 'BONSAI FIRST' in sup['system'])
