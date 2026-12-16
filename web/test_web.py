import sys
from pathlib import Path
import unittest
sys.path.insert(0,str(Path(__file__).parent))
from streamlit_app import parse_ranks, preference_distance, EXAMPLE
from streamlit.testing.v1 import AppTest

class TestWeb(unittest.TestCase):
    def test_reference(self):
        result=preference_distance(*(parse_ranks(s) for s in EXAMPLE))
        self.assertAlmostEqual(result["cosine"], .555555556, places=9)
        self.assertAlmostEqual(result["distance"], .312505619, places=9)
        self.assertEqual((result["numerator"],result["norm1"],result["norm2"]),(20,36,36))
    def test_limits(self):
        self.assertEqual(parse_ranks("1,2; 3"),[1,2,3])
        with self.assertRaises(ValueError): parse_ranks("1 "*2001)
        with self.assertRaises(ValueError): preference_distance([1,1],[1,2])
    def test_app(self):
        a=AppTest.from_file(str(Path(__file__).with_name("streamlit_app.py"))).run()
        self.assertFalse(a.exception)
        a.button[1].click().run()
        self.assertFalse(a.exception)
        self.assertEqual(a.metric[0].value,"0.555555556")
        self.assertEqual(a.metric[1].value,"0.312505619")
        a.text_area[0].set_value("1,2").run()
        self.assertEqual(len(a.metric),0)
        a.button[1].click().run()
        self.assertTrue(a.error)
        a.button[0].click().run()
        a.button[1].click().run()
        self.assertEqual(a.metric[0].value,"0.555555556")

if __name__ == "__main__": unittest.main()
