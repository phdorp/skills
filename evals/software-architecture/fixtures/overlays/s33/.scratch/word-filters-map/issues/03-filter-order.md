# Filter before or after counting?

Type: grilling
Status: resolved
Blocked by: 01

## Question

Do filters drop words before they are counted, or drop rows from the finished counts? Which
length limits are in?

## Answer

Before counting: a filtered word never reaches the counts, so the totals stay consistent. Length
limits are `--min-length N` and `--max-length N`, both inclusive.
