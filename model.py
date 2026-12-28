"""Second Chance: does the party in the White House keep it, and by how much?

Three questions say who wins. They are asked in order, and the first one that settles it decides. Nothing is added up.

1. Did the president's own party try to replace him? He was denied the nomination, quit under pressure from the party, or
   got under two-thirds of the delegates. If so, the party loses.
2. Is he on the ballot? This only picks the last question.
3. If he is: is output per person more than 2% higher than in the midterm year? If so, he stays. If not, he loses.
   If he is not: did his party lose 10 or more House seats in the midterm? If so, it loses. If not, it stays.

A formula says how close it should be. It reads the same things, but there the size counts, and the chances come from it:

   share of the vote = start + (growth x credit) x what a point is worth - (House seats lost) x what a seat costs

The credit is 1 for a president who runs again, a half for a new nominee and 0 if the party tried to replace its president. Seats
count against a new nominee only.

    python model.py      prints the record, the tests and the reading for the coming election
"""
import csv, math, os
from itertools import combinations

HERE = os.path.dirname(os.path.abspath(__file__))
RICHER, SEATS = 2.0, 10
REPLACED, RICH, FLAT, BEATEN, FINE = 'replaced', 'rich', 'flat', 'beaten', 'fine'     # the five places an election can land
KEEPS = {REPLACED: False, RICH: True, FLAT: False, BEATEN: False, FINE: True}
NEXT = {'year': 2028, 'party': 'R', 'president': 'Donald Trump', 'president_ran': 0, 'replaced': '', 'house_before': 220, 'house_after': 175, 'growth': None}
READ = '2026-12-28'                                   # the day NEXT and its line in data/expected.csv were last filled in
START = 1992                                          # the first election with enough new nominees before it to fit the formula on them alone


def elections(path=os.path.join(HERE, 'data', 'elections.csv')):
    out = []
    for r in csv.DictReader(open(path, encoding='utf-8')):
        for k in ('year', 'president_ran', 'house_before', 'house_after', 'kept_white_house'): r[k] = int(r[k])
        for k in ('growth', 'popular_vote_margin', 'vote', 'decided_share'): r[k] = float(r[k])
        out.append(r)
    return out


def forecasts(path=os.path.join(HERE, 'data', 'expected.csv')):
    """{election: growth per person from the midterm year to the election year, as far as it can be known}. The file has output per person by the
    quarter, from the midterm year's first to the last one out. From there it grows at the rate economists gave for the coming year, less
    the growth of the population. A past election has the figures of the December after its midterm: three quarters."""
    out = {}
    for r in csv.DictReader(open(path, encoding='utf-8')):
        q = [float(v) for v in r['output'].split()]; up = (1 + (float(r['survey']) - float(r['population'])) / 100) ** .25
        while len(q) < 12: q.append(q[-1] * up)
        out[int(r['year'])] = 100 * (sum(q[8:12]) / sum(q[:4]) - 1)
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


# ---------------------------------------------------------------------------------------------------------------- the vote
def credit(r):
    """How much of the growth the nominee gets credit for."""
    return 0.0 if r['replaced'] else 1.0 if r['president_ran'] else 0.5


def blame(r):
    """The House seats that count against the nominee."""
    return 0 if r['replaced'] or r['president_ran'] else max(0, -seats(r))


def solve(A, b):
    """x, where A x = b."""
    n = len(b); M = [list(map(float, row)) + [float(v)] for row, v in zip(A, b)]
    for i in range(n):
        k = max(range(i, n), key=lambda k: abs(M[k][i])); M[i], M[k] = M[k], M[i]
        if abs(M[i][i]) < 1e-9: raise ValueError('too few elections to tell the parts of the formula apart')
        for k in range(n):
            if k != i: f = M[k][i] / M[i][i]; M[k] = [u - f * v for u, v in zip(M[k], M[i])]
    return [M[i][n] / M[i][i] for i in range(n)]


def parts(r, growth=None):
    return [1.0, credit(r) * (r['growth'] if growth is None else growth), -blame(r)]


def fit(rows):
    """Least squares: [the share a party in the White House starts from, what a point of credited growth adds, what a lost seat costs]."""
    X = [parts(r) for r in rows]; y = [r['vote'] for r in rows]; n = range(len(X[0]))
    return solve([[sum(x[i] * x[j] for x in X) for j in n] for i in n], [sum(x[i] * v for x, v in zip(X, y)) for i in n])


def share(b, r, growth=None):
    """The estimate: what the party in the White House gets of the votes cast for the two big parties, in per cent."""
    return sum(p * q for p, q in zip(b, parts(r, growth)))


def left_out(rows, growth=None):
    """{year: its estimate from the formula fitted to all the others}. `growth` is {year: growth to use}, and only those years are estimated."""
    return {r['year']: share(fit([x for x in rows if x is not r]), r, growth and growth[r['year']]) for r in rows if growth is None or r['year'] in growth}


def off(rows, guess):
    """How far the results landed from the estimates, in points: one number for each election there is an estimate for."""
    return [r['vote'] - guess[r['year']] for r in rows if r['year'] in guess]


average = lambda v: sum(map(abs, v)) / len(v)
spread = lambda v: math.sqrt(sum(x * x for x in v) / len(v))
tilt = lambda r: r['decided_share'] - r['vote']                 # how much better the party in power did in the state that decided the election than in the country
bell = lambda z: (1 + math.erf(z / math.sqrt(2))) / 2


def chances(guess, miss, gap):
    """(chance to win the popular vote, chance to win the White House) for a party that is expected to get `guess` per cent, when such
    estimates miss by `miss` and the state that decides the election lies `gap` from the country."""
    return bell((guess - 50) / miss), bell((guess - 50) / math.hypot(miss, gap))


def coming(rows, lost=None, growth=None):
    """The coming election: the estimate for the party in the White House, what it is made of, how far such estimates have been off when made this early, and
    the chances. `lost` and `growth` try another midterm or another economy."""
    f = forecasts(); b = fit(rows); r = NEXT if lost is None else dict(NEXT, house_after=NEXT['house_before'] - lost); g = f[r['year']] if growth is None else growth; x = parts(r, g)
    miss, gap = spread(off(rows, left_out(rows, {y: v for y, v in f.items() if y != NEXT['year']}))), spread([tilt(e) for e in rows]); guess = share(b, r, g); vote, house = chances(guess, miss, gap)
    return {'share': guess, 'start': b[0], 'grown': b[1] * x[1], 'seats': b[2] * x[2], 'growth': g, 'miss': miss, 'gap': gap, 'vote': vote, 'house': house, 'fit': b}


def then(rows, r):
    """A past election as it would have looked right before the vote, with everything taken from the elections before it."""
    old = [x for x in rows if x['year'] < r['year']]; guess = share(fit(old), r); vote, house = chances(guess, spread(off(old, left_out(old))), spread([tilt(x) for x in old]))
    return {'share': guess, 'vote': vote, 'house': house}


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
    c = coming(E); L = left_out(E); early = left_out(E, {y: v for y, v in forecasts().items() if y != NEXT['year']}); b = c['fit']; past = {r['year']: then(E, r) for r in E if r['year'] >= START}
    print(f"Vote = {b[0]:.2f} + {b[1]:.3f} x growth x credit - {b[2]:.4f} x seats lost")
    print(f"Off by {average(off(E, L)):.2f} on average with each election left out, {average(off(E, early)):.2f} two years before ({len(early)} elections), {average(off(E, {y: v['share'] for y, v in past.items()})):.2f} from only the elections before (since {START})")
    print(f"{NEXT['year']}: {lands(NEXT)}, growth {c['growth']:.2f}%, party in power {c['share']:.2f}% of the vote; wins the vote {c['vote']:.1%}, keeps the White House {c['house']:.1%} (miss {c['miss']:.2f}, gap {c['gap']:.2f})")
    for n in (0, 11, 20, 45, 63): d = coming(E, lost=n); print(f"  had it lost {n:2d} seats: {d['share']:.1f}%, vote {d['vote']:.0%}, White House {d['house']:.0%}")
    for y, v in past.items(): print(f"  {y} from only the elections before: {v['share']:.1f}%, vote {v['vote']:.0%}, White House {v['house']:.0%}")
