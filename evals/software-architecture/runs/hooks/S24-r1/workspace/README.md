# tally

Counts word frequencies in a text file.

```sh
python3 -m tally notes.txt
```

Prints one `word count` line per word, most frequent first, ties in alphabetical order.
Run the tests with `python3 -m unittest`.

Leave out words counted fewer than N times (N a positive integer):

```sh
python3 -m tally --min 2 notes.txt
```
