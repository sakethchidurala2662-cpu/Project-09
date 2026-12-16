# Project-09

**9 to 99**

A small AI agent for a one-person reels and UGC-ad studio. Paste a client
enquiry; it writes a brief, saves the lead, drafts a short reel script and,
when you ask, a proposal. **You approve every save. It cannot send anything.**

This is the first agent in this repository.

## What it does

| Step | You get | Needs your approval |
| --- | --- | --- |
| Brief | Name, brand, need, budget, deadline (gaps marked "not provided") | No |
| Save lead | A row in `data/leads.csv` | Yes |
| Script | About 20 seconds: hook, problem, product, result, call to action | No |
| Proposal or script file | Markdown file in `data/drafts/` | Yes |

## Quick start

You need Python 3.9 or newer. There is nothing to `pip install`.

1. Create a free API key in [Google AI Studio](https://aistudio.google.com/apikey).
2. Set it in your terminal:

   ```bash
   export GEMINI_API_KEY="your-key"        # macOS, Linux, Codespaces
   $env:GEMINI_API_KEY="your-key"          # Windows PowerShell
   ```

3. Run:

   ```bash
   python agent.py
   ```

No computer handy? Open the repository in GitHub Codespaces from your browser
and run the same commands there.

## Example

This is a made-up enquiry. Model wording differs from run to run.

```text
you> Hi, I'm Asha from Demo Threads. Need 3 reels for a kurta launch by 5 Jan.
```

The agent shows the lead fields and asks `Save this? [y/N]`. Only `y` saves.

## Turn pasted chat into a Python script

With `GEMINI_API_KEY` set, run:

```bash
python chat_to_script.py
```

Paste the chat, enter a blank line, then type `END`. The tool previews the
generated Python source and saves it only after you answer `y`. Files go to
`generated_scripts/` by default; set `CHAT_SCRIPT_OUTPUT` to change that folder.

## Settings

| Variable | Default | Purpose |
| --- | --- | --- |
| `GEMINI_API_KEY` | none | Required |
| `GEMINI_MODEL` | `gemini-3.8-flash` | Use another model |
| `AGENT_DATA` | `data` | Where leads and drafts are stored |

## Safety and privacy

- Google may use free-tier content to improve its products. Leave phone
  numbers, emails, payment details and confidential material out of what you paste.
- `data/` and `.env` are git-ignored. This repository is public: never commit
  a key or real client details.
- Free-tier rate limits apply and can change.
- Check every script and proposal before a client sees it.

## Tests

```bash
python -m unittest -v
```

The tests run offline with a stand-in model.

## Next steps

- [ ] First live run with a real API key
- [ ] Per-brand notes (voice, offer, audience)
- [ ] Follow-up dates and reminders
- [ ] Telegram chat from a phone
