"""python -m unittest discover tests"""
import json, os, re, sys, unittest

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
        self.assertEqual(M.lands(M.NEXT), M.BEATEN); self.assertEqual(M.seats(M.NEXT), -45); self.assertAlmostEqual(M.chance(E, M.NEXT), 4 / 5)

    def test_one_bad_answer_is_enough(self):
        """The answers are not added up: whatever the others say, one that is bad for the party decides."""
        r = dict(M.NEXT, house_before=200, house_after=220); self.assertTrue(M.KEEPS[M.lands(r)]); self.assertFalse(M.KEEPS[M.lands(dict(r, replaced='He quit'))])
        r = dict(M.NEXT, president_ran=1, growth=5.0); self.assertTrue(M.KEEPS[M.lands(r)]); self.assertFalse(M.KEEPS[M.lands(dict(r, growth=2.0))]); self.assertFalse(M.KEEPS[M.lands(dict(r, replaced='He quit'))])

    def test_lines(self):
        self.assertEqual(M.same(E, 'richer', M.GROWTHS), (0.7, 2.2)); self.assertEqual(M.same(E, 'line', M.LOSSES), (6, 13))
        self.assertEqual(M.leave_one_out(E), [2000, 2012, 2016]); self.assertEqual(M.luck(E), (100, 75582))

    def test_data(self):
        self.assertEqual([r['year'] for r in E], list(range(1952, 2028, 4)))
        for r in E: self.assertEqual(r['president_ran'], int(r['nominee'] == r['president']), r['year'])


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
        d = json.load(open(os.path.join(M.HERE, 'docs', 'data.json'), encoding='utf-8')); self.assertEqual(d['chance'], {'D': 80, 'R': 20}); past = {x['year']: x for x in d['past']}
        self.assertEqual([(y, past[y]['call'], past[y]['chance'], past[y]['won']) for y in (2008, 2012, 2016, 2020, 2024)], [(2008, 'D', 67, 'D'), (2012, 'D', 88, 'D'), (2016, 'R', 75, 'R'), (2020, 'D', 67, 'D'), (2024, 'R', 83, 'R')])
        self.assertEqual([y for y, x in past.items() if x['call'] != x['won']], [2000]); self.assertTrue(all(x['chance'] >= 50 for x in past.values()))


if __name__ == '__main__': unittest.main()
