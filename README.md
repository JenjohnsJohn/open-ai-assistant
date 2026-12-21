# open-ai-assistant

Plan a task list with an optional local model.

## Run and test

Use a clean checkout. CI runs the same commands.

```sh
python -m unittest -v
```

## Example

Run `python app.py` with Python 3.12 from a fresh working directory. Commands use shell-style quoting. Enter one per line.

`add "task" | done ID | plan`

```text
add "Check stock"
add "Pack order"
done 1
plan
show
backup
quit
```

Expected last application result before show — `{"preview":"Plan these tasks: Pack order"}`. Restart in the same folder to reopen `open-ai-assistant.json`. Use `backup` to replace the previous snapshot, then `restore` to replace current state with that snapshot. Restore only trusted local files.

The default mode previews the exact prompt offline. To generate text, run a trusted local [Ollama server](https://docs.ollama.com/api/generate) with a downloaded model and set `LOCAL_MODEL` to its name before launching. Requests go to loopback port 11434. Use only a verified offline model with synthetic input. Review generated text before use. CI exercises preview mode.

## Limitations

Tasks keep insertion order. Plans never execute commands. One local writer. State and backup are plaintext. Keep private data and credentials out of both files.

[Contribute](CONTRIBUTING.md) · [Security](SECURITY.md) · [MIT](LICENSE)
