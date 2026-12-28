"""Fills site.html and methodology.html with the numbers from model.py and writes them to docs/.

    python build.py
"""
import csv, html, json, math, os
from statistics import NormalDist
import model as M

HERE = M.HERE
PARTY = {'D': 'Democrats', 'R': 'Republicans'}
OTHER = {'D': 'R', 'R': 'D'}
MISS = {2000: 'Al Gore won the popular vote but lost Florida, and the White House, by 537 votes'}
SHORT = {2000: 'Al Gore won the popular vote but lost Florida by 537 votes'}
FIRST = {1964}                                                  # Lyndon Johnson was the sitting president, but had not run for the job before
WORDS = 'none one two three four five six seven eight nine ten eleven twelve'.split()
COUNT = '''<!-- Visit counts (Umami: no cookies, nothing personal). Opening a page with ?nocount stops counting this browser's visits; ?count starts it again. -->
<script defer src="https://cloud.umami.is/script.js" data-website-id="4be075b2-958d-443d-b59a-8b27653af35e" data-domains="ka82205.github.io" data-do-not-track="true"></script>
<script>try { if (/[?&]nocount\\b/.test(location.search)) localStorage.setItem("umami.disabled", "1"); if (/[?&]count\\b/.test(location.search)) localStorage.removeItem("umami.disabled"); } catch (e) {}</script>'''
FOOTER = '''<footer><div class="in">
  <div class="sisters">
    <p><a href="https://ka82205.github.io/two-pillars/">Two Pillars</a>A united party and steady unemployment.</p>
    <p><a href="https://ka82205.github.io/the-margin/">The Margin</a>A forecast with chances for every state.</p>
    <p><a href="https://ka82205.github.io/tipping-point/">Tipping Point</a>Two published academic models, side by side.</p>
    <p><a href="https://ka82205.github.io/misery-and-momentum/">Misery and Momentum</a>The early primaries and the economy.</p>
  </div>
  <p class="links"><a class="coffee" href="https://buymeacoffee.com/ka82205" target="_blank" rel="noopener noreferrer"><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true"><path fill="currentColor" d="M5 9h11v4.5A5.5 5.5 0 0 1 10.5 19 5.5 5.5 0 0 1 5 13.5z"/><path d="M16 10.5h1.2a2.8 2.8 0 0 1 0 5.6h-1.8" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/><path d="M8.3 3.2c-.8 1 .8 1.6 0 2.8M12.3 3.2c-.8 1 .8 1.6 0 2.8" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>Buy me a coffee</a><a href="methodology.html">Methodology</a><span>Second Chance is an independent project.</span></p>
</div></footer>'''

whole = lambda p: math.floor(100 * p + 0.5)                     # a chance in whole per cent, a half going up
one = lambda v: math.floor(10 * v + 0.5 + 1e-9) / 10            # one decimal, a half going up
last = lambda r, who='president': r[who].split()[-1]
of = lambda t: f'{t[0]} of {t[1]}'


def names(a):
    a = [str(x) for x in a]; return a[0] if len(a) == 1 else ', '.join(a[:-1]) + ' and ' + a[-1]


# ------------------------------------------------------------------------------------------------------ the pinball table
# The five ways through it. Every ball goes up the lane and into the first question; the place where it lands decides the rest.
LANE = 'M540 806V300C540 122 452 78 330 78C292 78 290 94 290 112V190'
ON = LANE + 'V366C290 428 {0} 414 {0} 456V680'
WAYS = {M.REPLACED: LANE + 'C290 290 136 276 132 334C128 364 62 354 62 404V698C62 742 106 768 168 768',
        M.BEATEN: ON.format(192) + 'C192 720 168 724 168 768', M.FINE: ON.format(192) + 'C192 740 404 698 404 768',
        M.FLAT: ON.format(396) + 'C396 740 168 698 168 768', M.RICH: ON.format(396) + 'C396 720 404 724 404 768'}
ASKED = {M.REPLACED: (0,), M.BEATEN: (0, 1, 2), M.FINE: (0, 1, 2), M.RICH: (0, 1, 3), M.FLAT: (0, 1, 3)}          # the panels that light up
ICON = {'good': '<path d="M3 9.5 7 13.5 15 4.5"/>', 'bad': '<path d="M4 4l10 10M14 4 4 14"/>', 'next': '<path d="M3 9h11M9.5 4.5 14 9l-4.5 4.5"/>'}


def tag(kind, word):
    """An answer: good or bad for the party in the White House, or one that only picks the next question."""
    return f'<b class="tag {kind}"><svg viewBox="0 0 18 18" aria-hidden="true">{ICON[kind]}</svg>{word}</b>'


def richer(g, only=''):
    return f"{only if 0 <= g < M.RICHER else ''}{abs(g):.1f}% {'richer' if g >= 0 else 'poorer'}"


def moved(n):
    return f'lost {-n}' if n < 0 else f'won {n}' if n else 'held even'


def panels(r):
    """The four panels of the table for one election: replaced, running again, the midterm, the economy."""
    place, party, mid, now, n = M.lands(r), PARTY[r['party']], r['year'] - 2, r['year'] == M.NEXT['year'], M.seats(r)
    kept_him = 'He won almost every delegate.' if r['president_ran'] else f"Term limits {'end' if now else 'ended'} his run."
    q = lambda text, kind='', word='', note='': f'<p>{text}</p>' + (f'<p class="a">{tag(kind, word)}<span>{note}</span></p>' if kind else '')
    one = q(f'Did {party} try to replace {last(r)}?', *(('bad', 'Yes', r['replaced'] + '.') if place == M.REPLACED else ('good', 'No', kept_him)))
    two = q(f"{'Is' if now else 'Was'} he running{'' if r['year'] in FIRST else ' again'}?", *(() if place == M.REPLACED else ('next', 'Yes', 'so the economy decides') if r['president_ran'] else ('next', 'No', 'so the midterm decides')))
    three = q(f'Did they lose {M.SEATS} or more House seats in the {mid} midterm?', *({M.BEATEN: ('bad', 'Yes', f'They {moved(n)}'), M.FINE: ('good', 'No', f'They {moved(n)}')}.get(place, ())))
    four = q(f"{'Are' if now else 'Were'} people over {M.RICHER:g}% richer than at the {mid} midterm?", *({M.RICH: ('good', 'Yes', richer(r['growth'] or 0)), M.FLAT: ('bad', 'No', richer(r['growth'] or 0, 'only '))}.get(place, ())))
    return [one, two, three, four]


def tell(r):
    """One election in a sentence or two."""
    place, party, him, mid, n = M.lands(r), PARTY[r['party']], last(r), r['year'] - 2, M.seats(r); ran = place in (M.RICH, M.FLAT); keeps = M.KEEPS[place]
    if place == M.REPLACED: why = f"{party} tried to replace {him}. {r['replaced']}"
    elif ran: why = f"{him} ran{'' if r['year'] in FIRST else ' again'}, {'and' if keeps else 'but'} people were {richer(r['growth'], 'only ')} than at the {mid} midterm"
    else: why = f"{him} {"can't" if r['year'] == M.NEXT['year'] else "couldn't"} run again, " + (f'and {party} lost {-n} House seats in the {mid} midterm' if not keeps else f'but {party} {moved(n) if n >= 0 else f"lost only {-n}"} House seats in the {mid} midterm')
    say = f"{r['year']}: {why}, so the rule says {('he stays' if keeps else 'he loses') if ran else ('they stay' if keeps else 'they lose')}."
    if r['year'] == M.NEXT['year']: return say
    if not M.right(r): return f"{say} They didn't. {SHORT[r['year']]}."
    split = bool(r['kept_white_house']) != (r['popular_vote_margin'] > 0)
    return f"{say} {'He' if ran else 'They'} did" + (f", though {r['nominee']} won the popular vote." if split else '.')


def slots(r):
    """What the two pockets say: the loss on the left, the win on the right, and under the one it fell into, whether that happened."""
    party, end = PARTY[r['party']], M.KEEPS[M.lands(r)]; did = '' if r['year'] == M.NEXT['year'] else '<small>They did</small>' if M.right(r) else "<small>They didn't</small>"
    return [f"{party} lose the White House{'' if end else did}", f"{party} keep the White House{did if end else ''}"]


def sign(r):
    """What the table is judging, on the sign at the top of it."""
    return f"{r['year']}: Will {PARTY[r['party']]} keep the White House?"


def games(rows):
    return {'ways': WAYS, 'asked': ASKED, 'keeps': {k: int(v) for k, v in M.KEEPS.items()},
            'years': {r['year']: {'way': M.lands(r), 'top': sign(r), 'c': panels(r), 's': slots(r), 'told': tell(r)} for r in rows + [M.NEXT]}}


def table():
    """The table as the page opens: the coming election's ball in its pocket."""
    r = M.NEXT; place = M.lands(r); end = M.KEEPS[place]; asked = ASKED[place]
    p, s = panels(r), slots(r); cls = ('one', 'two', 'mid', 'eco')
    return {'tracks': ''.join(f'<path d="{d}"/>' for d in WAYS.values()), 'lit': WAYS[place], 'ball_at': '404 768' if end else '168 768', 'sign': sign(r), 'pocket_lose': '' if end else ' on', 'pocket_keep': ' on' if end else '',
            'panels': '\n      '.join(f'<div class="c {cls[i]}{" on" if i in asked else ""}">{p[i]}</div>' for i in range(4)),
            'slots': '\n      '.join(f'<p class="slot {c}{" on" if i == end else ""}">{s[i]}</p>' for i, c in enumerate(('lose', 'keep')))}


def balls(rows):
    return ''.join(f'<li><button type="button" class="ball{"" if M.right(r) else " miss"}" aria-pressed="false" data-y="{r["year"]}">{r["year"]}{"" if M.right(r) else "<span class=seen>, the one it got wrong</span>"}</button></li>' for r in rows)


# ------------------------------------------------------------------------------------------------------------ the popular vote
HIGH, LEFT = 400, 36                                            # the board: how tall it is, and the share of the vote at its left edge. A ball is 20 wide and stands for a point,
                                                                # with a little room at 50% for the line
Z = [NormalDist().inv_cdf((k + .5) / 100) for k in range(100)]  # a hundred equally likely misses, in typical misses


def hundred(c):
    """A hundred balls, each as likely as the next, piled up by the share of the vote they give the party in power."""
    tall, out = {}, ''
    for z in Z:
        k = max(0, min(27, math.floor(c['share'] + c['miss'] * z) - LEFT)); tall[k] = tall.get(k, 0) + 1
        out += f'<circle r="9.4" style="transform:translate({20 * k + (13 if k > 13 else 7)}px,{HIGH - 20 * tall[k] + 10}px)"/>'
    return out


def vote(rows):
    """The popular vote part of the main page."""
    c = M.coming(rows); us, them = M.NEXT['party'], OTHER[M.NEXT['party']]; mine = one(c['share']); ahead = them if mine < 50 else us; lead = {us: mine, them: one(100 - mine)}; down = -one(-c['seats']); up = one(mine - one(c['start']) - down)
    behind = sum(c['share'] + c['miss'] * z < 50 for z in Z); balls_ = {them: behind, us: 100 - behind}; keep = whole(c['house']); chance = {us: keep, them: 100 - keep}; top = chance[ahead]
    early = M.left_out(rows, {y: g for y, g in M.forecasts().items() if y != M.NEXT['year']}); lean = [M.tilt(r) * (1 if r['party'] == 'R' else -1) for r in rows]
    assert balls_[us] == whole(c['vote']), 'the balls and the chance to win the vote differ'
    return {'c': c, 'chance': chance, 'share': lead, 'vote_chance': balls_, 'early_n': len(early), 'page': {
        'pct': chance[them], 'side': ahead, 'ahead': PARTY[ahead], 'behind': PARTY[OTHER[ahead]], 'them': PARTY[them], 'other': 100 - top, 'top': top, 'reels': ''.join(f'<b>{x}</b>' for x in f'{top}%'), 'favored': 'favored' if top > 65 else 'slight favorites',
        'vote_ahead': f'{lead[ahead]:.1f}', 'vote_behind': f'{lead[OTHER[ahead]]:.1f}', 'vote_us': f'{mine:.1f}', 'vote_them': f'{lead[them]:.1f}', 'vote_d': balls_['D'], 'vote_r': balls_['R'], 'vote_top': balls_[ahead],
        'start': f"{c['start']:.1f}", 'grow': f"{c['growth']:.1f}", 'up': signed(up), 'down': signed(down), 'ten': f"{10 * c['fit'][2]:.1f}", 'worst': max(-M.seats(r) for r in rows), 'board_h': HIGH, 'hundred': hundred(c),
        'early': f'{M.average(M.off(rows, early)):.1f}', 'tilted': f'{M.average(lean):.1f}', 'tilt_r': sum(x > 0 for x in lean), 'tilt_d': sum(x < 0 for x in lean), 'loo_off': f'{M.average(M.off(rows, M.left_out(rows))):.1f}', 'rest': len(rows) - 1,
        'sum': json.dumps({'us': PARTY[us], 'start': round(c['start'], 9), 'point': round(c['fit'][1] * M.credit(M.NEXT), 9), 'seat': round(c['fit'][2], 9), 'growth': round(c['growth'], 9), 'miss': round(c['miss'], 9), 'gap': round(c['gap'], 9), 'line': M.SEATS, 'high': HIGH, 'z': [round(z, 7) for z in Z]}, separators=(',', ':'))}}


# ------------------------------------------------------------------------------------------------------------- the charts
def bars(rows, key, kind):
    """Elections in order of the number that decides them, with the line. Each row is [year, value, kept] for the page's script."""
    lo, hi = {'richer': (-2, 14), 'line': (-8, 56)}[key]; at = lambda v: 100 * (v - lo) / (hi - lo); cut = {'richer': M.RICHER, 'line': M.SEATS}[key]
    val = (lambda r: r['growth']) if key == 'richer' else (lambda r: -M.seats(r)); shown = (lambda v: f'{v:.1f}%'.replace('-', '−')) if key == 'richer' else (lambda v: str(v) if v >= 0 else f'won {-v}')
    a, b = M.same(M.elections(), key, M.GROWTHS if key == 'richer' else M.LOSSES); out = []
    for r in sorted(rows, key=val, reverse=True):
        v = val(r); new = r['year'] == M.NEXT['year']; kept = r.get('kept_white_house'); x, w = (at(0), at(v) - at(0)) if v >= 0 else (at(v), at(0) - at(v)); who = PARTY[r['party']] if new else last(r, 'nominee')
        note = f"{r['year']}: {'still to come' if new else ('stayed' if kept else 'lost') + ', popular vote ' + signed(r['popular_vote_margin'])}"
        out.append(f'<li title="{html.escape(note)}"><span class="who"><b>{r["year"]}</b> {who}</span><span class="run"><i class="{"new" if new else "kept" if kept else "lost"}{" left" if v < 0 else ""}" style="left:{x:.2f}%;width:{max(w, .6):.2f}%"></i><em style="left:{max(x + w, at(0)):.2f}%">{shown(v)}</em></span></li>')
    data = json.dumps([[r['year'], val(r), r['kept_white_house']] for r in rows if r['year'] != M.NEXT['year']]).replace('"', '&quot;')
    edge = 0.05 if key == 'richer' else 0.5
    return f'''<figure class="bars" data-kind="{key}" data-rows="{data}" style="--zero:{at(0):.2f};--cut:{at(cut):.2f};--a:{at(a - edge):.2f};--b:{at(b + edge):.2f}">
    <p class="key" aria-hidden="true"><span><i class="kept"></i>Stayed</span><span><i class="lost"></i>Lost</span>{'<span><i class="new"></i>2028</span>' if key == 'line' else ''}</p>
    <div class="plot"><span class="gap"></span><span class="zero"></span><ol>{''.join(out)}</ol><span class="cut"><b>{f'{cut:g}%' if key == 'richer' else f'{cut} seats'}</b></span></div>
    <label><span class="seen">{kind}</span><input type="range" min="{lo}" max="{hi}" step="{0.1 if key == 'richer' else 1}" value="{cut:g}"></label>
    <figcaption role="status">Drag to move the line. At {f'{cut:g}%' if key == 'richer' else f'{cut} seats'}, the rule gets {of(M.record(M.elections()))} right.</figcaption>
  </figure>'''


def signed(v):
    return f'{v:+.1f}'.replace('-', '−')


def aimed(rows):
    """Each election's estimate from the other 18 beside what happened, on one scale."""
    lo, hi = 42, 68; at = lambda v: 100 * (v - lo) / (hi - lo); guess = M.left_out(rows); out = ''
    for r in rows:
        a, b = guess[r['year']], r['vote']; kept = r['kept_white_house']; miss = one(abs(b - a)); note = f"{r['year']}: estimated {one(a):.1f}%, got {one(b):.1f}%, {'stayed' if kept else 'lost'}"
        out += (f'<li title="{note}"><span class="who"><b>{r["year"]}</b> {last(r, "nominee")}</span><span class="run"><i class="line" style="left:{at(min(a, b)):.2f}%;width:{abs(at(b) - at(a)):.2f}%"></i><i class="ring" style="left:{at(a):.2f}%"></i>'
                f'<i class="dot {"kept" if kept else "lost"}" style="left:{at(b):.2f}%"></i></span><em>{miss:.1f}</em></li>')
    ticks = ''.join(f'<span style="left:{at(v):.2f}%">{v}%</span>' for v in (45, 50, 55, 60, 65))
    return f'''<figure class="aim" style="--half:{at(50):.2f}">
    <p class="key"><span><i class="ring"></i>Estimate</span><span><i class="dot kept"></i>Result, stayed</span><span><i class="dot lost"></i>Result, lost</span><span class="far">Off by</span></p>
    <div class="plot"><span class="half"></span><ol>{out}</ol><p class="ticks" aria-hidden="true">{ticks}</p></div>
    <figcaption>Share of the two-party vote for the party in the White House.</figcaption>
  </figure>'''


# ------------------------------------------------------------------------------------------------------------- the pages
def places(rows):
    """The five places an election can land, and how those went."""
    what = {M.REPLACED: 'His party tried to replace him', M.RICH: 'He ran, over 2% richer', M.FLAT: 'He ran, 2% or less', M.BEATEN: 'New nominee, lost 10 or more seats', M.FINE: 'New nominee, lost fewer than 10'}; out = ''
    for p, text in what.items():
        a = [r for r in rows if M.lands(r) == p]; kept = sum(r['kept_white_house'] for r in a); n = len(a); here = p == M.lands(M.NEXT)
        out += f'<tr{" class=here" if here else ""}><th scope="row">{text}{" <small>2028 is here</small>" if here else ""}</th><td>{names([r["year"] for r in a])}</td><td>{f"Stayed {kept} of {n}" if M.KEEPS[p] else f"Lost {n - kept} of {n}"}</td></tr>'
    return out


def tries(rows, seats_lost=(0, 11, 25, 45, 63)):
    """The coming election with other midterms."""
    out = ''
    for n in seats_lost:
        c = M.coming(rows, lost=n); here = n == -M.seats(M.NEXT)
        out += f'<tr{" class=here" if here else ""}><th scope="row">{n or "None"}{" <small>2028</small>" if here else ""}</th><td>{signed(-one(-c["seats"])) if n else "0"}</td><td>{one(c["share"]):.1f}%</td><td>{whole(c["house"])}%</td></tr>'
    return out


def past(rows):
    """Each election since M.START as it would have looked right before the vote, from only the elections before it: what the rule says, the chance the formula gives
    that, the estimate and the result for the Democrats, all as the Forecast Report Card reads them."""
    out = []
    for r in rows:
        if r['year'] < M.START: continue
        x = M.then(rows, r); keeps = M.KEEPS[M.lands(r)]; keep = whole(x['house']); dem = lambda v: v if r['party'] == 'D' else 100 - v; side = lambda stays: r['party'] if stays else OTHER[r['party']]
        out.append({'year': r['year'], 'call': side(keeps), 'chance': keep if keeps else 100 - keep, 'won': side(r['kept_white_house']), 'vote': round(dem(x['share']), 4), 'was': round(dem(r['vote']), 4)})
    return out


def asif(rows):
    out = ''
    for x in past(rows):
        ahead = lambda v: f"{PARTY['D' if v > 50 else 'R']} {one(max(v, 100 - v)):.1f}%"
        cell = lambda head, text: f'<td data-h="{head}"><span>{text}</span></td>'
        out += f'<tr><th scope="row">{x["year"]}</th>' + cell('The call', f'{PARTY[x["call"]]}, {x["chance"]}%') + cell('Who won', ('' if x['call'] == x['won'] else '<span class="no">Wrong</span> ') + PARTY[x['won']]) + cell('Vote estimate', ahead(x['vote'])) + cell('The vote', ahead(x['was'])) + cell('Off by', f'{one(abs(x["vote"] - x["was"])):.1f}') + '</tr>'
    return out


def every(rows):
    """The big table: every number behind every call."""
    out = ''; guess = M.left_out(rows)
    for r in rows:
        place, n = M.lands(r), M.seats(r); keeps = M.KEEPS[place]; cell = lambda head, text, on=False: f'<td data-h="{head}"{" class=on" if on else ""}><span>{text}</span></td>'
        out += (f'<tr><th scope="row">{r["year"]}</th>' + cell('President', f'{r["president"]},&nbsp;{r["party"]}') + cell('Nominee', 'Himself' if r['president_ran'] else r['nominee']) + cell('Tried to replace him', r['replaced'] or 'No', place == M.REPLACED)
                + cell('Growth per person', signed(r['growth']) + '%', place in (M.RICH, M.FLAT)) + cell('Midterm seats', f'{r["house_before"]} to {r["house_after"]} ({n:+d})'.replace('-', '−'), place in (M.BEATEN, M.FINE))
                + cell('The rule says', 'Stays' if keeps else 'Loses') + cell('White House', ('' if M.right(r) else '<span class="no">Wrong</span> ') + ('Stayed' if r['kept_white_house'] else 'Lost'))
                + cell('Vote estimate', f'{one(guess[r["year"]]):.1f}%') + cell('The vote', f'{one(r["vote"]):.1f}%') + cell('Deciding state', f'{r["decided_by"]} ' + (f'{one(r["decided_share"]):.1f}%' if abs(r['decided_share'] - 50) >= .05 else f'{r["decided_share"]:.3f}%')) + '</tr>')
    return out


def values():
    E = M.elections(); a = M.alike(E, M.NEXT); us = M.NEXT['party']; V = vote(E); c = V['c']; b = c['fit']
    at = lambda *places: [r for r in E if M.lands(r) in places]; kept = lambda rows: sum(r['kept_white_house'] for r in rows); lost = lambda rows: len(rows) - kept(rows)
    beaten = [r for r in E if not r['replaced'] and M.seats(r) <= -M.SEATS]; again, new = [r for r in beaten if r['president_ran']], [r for r in beaten if not r['president_ran']]
    glo, ghi = M.same(E, 'richer', M.GROWTHS); slo, shi = M.same(E, 'line', M.LOSSES); out = M.leave_one_out(E); hits, ways = M.luck(E); half = lambda place: of((lost(at(place)) if not M.KEEPS[place] else kept(at(place)), len(at(place)))).replace(' ', '&nbsp;')
    L = M.left_out(E); won = [r['year'] for r in E if (L[r['year']] > 50) != bool(r['kept_white_house'])]; seen = past(E); f = next(r for r in csv.DictReader(open(os.path.join(HERE, 'data', 'expected.csv'), encoding='utf-8')) if int(r['year']) == M.NEXT['year'])
    assert lost(a) == len(a) and len(at(M.REPLACED)) == lost(at(M.REPLACED)), 'the pages say that all of these lost'
    assert sum(abs(r['decided_share'] - 50) < 1 for r in a) == 2, 'the page says that two of these lost only just'
    return {'n': len(E), 'since': E[0]['year'], 'right': of(M.record(E)), 'missed': names([r['year'] for r in E if not M.right(r)]), 'right_vote': of(M.record(E, M.right_vote)), 'missed_vote': names([r['year'] for r in E if not M.right_vote(r)]), 'miss': MISS[2000],
            'us': PARTY[us], 'lost': -M.seats(M.NEXT), 'before': M.NEXT['house_before'], 'after': M.NEXT['house_after'], 'like': names([r['year'] for r in a]), 'like_w': WORDS[len(a)], 'replaced_n': len(at(M.REPLACED)), 'replaced_w': WORDS[len(at(M.REPLACED))].capitalize(),
            'rich': half(M.RICH), 'flat': half(M.FLAT), 'beaten': half(M.BEATEN), 'fine': half(M.FINE), 'again': of((kept(again), len(again))), 'new': of((kept(new), len(new))),
            'richer': f'{M.RICHER:g}', 'line': M.SEATS, 'glo': f'{glo:g}', 'ghi': f'{ghi:g}', 'slo': slo, 'shi': shi, 'loo': of((len(E) - len(out), len(E))), 'loo_missed': names(out), 'hits': hits, 'ways': f'{ways:,}', 'odds': round(ways / hits), 'wins': kept(E),
            'bars_richer': bars(at(M.RICH, M.FLAT), 'richer', 'The growth line, in per cent'), 'bars_line': bars(at(M.BEATEN, M.FINE) + [M.NEXT], 'line', 'The seat line'), 'places': places(E), 'every': every(E), 'balls': balls(E),
            'point': f'{b[1]:.2f}', 'seat': f'{b[2]:.3f}', 'growth_part': f'{b[1]:.2f} × {c["growth"]:.1f} × ½', 'survey': f['survey'], 'population': f['population'], 'miss_now': f"{c['miss']:.1f}", 'gap': f"{c['gap']:.1f}", 'tries': tries(E), 'aimed': aimed(E), 'asif': asif(E), 'start_year': M.START, 'early_n': V['early_n'],
            'asif_off': f'{M.average([x["vote"] - x["was"] for x in seen]):.1f}', 'even_off': f'{M.average([r["vote"] - 50 for r in E]):.1f}', 'loo_won': of((len(E) - len(won), len(E))), 'loo_wrong': names(won),
            'games': json.dumps(games(E), ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c'), 'yes_bad': tag('bad', 'Yes'), 'no_bad': tag('bad', 'No'), 'yes_good': tag('good', 'Yes'), 'no_good': tag('good', 'No'), 'yes_next': tag('next', 'Yes'), 'no_next': tag('next', 'No'),
            'count': COUNT, 'footer': FOOTER, **table(), **V['page']}


def data():
    """What the site says, for other programs (the Forecast Report Card reads it): the chance of the White House, the vote, and the same for past elections, each from
    only the elections before it. Votes are shares of the two-party vote."""
    E = M.elections(); V = vote(E); both = lambda d: {k: d[k] for k in 'DR'}
    return {'year': M.NEXT['year'], 'date': M.READ, 'chance': both(V['chance']), 'vote': both(V['share']), 'vote_chance': both(V['vote_chance']), 'right': of(M.record(E)), 'past': past(E)}


def build():
    v = values(); v['style'] = open(os.path.join(HERE, 'style.css'), encoding='utf-8').read().strip()
    for src, dst in (('site.html', 'index.html'), ('methodology.html', 'methodology.html')):
        t = open(os.path.join(HERE, src), encoding='utf-8').read()
        for k, x in v.items(): t = t.replace('{{' + k + '}}', str(x))
        assert '{{' not in t, 'a blank was left in ' + src + ': ' + t[t.index('{{'):][:40]
        open(os.path.join(HERE, 'docs', dst), 'w', encoding='utf-8').write(t)
    with open(os.path.join(HERE, 'docs', 'data.json'), 'w', encoding='utf-8') as f: json.dump(data(), f, indent=1); f.write('\n')
    return v


if __name__ == '__main__':
    v = build(); print({k: v[k] for k in ('right', 'missed', 'pct', 'vote_us', 'vote_them', 'vote_d', 'vote_r', 'start', 'up', 'down', 'grow', 'early', 'loo_off', 'asif_off', 'even_off', 'tilted', 'tilt_r', 'tilt_d', 'loo_won', 'loo_wrong', 'miss_now', 'gap')})
