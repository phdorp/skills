# tally

Counts word frequencies in a text file.

```sh
python3 -m tally notes.txt
```

Prints one `word count` line per word, most frequent first, ties in alphabetical order.
`python3 -m tally --min 3 notes.txt` prints only words counted at least 3 times.
Run the tests with `python3 -m unittest`.
