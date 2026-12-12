# Contributing to Agent OS

Start with a fork or a topic branch. Keep one change per pull request and explain what the user should observe. Do not include local settings, personal memory, credentials, model weights or source caches.

```bash
git switch -c docs/example
# Edit and review your files, then commit them before the snapshot test.
git diff --check
bash scripts/test-portable-install.sh
python3 -B 'Agent OS V2/scripts/check.py'
python3 -B -m unittest discover -s 'Agent OS V2/scripts' -q
```

The installation test uses `git archive HEAD` and a temporary home. It checks generated commands, not native client UIs. Report client version, OS and actual tools called when claiming live compatibility. For documentation changes, keep the six language guides consistent. For corpus additions, cite the original source and explain what the excerpt does and does not establish. See the [security policy](SECURITY.md) for private reports.
