"""Fills site.html and methodology.html with the numbers from model.py and writes them to docs/.

    python build.py
"""
import html, json, os, statistics
import model as M

HERE = M.HERE
PARTY = {'D': 'Democrats', 'R': 'Republicans', 'W': 'Whigs'}
LICHTMAN = 17                                         # his 13 Keys on the White House, 1952 to 2024 (misses 2000 and 2024)
MISS = {1856: 'Democrats dropped Franklin Pierce, and James Buchanan won anyway', 1876: 'Rutherford B. Hayes lost the popular vote but was awarded the White House',
        1904: 'Theodore Roosevelt won in a flat economy', 1908: 'William Howard Taft won', 1948: 'Harry Truman won in a flat economy',
        2000: 'Al Gore won the popular vote but lost Florida, and the White House, by 537 votes'}
ASKS = [("Did the president's own party turn on him?", [(M.TURNED, 'Yes')]),
        ("If not, and he's running again: is the country more than 2% richer per person than at the midterm?", [(M.RICH, 'Yes'), (M.FLAT, 'No')]),
        ("If he isn't running: did his party lose 10 or more House seats in the midterm?", [(M.BEATEN, 'Yes'), (M.FINE, 'No')])]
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


def names(a):
    a = [str(x) for x in a]
    return a[0] if len(a) == 1 else ', '.join(a[:-1]) + ' and ' + a[-1]


def of(t): return f'{t[0]} of {t[1]}'


def growth(r):
    g = r['growth']; return f"{abs(g):.1f}% {'richer' if g >= 0 else 'poorer'} per person"


def fact(r):
    """What settled the election, in a few words."""
    if r['party_turned']: return r['party_turned']
    if r['president_ran']: return f"{r['nominee']} ran again, with the country {growth(r)} than at the midterm"
    n = M.seats(r); return f"{r['nominee']} ran in the president's place, after the party " + (f'lost {-n} House seats' if n < 0 else f'won {n} House seats' if n else 'held its House seats') + ' in the midterm'


def tell(r):
    t = f"{r['year']}: {fact(r)}. {PARTY[r['party']]} {'kept' if r['kept_white_house'] else 'lost'} the White House"
    if bool(r['kept_white_house']) != (r['popular_vote_margin'] > 0): t += f", though they {'won' if r['popular_vote_margin'] > 0 else 'lost'} the popular vote"
    return t + '.'


def lane(rows, place, answer):
    a = [r for r in rows if M.lands(r) == place]; ok = sum(M.right(r) for r in a); bad = [r['year'] for r in a if not M.right(r)]
    rest = 'No misses.' if not bad else f'The miss is {bad[0]}, when {MISS[bad[0]]}.' if len(bad) == 1 else 'The misses are ' + names([f'{y} ({MISS[y]})' for y in bad]) + '.'
    balls = ''.join(f'<li><button type="button" class="ball{"" if M.right(r) else " miss"}" aria-pressed="false" data-tell="{html.escape(tell(r))}">{r["year"]}{"" if M.right(r) else "<span class=seen>, the rule got it wrong</span>"}</button></li>' for r in a)
    if place == M.lands(M.NEXT): balls += f'<li><button type="button" class="ball next" aria-pressed="false" data-tell="{M.NEXT["year"]}: Republicans lost {-M.seats(M.NEXT)} House seats in the 2026 midterm, and Donald Trump can&#x27;t run again.">{M.NEXT["year"]}</button></li>'
    return f'<div class="lane"><span class="yn">{answer}</span><div><ul class="balls">{balls}</ul><p class="tell" aria-live="polite" data-rest="{html.escape(rest)}">{html.escape(rest)}</p></div><p class="out"><b>{ok} of {len(a)}</b>{"kept" if M.KEEPS[place] else "lost"} the White House</p></div>'


def lanes(rows):
    return '\n'.join(f'<div class="ask"><h3>{q}</h3>' + ''.join(lane(rows, p, a) for p, a in way) + '</div>' for q, way in ASKS)


def same(rows, key, grid):
    """The lowest and highest line that give the same record as the one in use, before and after 1952."""
    now = M.record(rows, 1952), M.record(rows, until=1951)
    ok = [g for g in grid if (M.record(rows, 1952, **{key: g}), M.record(rows, until=1951, **{key: g})) == now]
    return min(ok), max(ok)


def values():
    E = M.elections(); a = M.alike(E, M.NEXT); lost = sum(not r['kept_white_house'] for r in a); p = round(100 * M.chance(E, M.NEXT)); missed = M.strict(E)
    old = [r['year'] for r in E if r['year'] < 1952 and not M.right(r)]; other = {'R': 'D', 'D': 'R'}[M.NEXT['party']]; ahead, behind = (other, M.NEXT['party']) if p >= 50 else (M.NEXT['party'], other); top = max(p, 100 - p)
    lo, hi = same(E, 'line', range(1, 61)); rlo, rhi = same(E, 'richer', [k / 10 for k in range(-20, 81)])
    line_rows = ''.join(f'<tr><th scope="row">{s} or more</th><td>{of(M.record(E, 1952, line=s))}</td><td>{of(M.record(E, until=1951, line=s))}</td></tr>' for s in (5, 8, 10, 13, 14, 20, 25))
    rows = ''.join(f'<tr><th scope="row">{r["year"]}</th><td>{PARTY[r["party"]]}</td><td>{fact(r)}</td><td>{"Keeps it" if M.KEEPS[M.lands(r)] else "Loses it"}</td><td>{"" if M.right(r) else "<span class=no>Wrong</span> "}{"Kept" if r["kept_white_house"] else "Lost"}</td></tr>' for r in E)
    return {'new': of(M.record(E, 1952)), 'all': of(M.record(E)), 'new_vote': of(M.record(E, 1952, check=M.right_vote)), 'all_vote': of(M.record(E, check=M.right_vote)), 'strict': f"{sum(r['year'] >= 1952 for r in E) - len(missed)} of {sum(r['year'] >= 1952 for r in E)}", 'strict_misses': names(missed),
            'lichtman': LICHTMAN, 'old_misses': names(old), 'n': len(E), 'pct': p, 'raw': round(100 * lost / len(a)), 'like_lost': lost, 'like_all': len(a), 'Like_lost': WORDS[lost].capitalize(), 'Like_all': WORDS[len(a)].capitalize(), 'like_all_w': WORDS[len(a)], 'like_lost_1': lost + 1, 'like_all_2': len(a) + 2, 'like_vote': sum(r['popular_vote_margin'] < 0 for r in a), 'like_margin': f"{-statistics.median(r['popular_vote_margin'] for r in a):.1f}",
            'side': ahead, 'ahead': PARTY[ahead], 'behind': PARTY[behind], 'other': 100 - top, 'reels': ''.join(f'<b>{c}</b>' for c in f'{top}%'), 'lost': -M.seats(M.NEXT), 'before': M.NEXT['house_before'], 'after': M.NEXT['house_after'],
            'richer': f'{M.RICHER:g}', 'line': M.SEATS, 'line_lo': lo, 'line_hi': hi, 'rich_lo': f'{rlo:g}', 'rich_hi': f'{rhi:g}', 'line_rows': line_rows, 'rows': rows, 'lanes': lanes(E), 'count': COUNT, 'footer': FOOTER}


def build():
    v = values(); v['style'] = open(os.path.join(HERE, 'style.css'), encoding='utf-8').read().strip() + '\n.seen{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}'
    for src, dst in (('site.html', 'index.html'), ('methodology.html', 'methodology.html')):
        t = open(os.path.join(HERE, src), encoding='utf-8').read()
        for k, x in v.items(): t = t.replace('{{' + k + '}}', str(x))
        assert '{{' not in t, 'a blank was left in ' + src
        open(os.path.join(HERE, 'docs', dst), 'w', encoding='utf-8').write(t)
    keep = ('new', 'all', 'strict', 'pct', 'like_lost', 'like_all', 'side')
    json.dump({'year': M.NEXT['year'], **{k: v[k] for k in keep}}, open(os.path.join(HERE, 'docs', 'data.json'), 'w', encoding='utf-8'), indent=1)
    return v


if __name__ == '__main__':
    v = build(); print({k: v[k] for k in ('new', 'all', 'new_vote', 'all_vote', 'strict', 'strict_misses', 'old_misses', 'pct', 'raw', 'like_lost', 'like_all', 'like_vote', 'like_margin', 'line_lo', 'line_hi', 'rich_lo', 'rich_hi')})
