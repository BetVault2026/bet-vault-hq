import unittest
from render import render
BASE=dict(id="test",date="2026-12-09",home="Arsenal",away="Real Madrid",market="goals",threshold=3)
class RenderTests(unittest.TestCase):
    def test_prediction(self):
        im,_=render(dict(BASE,kind="prediction",kickoff_uk="20:00"))
        self.assertEqual(im.size,(1080,1080))
    def test_correct(self):
        im,_=render(dict(BASE,kind="verdict",score=[2,4],final_verified=True,prediction_verified=True))
        self.assertEqual(im.size,(1080,1080))
    def test_missed(self):
        im,_=render(dict(BASE,kind="verdict",score=[0,1],final_verified=True,prediction_verified=True))
        self.assertEqual(im.size,(1080,1080))
    def test_unverified(self):
        with self.assertRaises(ValueError):
            render(dict(BASE,kind="verdict",score=[2,4],final_verified=True,prediction_verified=False))
    def test_path(self):
        with self.assertRaises(ValueError):
            render(dict(BASE,id="../bad",kind="prediction",kickoff_uk="20:00"))
if __name__=="__main__": unittest.main()
