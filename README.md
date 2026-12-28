# Second Chance

Who wins the White House in 2028, from three questions about the party in power.

**Site:** https://ka82205.github.io/second-chance/<br>
**Methodology:** https://ka82205.github.io/second-chance/methodology.html

A president who runs again can win people back after a bad midterm. The next nominee from his party usually can't. So the questions go in order, and one bad answer means the party in the White House loses. Nothing is added up.

1. **Did the president's own party try to replace him?** He was denied the nomination, quit under pressure from his party, or got under two-thirds of the delegates. If so, the party loses.
2. **Is he running again?** This only picks the last question.
3. **If he is: are people more than 2% richer than at the midterm?** That is real output per person. If so, he stays. If not, he loses.<br>
   **If he isn't: did his party lose 10 or more House seats in the midterm?** If so, the party loses. If not, it stays.

| Since 1952 | |
|---|---|
| White House | 18 of 19 (missed 2000) |
| Popular vote | 18 of 19 (missed 2016) |
| White House, each election called with the lines set by the other 18 | 16 of 19 |

The questions were picked in December 2026, when every one of these results was known. 2028 is the first real test.

## Files

| | |
|---|---|
| `model.py` | the questions, the record, the tests and the 2028 reading |
| `build.py` | fills in the two pages and writes them to `docs/` |
| `site.html`, `methodology.html`, `style.css` | the pages before the numbers go in, and the styles both use |
| `data/elections.csv` | the 19 elections: the president, the nominee, what his party did to him, House seats before and after the midterm, growth per person since the midterm (percent), the popular vote margin and the result |
| `docs/` | the site, and `docs/data.json`, the call and the chance the rule gives each past election from only the ones before it. The [Forecast Report Card](https://ka82205.github.io/forecast-report-card/) reads that file |
| `tests/` | `python -m unittest discover tests` |

After a change, run `python build.py`.

## Updates

The midterm is over, so the call doesn't move with the news. The methodology page shows growth since 2026 for the one case where it would matter, a sitting president on the ballot. It reads that from the quarterly file [Two Pillars](https://github.com/KA82205/two-pillars) keeps, each time it is opened.

If a sitting president does end up on the ballot, change `NEXT` in `model.py`, and `READ` to that day.

## Sources

They are listed on the methodology page. Fonts: Shrikhand and Jost, under the SIL Open Font License (`docs/fonts`).
