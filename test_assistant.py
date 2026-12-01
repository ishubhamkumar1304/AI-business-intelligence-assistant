import unittest
from assistant import load, answer

class AssistantTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bundle = load()

    def test_known_questions(self):
        for question in self.bundle["suggestions"]:
            result = answer(question, self.bundle)
            self.assertIn("source", result)

    def test_totals(self):
        result=answer("total revenue profit and orders",self.bundle)
        self.assertEqual(result["rows"][0]["orders"],24)
        self.assertEqual(result["rows"][0]["revenue"],699500)
        regions=answer("top performing region",self.bundle)
        self.assertEqual(regions["rows"][0]["region"],"North")
        self.assertEqual(sum(row["revenue"] for row in regions["rows"]),699500)

    def test_knowledge(self):
        result=answer("what are the limitations",self.bundle)
        self.assertIn("no customer retention",result["text"])
        self.assertIn("K03",result["source"])

    def test_unknown(self):
        self.assertEqual(answer("astronomy telescope planets",self.bundle)["title"],"Insufficient match")

if __name__=="__main__":
    unittest.main()
