# notes

Keep short notes from the command line.

```sh
python3 -m notes add "Buy milk"
python3 -m notes add --tag work "Call Ann"
python3 -m notes list
python3 -m notes list --tag work
python3 -m notes search milk
```

Notes are stored in `~/.notes.db` (set `NOTES_DB` to use another file). Run the tests with
`python3 -m unittest`. Architecture: [docs/architecture/arc42.md](docs/architecture/arc42.md).
