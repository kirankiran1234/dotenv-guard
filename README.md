# dotenv-guard

Scan a project for secrets that should never hit git: API keys, tokens, private keys. Runs on **your files only**. Prints a path and a reason. Exit code 1 if it finds something.

```bash
python guard.py .
python guard.py . --strict
```

## Why it exists

One leaked `.env` on GitHub is a weekend of rotating keys. This is a 2-second check before `git push`.

## What it flags

- `.env` files that are not ignored
- AWS-ish keys, GitHub tokens, Slack tokens, generic `SECRET=` assignments
- PEM private key headers

It does **not** connect to the network. It does **not** send your files anywhere.

## Install

Python 3.8+. No packages.

Add to a pre-push hook:

```bash
python guard.py . || exit 1
```

Built by [LMG Studio](https://github.com/kirankiran1234).
