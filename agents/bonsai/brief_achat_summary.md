# Task: compress a long roleplay chat into a ~5-6k-token character summary

## Inputs (all in C:\Users\cosmin\Desktop\achat)
Four exports of the SAME chat exist there:
- `A Chat with Kitana_Mileena_Jade.json` — SillyTavern character+chat export (contains the full character card: description, personality, scenario). READ THIS for character definition.
- `MD A Chat with [Reverse Isekai Series]Three Colours(MK9 Chicks).md` — prose form of the chat (~27k tokens).
- `SIlly A Chat with [Reverse Isekai Series]Three Colours(MK9 Chicks).jsonl` — message-level chat log.
- `TXT A Chat with [Reverse Isekai Series]Three Colours(MK9 Chicks).txt` — plain-text chat.

The chat is a long narrative roleplay featuring Kitana, Mileena, and Jade. The full source is about 27k tokens.

## What to produce
Write ONE new file:

`C:/Users/cosmin/Desktop/achat/Bonsai summary.md`

Requirements:
1. Length: about 5,000–6,000 tokens (roughly 18,000–22,000 characters of prose). Aim near 5,500 tokens. Measure roughly: chars/4 is a reasonable token estimate — verify the file you wrote is in range using a shell command.
2. Spend MOST of the budget (~70-80%) on a reusable **character description and personality** section for the three women: appearance, voice/speech style, temperament, motivations, how each differs from the other two, and how they interact with the user ("young kk") and with each other. Draw this from the character card in the .json file and from observed behaviour in the chat.
3. Spend the remaining ~20-30% on a concise **chat summary / canonical events**: the setting, the opening situation, and the key events in order, so a model resuming from this summary knows what already happened.
4. Keep it usable as a SillyTavern character-card description: plain Markdown, no JSON wrappers, no meta-commentary about the task, no "here is your summary" preamble. Start directly with the character description.
5. Do NOT modify, delete, or overwrite any of the four input files. Create only `Bonsai summary.md`.

## Verify before reporting
- Run a shell command to report the new file's character count and estimated tokens (chars/4).
- Confirm it is between 5,000 and 6,000 estimated tokens; adjust if outside that range.
- Confirm all four input files still exist unchanged.

## Report back
Give the exact path of the file created, the measured char count and estimated token count, and the breakdown of how much of the file is character description vs chat summary.
