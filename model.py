"""Second Chance: does the party in the White House keep it?

The questions are asked in order, and the first one that settles it decides. Nothing is added up.

1. Did the president's own party try to replace him? He was denied the nomination, quit under pressure from the party, or
   got under two-thirds of the delegates. If so, the party loses.
2. Is he on the ballot? This only picks the last question.
3. If he is: is output per person more than 2% higher than in the midterm year? If so, he stays. If not, he loses.
   If he is not: did his party lose 10 or more House seats in the midterm? If so, it loses. If not, it stays.

    python model.py      prints the record, the tests and the reading for the coming election
"""
import csv, os
from itertools import combinations

HERE = os.path.dirname(os.path.abspath(__file__))
RICHER, SEATS = 2.0, 10
REPLACED, RICH, FLAT, BEATEN, FINE = 'replaced', 'rich', 'flat', 'beaten', 'fine'     # the five places an election can land
KEEPS = {REPLACED: False, RICH: True, FLAT: False, BEATEN: False, FINE: True}
NEXT = {'year': 2028, 'party': 'R', 'president': 'Donald Trump', 'president_ran': 0, 'replaced': '', 'house_before': 220, 'house_after': 175, 'growth': None}
READ = '2026-12-28'                                   # the day NEXT was last filled in


def elections(path=os.path.join(HERE, 'data', 'elections.csv')):
    out = []
    for r in csv.DictReader(open(path, encoding='utf-8')):
        for k in ('year', 'president_ran', 'house_before', 'house_after', 'kept_white_house'): r[k] = int(r[k])
        for k in ('growth', 'popular_vote_margin'): r[k] = float(r[k])
        out.append(r)
    return out


def seats(r):
    """House seats the party in power won (or lost, below zero) in the midterm."""
    return r['house_after'] - r['house_before']


def lands(r, richer=RICHER, line=SEATS):
    if r['replaced']: return REPLACED
    if r['president_ran']: return RICH if r['growth'] > richer else FLAT
    return BEATEN if seats(r) <= -line else FINE


def right(r, **lines):
    """Did the rule call the White House winner?"""
    return KEEPS[lands(r, **lines)] == bool(r['kept_white_house'])


def right_vote(r, **lines):
    """Did it call the popular vote?"""
    return KEEPS[lands(r, **lines)] == (r['popular_vote_margin'] > 0)


def record(rows, check=right, **lines):
    return sum(check(r, **lines) for r in rows), len(rows)


def alike(rows, r):
    """The elections in `rows` that landed in the same place as `r`."""
    return [x for x in rows if lands(x) == lands(r)]


def chance(rows, r):
    """Chance the party in power loses the White House: how often it did in the same place, with one win and one loss added,
    so that a few elections cannot make it look certain."""
    a = alike(rows, r); lost = sum(not x['kept_white_house'] for x in a)
    return (lost + 1) / (len(a) + 2)


def chance_then(rows, r):
    """The same chance for a past election, from only the elections before it."""
    return chance([x for x in rows if x['year'] < r['year']], r)


# ---------------------------------------------------------------------------------------------------------------- the tests
GROWTHS, LOSSES = [k / 10 for k in range(-30, 121)], list(range(1, 64))


def fitting(grid, score):
    """The lines that score best, lowest to highest."""
    s = [score(g) for g in grid]; return [g for g, v in zip(grid, s) if v == max(s)]


def same(rows, key, grid):
    """The lowest and highest line that give the same record as the one in use."""
    ok = [g for g in grid if record(rows, **{key: g}) == record(rows)]; return min(ok), max(ok)


def leave_one_out(rows):
    """Each election called with both lines set by the others alone, at the middle of the lines that fit those best. Returns the years missed."""
    middle = lambda b: (b[(len(b) - 1) // 2] + b[len(b) // 2]) / 2; missed = []
    for r in rows:
        rest = [x for x in rows if x is not r]
        lines = {'richer': middle(fitting(GROWTHS, lambda g: record(rest, richer=g))), 'line': middle(fitting(LOSSES, lambda s: record(rest, line=s)))}
        if not right(r, **lines): missed.append(r['year'])
    return missed


def luck(rows):
    """Every way of handing the same number of wins to the same elections, each with the lines that fit it best. Returns how many do as well as the
    real one, and how many there are."""
    ran = sorted((i for i, r in enumerate(rows) if not r['replaced'] and r['president_ran']), key=lambda i: rows[i]['growth'])
    new = sorted((i for i, r in enumerate(rows) if not r['replaced'] and not r['president_ran']), key=lambda i: seats(rows[i])); out = [i for i, r in enumerate(rows) if r['replaced']]
    best = lambda order, kept: max(sum((i in kept) == (k >= cut) for k, i in enumerate(order)) for cut in range(len(order) + 1))
    score = lambda kept: sum(i not in kept for i in out) + best(ran, kept) + best(new, kept)
    won = {i for i, r in enumerate(rows) if r['kept_white_house']}; bar = score(won); every = [score(set(c)) >= bar for c in combinations(range(len(rows)), len(won))]
    return sum(every), len(every)


if __name__ == '__main__':
    E = elections()
    print('White House: %d of %d' % record(E), '| popular vote: %d of %d' % record(E, right_vote), '| missed:', [r['year'] for r in E if not right(r)], [r['year'] for r in E if not right_vote(r)])
    for p in KEEPS: a = [x for x in E if lands(x) == p]; print(f'  {p:8s} {len(a):2d} elections, kept the White House {sum(x["kept_white_house"] for x in a)}')
    print('Same record with growth lines', same(E, 'richer', GROWTHS), 'and seat lines', same(E, 'line', LOSSES))
    print('Leaving one out, missed:', leave_one_out(E), '| as good by luck: %d of %d' % luck(E))
    print(NEXT['year'], lands(NEXT), 'party in power loses: %.0f%%' % (100 * chance(E, NEXT)))
