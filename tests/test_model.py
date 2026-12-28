"""python -m unittest discover tests"""
import json, os, re, sys, tempfile, unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import build, model as M

E = M.elections()


class Model(unittest.TestCase):
    def test_record(self):
        self.assertEqual(M.record(E), (18, 19)); self.assertEqual([r['year'] for r in E if not M.right(r)], [2000])
        self.assertEqual(M.record(E, M.right_vote), (18, 19)); self.assertEqual([r['year'] for r in E if not M.right_vote(r)], [2016])

    def test_places(self):
        self.assertEqual({p: [r['year'] for r in E if M.lands(r) == p] for p in M.KEEPS}, {
            M.REPLACED: [1952, 1968, 1976, 1980, 2024], M.RICH: [1956, 1964, 1972, 1984, 1996, 2004, 2012], M.FLAT: [1992, 2020], M.BEATEN: [1960, 2008, 2016], M.FINE: [1988, 2000]})

    def test_next(self):
        self.assertEqual(M.lands(M.NEXT), M.BEATEN); self.assertEqual(M.seats(M.NEXT), -45)

    def test_one_bad_answer_is_enough(self):
        """The answers are not added up: whatever the others say, one that is bad for the party decides."""
        r = dict(M.NEXT, house_before=200, house_after=220); self.assertTrue(M.KEEPS[M.lands(r)]); self.assertFalse(M.KEEPS[M.lands(dict(r, replaced='He quit'))])
        r = dict(M.NEXT, president_ran=1, growth=5.0); self.assertTrue(M.KEEPS[M.lands(r)]); self.assertFalse(M.KEEPS[M.lands(dict(r, growth=2.0))]); self.assertFalse(M.KEEPS[M.lands(dict(r, replaced='He quit'))])

    def test_lines(self):
        self.assertEqual(M.same(E, 'richer', M.GROWTHS), (0.7, 2.2)); self.assertEqual(M.same(E, 'line', M.LOSSES), (6, 13))
        self.assertEqual(M.leave_one_out(E), [2000, 2012, 2016]); self.assertEqual(M.luck(E), (100, 75582))

    def test_data(self):
        self.assertEqual([r['year'] for r in E], list(range(1952, 2028, 4)))
        for r in E:
            self.assertEqual(r['president_ran'], int(r['nominee'] == r['president']), r['year'])
            self.assertEqual(r['vote'] > 50, r['popular_vote_margin'] > 0, r['year']); self.assertEqual(r['decided_share'] > 50, bool(r['kept_white_house']), r['year'])


class Vote(unittest.TestCase):
    def test_the_formula(self):
        b = M.fit(E); self.assertEqual([round(v, 3) for v in b], [47.694, 1.518, 0.036]); X = [M.parts(r) for r in E]; e = [r['vote'] - M.share(b, r) for r in E]
        for i in range(3): self.assertAlmostEqual(sum(x[i] * v for x, v in zip(X, e)), 0, places=6)                       # least squares: nothing left in the misses that a part could take up

    def test_who_is_charged_for_what(self):
        new = dict(M.NEXT, growth=4.0); ran = dict(new, president_ran=1); gone = dict(new, replaced='He quit')
        self.assertEqual([(M.credit(r), M.blame(r)) for r in (new, ran, gone)], [(0.5, 45), (1.0, 0), (0.0, 0)]); self.assertEqual(M.blame(dict(new, house_after=230)), 0)          # seats won are not a bonus

    def test_how_far_off(self):
        f = M.forecasts(); self.assertEqual(sorted(f), list(range(1972, 2029, 4))); self.assertAlmostEqual(f[2028], 4.12, places=2); early = M.left_out(E, {y: g for y, g in f.items() if y != 2028})
        self.assertEqual([round(M.average(M.off(E, g)), 2) for g in (M.left_out(E), early)], [2.42, 2.71]); self.assertEqual([r['year'] for r in E if (M.left_out(E)[r['year']] > 50) != bool(r['kept_white_house'])], [1960, 2000])

    def test_known_quarters_are_used_as_they_come(self):
        with tempfile.NamedTemporaryFile('w', suffix='.csv', delete=False) as t: t.write('year,survey,population,output\n2028,3,1,' + ' '.join(['100'] * 8 + ['104'] * 4) + '\n2032,3,1,100 100 100 100\n')
        f = M.forecasts(t.name); os.unlink(t.name); self.assertAlmostEqual(f[2028], 4.0); self.assertAlmostEqual(f[2032], 100 * (sum(1.02 ** (k / 4) for k in (5, 6, 7, 8)) / 4 - 1))

    def test_the_coming_election(self):
        c = M.coming(E); self.assertEqual([round(c[k], 2) for k in ('share', 'miss', 'gap')], [49.19, 3.17, 0.80]); self.assertEqual([round(c[k], 3) for k in ('vote', 'house')], [0.399, 0.402]); self.assertAlmostEqual(c['start'] + c['grown'] + c['seats'], c['share'])
        few = M.coming(E, lost=11); self.assertEqual((round(few['share'], 1), round(few['house'], 2)), (50.4, 0.55)); self.assertLess(M.coming(E, growth=0)['house'], c['house'])
        self.assertEqual(M.chances(50, 3, 1), (0.5, 0.5))

    def test_the_past_does_not_know_the_future(self):
        """What it would have said in 2008 is the same with every later election taken away."""
        r = next(r for r in E if r['year'] == 2008); self.assertEqual(M.then(E, r), M.then([x for x in E if x['year'] <= 2008], r))


class Pages(unittest.TestCase):
    def test_built(self):
        """The pages in docs/ are what build.py makes now, and the miss on them is explained."""
        docs = os.path.join(M.HERE, 'docs'); names = ('index.html', 'methodology.html', 'data.json'); was = {f: open(os.path.join(docs, f), encoding='utf-8').read() for f in names}
        build.build()
        for f, t in was.items(): self.assertEqual(t, open(os.path.join(docs, f), encoding='utf-8').read(), f + ' was not rebuilt')
        page = was['index.html']; self.assertEqual(len(re.findall(r'class="ball[ "]', page)), 19); self.assertEqual(page.count('class="ball miss"'), 1)
        self.assertEqual(sorted(build.MISS), [r['year'] for r in E if not M.right(r)]); self.assertEqual(sorted(build.SHORT), sorted(build.MISS))

    def test_the_table_and_the_rule_agree(self):
        """Every election's ball lights the questions that were asked, and only the last answer can be bad."""
        for r in E + [M.NEXT]:
            place, p = M.lands(r), build.panels(r); asked = build.ASKED[place]; self.assertEqual([i for i in range(4) if 'class="tag' in p[i]], list(asked), r['year'])
            kinds = [re.search(r'class="tag (\w+)"', p[i])[1] for i in asked]; self.assertEqual(kinds[-1], 'good' if M.KEEPS[place] else 'bad', r['year']); self.assertNotIn('bad', kinds[:-1], r['year'])

    def test_what_other_programs_read(self):
        d = json.load(open(os.path.join(M.HERE, 'docs', 'data.json'), encoding='utf-8')); self.assertEqual((d['chance'], d['vote'], d['vote_chance']), ({'D': 60, 'R': 40}, {'D': 50.8, 'R': 49.2}, {'D': 60, 'R': 40})); past = {x['year']: x for x in d['past']}
        self.assertEqual([(y, past[y]['call'], past[y]['chance'], past[y]['won']) for y in (2008, 2012, 2016, 2020, 2024)], [(2008, 'D', 70, 'D'), (2012, 'D', 59, 'D'), (2016, 'R', 58, 'R'), (2020, 'D', 86, 'D'), (2024, 'R', 79, 'R')])
        self.assertEqual([(build.one(past[y]['vote']), build.one(past[y]['was'])) for y in (2008, 2012, 2016, 2020, 2024)], [(53.7, 53.7), (50.7, 52.0), (49.3, 51.1), (53.4, 52.3), (47.5, 49.2)])
        self.assertEqual([y for y, x in past.items() if x['call'] != x['won']], [2000]); self.assertTrue(all(x['chance'] >= 50 for x in past.values()))          # the questions and the formula point the same way every time

    def test_the_page_adds_up(self):
        """The three numbers of the sum make the total, the two shares make 100, and the balls make the chance."""
        v = build.values(); n = lambda s: float(str(s).replace('\u2212', '-')); self.assertAlmostEqual(n(v['start']) + n(v['up']) + n(v['down']), n(v['vote_us'])); self.assertAlmostEqual(n(v['vote_us']) + n(v['vote_them']), 100)
        x = [float(a) for a in re.findall(r'translate\((\d+)px', v['hundred'])]; self.assertEqual((sum(a < 280 for a in x), len(x)), (v['vote_d'], 100))

if __name__ == '__main__': unittest.main()
