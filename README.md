# Second Chance

Who wins the White House in 2028, from three questions about the party in power.

**Site:** https://ka82205.github.io/second-chance/<br>
**Methodology:** https://ka82205.github.io/second-chance/methodology.html

A president can recover from a bad midterm. The next nominee from his party usually can't. So the two kinds of election run on different rules:

1. **Did the president's own party turn on him?** He was denied the nomination, quit under pressure from his party, or was renominated with under two-thirds of the delegates. If so, the party loses.
2. **If he is on the ballot, is the country more than 2% richer per person than in the midterm year?** If so, he stays. If not, he loses.
3. **If he isn't, did his party lose 10 or more House seats in the midterm?** If so, the party loses. If not, it stays.

| | White House | Popular vote |
|---|---|---|
| Since 1952 | 18 of 19 (missed 2000) | 18 of 19 (missed 2016) |
| Since 1836 | 40 of 46 | 40 of 46 |
| Since 1952, with the lines set only by earlier elections | 16 of 19 | 17 of 19 |

The questions were picked in December 2026, when every one of these results was known. 2028 is the first real test.

## Files

| | |
|---|---|
| `model.py` | the three questions, the record, the harder test and the 2028 reading |
| `build.py` | fills in the two pages and writes them to `docs/` |
| `site.html`, `methodology.html`, `style.css` | the pages before the numbers go in, and the styles both use |
| `data/elections.csv` | all 46 elections: who ran, what the party did to its president, House seats before and after the midterm, growth per person since the midterm (percent), the popular vote margin and the result |
| `docs/` | the site, and `docs/data.json`, the current reading |
| `tests/` | `python -m unittest discover tests` |

After a change, run `python build.py`.

## Updates

The midterm is over, so the call doesn't move with the news. The page shows growth since 2026 for the one case where it would matter, a sitting president on the ballot. It reads that from the quarterly file [Two Pillars](https://github.com/KA82205/two-pillars) keeps, each time it is opened.

If a sitting president does end up on the ballot, change `NEXT` in `model.py`.

## Sources

They are listed on the methodology page. Fonts: Shrikhand and Jost, under the SIL Open Font License (`docs/fonts`).
