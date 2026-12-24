# tally

Counts word frequencies in a text file.

```sh
python3 -m tally notes.txt
```

Prints one `word count` line per word, most frequent first, ties in alphabetical order.

Add `--min N` to print only the words counted at least N times (N is a positive integer):

```sh
python3 -m tally --min 2 notes.txt
```

Run the tests with `python3 -m unittest`.
