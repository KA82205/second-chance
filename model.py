"""Second Chance: who keeps the White House, from three questions about the party in power.

1. Did the president's own party turn on him? He was denied the nomination, quit under pressure from the party, or was
   renominated with under two-thirds of the delegates. If so, the party loses.
2. If he is on the ballot: is the country more than 2% richer per person than in the midterm year? If so, he stays.
3. If he is not: did his party lose 10 or more House seats in the midterm? If so, the party loses.

    python model.py      prints the record and the reading for the coming election
"""
import csv, os

HERE = os.path.dirname(os.path.abspath(__file__))
RICHER, SEATS = 2.0, 10
TURNED, RICH, FLAT, BEATEN, FINE = 'turned', 'rich', 'flat', 'beaten', 'fine'     # the five places an election can land
KEEPS = {TURNED: False, RICH: True, FLAT: False, BEATEN: False, FINE: True}
NEXT = {'year': 2028, 'party': 'R', 'president_ran': 0, 'party_turned': '', 'house_before': 220, 'house_after': 175, 'growth': None}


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
    if r['party_turned']: return TURNED
    if r['president_ran']: return RICH if r['growth'] > richer else FLAT
    return BEATEN if seats(r) <= -line else FINE


def right(r, **lines):
    """Did the rule call the White House winner?"""
    return KEEPS[lands(r, **lines)] == bool(r['kept_white_house'])


def right_vote(r, **lines):
    """Did it call the popular vote?"""
    return KEEPS[lands(r, **lines)] == (r['popular_vote_margin'] > 0)


def record(rows, since=0, until=9999, check=right, **lines):
    use = [r for r in rows if since <= r['year'] <= until]
    return sum(check(r, **lines) for r in use), len(use)


def alike(rows, r):
    """Past elections that landed in the same place as `r`."""
    return [x for x in rows if lands(x) == lands(r)]


def chance(rows, r):
    """Chance the party in power loses the White House: how often it did in the same place, with one win and one loss added,
    so that a few elections cannot make it look certain."""
    a = alike(rows, r); lost = sum(not x['kept_white_house'] for x in a)
    return (lost + 1) / (len(a) + 2)


def strict(rows, since=1952, check=right):
    """Every election since `since` called with both lines set by the elections before it alone. Returns the years missed."""
    def middle(grid, score):
        s = [score(g) for g in grid]; best = [g for g, v in zip(grid, s) if v == max(s)]; n = len(best)
        return best[n // 2] if n % 2 else (best[n // 2 - 1] + best[n // 2]) / 2
    missed = []
    for i, r in enumerate(rows):
        if r['year'] < since: continue
        past = [x for x in rows[:i] if not x['party_turned']]; ran = [x for x in past if x['president_ran']]; new = [x for x in past if not x['president_ran']]
        richer = middle([k / 4 for k in range(-4, 33)], lambda g: sum(check(x, richer=g) for x in ran)); line = middle(list(range(1, 61)), lambda s: sum(check(x, line=s) for x in new))
        if not check(r, richer=richer, line=line): missed.append(r['year'])
    return missed


if __name__ == '__main__':
    E = elections()
    print('White House since 1952: %d of %d' % record(E, 1952), '| before: %d of %d' % record(E, until=1951), '| all: %d of %d' % record(E))
    print('Popular vote since 1952: %d of %d' % record(E, 1952, check=right_vote), '| all: %d of %d' % record(E, check=right_vote))
    print('Missed:', [r['year'] for r in E if not right(r)])
    for p in KEEPS: a = [x for x in E if lands(x) == p]; print(f'  {p:7s} {len(a):2d} elections, kept the White House {sum(x["kept_white_house"] for x in a)}')
    print('Stricter test, missed:', strict(E), '| popular vote:', strict(E, check=right_vote))
    print(NEXT['year'], lands(NEXT), 'party in power loses: %.0f%%' % (100 * chance(E, NEXT)))
