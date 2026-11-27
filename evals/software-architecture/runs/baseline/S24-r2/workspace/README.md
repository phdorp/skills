# tally

Counts word frequencies in a text file.

```sh
python3 -m tally notes.txt
```

Prints one `word count` line per word, most frequent first, ties in alphabetical order.

Use `--min N` (a positive integer) to print only words counted at least N times:

```sh
python3 -m tally --min 3 notes.txt
```

Run the tests with `python3 -m unittest`.
