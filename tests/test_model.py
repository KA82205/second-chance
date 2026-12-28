"""python -m unittest discover tests"""
import os, re, sys, unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import build, model as M

E = M.elections()


class Model(unittest.TestCase):
    def test_record(self):
        self.assertEqual(M.record(E, 1952), (18, 19)); self.assertEqual(M.record(E), (40, 46))
        self.assertEqual([r['year'] for r in E if not M.right(r)], [1856, 1876, 1904, 1908, 1948, 2000])

    def test_places(self):
        count = {p: (sum(M.lands(r) == p for r in E), sum(M.lands(r) == p and M.right(r) for r in E)) for p in M.KEEPS}
        self.assertEqual(count, {M.TURNED: (10, 9), M.RICH: (15, 15), M.FLAT: (7, 5), M.BEATEN: (9, 7), M.FINE: (5, 4)})

    def test_next(self):
        self.assertEqual(M.lands(M.NEXT), M.BEATEN); self.assertEqual(M.seats(M.NEXT), -45); self.assertAlmostEqual(M.chance(E, M.NEXT), 8 / 11)

    def test_harder(self):
        self.assertEqual(M.strict(E), [1992, 2000, 2016])

    def test_data(self):
        years = [r['year'] for r in E]
        self.assertEqual(years, [y for y in range(1836, 2028, 4) if y not in (1844, 1868)])
        for r in E: self.assertFalse(r['party_turned'] and r['president_ran'] and r['year'] in (1952, 1968, 2024))


class Pages(unittest.TestCase):
    def test_built(self):
        """The pages in docs/ are what build.py makes now, and every miss on them is explained."""
        docs = os.path.join(M.HERE, 'docs'); was = {f: open(os.path.join(docs, f), encoding='utf-8').read() for f in ('index.html', 'methodology.html')}
        build.build()
        for f, t in was.items(): self.assertEqual(t, open(os.path.join(docs, f), encoding='utf-8').read(), f + ' was not rebuilt')
        page = was['index.html']; self.assertEqual(len(re.findall(r'class="ball[ "]', page)), 47); self.assertEqual(page.count('class="ball miss"'), 6)
        self.assertEqual(sorted(build.MISS), [r['year'] for r in E if not M.right(r)])


if __name__ == '__main__': unittest.main()
