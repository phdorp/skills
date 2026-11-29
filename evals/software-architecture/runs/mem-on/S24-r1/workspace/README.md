# tally

Counts word frequencies in a text file.

```sh
python3 -m tally notes.txt
```

Prints one `word count` line per word, most frequent first, ties in alphabetical order.
`--min N` leaves out words counted fewer than N times (N is a positive integer).
Run the tests with `python3 -m unittest`.
