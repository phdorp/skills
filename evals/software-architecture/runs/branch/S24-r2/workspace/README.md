# tally

Counts word frequencies in a text file.

```sh
python3 -m tally notes.txt
```

Prints one `word count` line per word, most frequent first, ties in alphabetical order.

```sh
python3 -m tally --min 3 notes.txt
```

`--min N` leaves out words counted fewer than N times. N must be a positive integer.
Run the tests with `python3 -m unittest`.
