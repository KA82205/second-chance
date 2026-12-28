# Second Chance

Who wins the White House in 2028, and by how much.

**Site:** https://ka82205.github.io/second-chance/<br>
**Methodology:** https://ka82205.github.io/second-chance/methodology.html

A president who runs again can win people back after a bad midterm. The next nominee from his party usually can't. So the questions go in order, and one bad answer means the party in the White House loses. Nothing is added up.

1. **Did the president's own party try to replace him?** He was denied the nomination, quit under pressure from his party, or got under two-thirds of the delegates. If so, the party loses.
2. **Is he running again?** This only picks the last question.
3. **If he is: are people more than 2% richer than at the midterm?** That is real output per person. If so, he stays. If not, he loses.<br>
   **If he isn't: did his party lose 10 or more House seats in the midterm?** If so, the party loses. If not, it stays.

A formula says how close it should be, and the chances come from it. It reads the same things, but there the size counts:

    vote = 47.7 + 1.52 x growth x credit - 0.036 x House seats lost

That is the share of the two-party vote for the party in the White House. The credit is 1 for a president who runs again, a half for a new nominee and 0 if the party tried to replace its president. Seats count against a new nominee only.

| Since 1952 | |
|---|---|
| The questions, on the White House | 18 of 19 (missed 2000) |
| The same, with the lines set by the other 18 | 16 of 19 |
| The vote estimate, with each election worked out from the other 18 | 2.4 points off on average |
| The same two years ahead, with the growth economists expected (since 1972) | 2.7 points off on average |

The questions and the formula were picked in December 2026, when every one of these results was known. 2028 is the first real test.

## Files

| | |
|---|---|
| `model.py` | the questions, the vote formula, the chances, the tests and the 2028 reading |
| `build.py` | fills in the two pages and writes them to `docs/` |
| `site.html`, `methodology.html`, `style.css` | the pages before the numbers go in, and the styles both use |
| `data/elections.csv` | the 19 elections: the president, the nominee, what his party did to him, House seats before and after the midterm, growth per person since the midterm (percent), the popular vote margin, the party's share of the two-party vote in the country and in the state that decided the election, and the result |
| `data/expected.csv` | what could be expected of growth: output per person by the quarter, the growth economists forecast for the coming year and the growth of the population, in the December after each midterm |
| `docs/` | the site, and `docs/data.json`: the chances, the vote, and the same for past elections from only the ones before them. The [Forecast Report Card](https://ka82205.github.io/forecast-report-card/) reads that file |
| `tests/` | `python -m unittest discover tests` |

After a change, run `python build.py`.

## Updates

The midterm is over, so the call doesn't move with the news. The vote estimate moves with growth. When a new quarter is out, add its output per person to the end of the 2028 line in `data/expected.csv`, put in the newest survey and population growth, change `READ` in `model.py` to that day and run `python build.py`.

If a sitting president ends up on the ballot, change `NEXT` in `model.py`. The methodology page shows growth since 2026 for that case. It reads it from the quarterly file [Two Pillars](https://github.com/KA82205/two-pillars) keeps, each time it is opened.

## Sources

They are listed on the methodology page. Fonts: Shrikhand and Jost, under the SIL Open Font License (`docs/fonts`).
