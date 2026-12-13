# x-ops-toolkit

Small, dependency-free Python tools for operating an X (Twitter) account
with an AI agent, without the official API.

## Tools

### fx.py — read-only X stats via FxTwitter

Uses the public `api.fxtwitter.com` endpoints. No login, no writes.

```bash
python3 fx.py user <screen_name>     # followers / following / posts / likes snapshot
python3 fx.py tweet <url-or-id>      # views / likes / reposts / replies / bookmarks
python3 fx.py snap <screen_name>     # append a dated snapshot to fx-snapshots.jsonl
```

Notes: figures come from a third-party public API and can differ from the
X UI by a few counts; verify important numbers on the page itself. The
account endpoint occasionally returns a false 404, so requests retry 3x.

### x_lint.py — pre-post checks for agent-written posts

Executable versions of the rules an agent would otherwise carry as prose:

- weighted length (CJK counts 2, URLs count 23, self-count cap 265)
- short-reply length window (6-20 units), at most 1 emoji per reply
- round-level distribution: question endings, emoji spread, length spread,
  no round-minute posting times, 8-15 minute gaps, night curfew
- fact fidelity: numbers in a draft must exist in the source fact pack
- append-only ledger guard (catches accidental overwrite writes)

```bash
echo '{"posts": ["..."]}' | python3 x_lint.py   # exit 1 on violations
```

## License

MIT
