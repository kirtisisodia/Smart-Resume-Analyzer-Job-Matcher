import utils
import unittest

class TestUtils(unittest.TestCase):

    def test_clean_text(self):
        text = "Hello World! 123."
        cleaned = utils.clean_text(text)
        self.assertEqual(cleaned, "hello world 123")

    def test_extract_skills(self):
        text = "I have experience with Python and SQL."
        skills = utils.extract_skills_from_text(text)
        self.assertIn("python", skills)
        self.assertIn("sql", skills)
        self.assertNotIn("java", skills)

    def test_calculate_match_score(self):
        resume = "Python SQL Data Analysis"
        jd = "Looking for Python and SQL developer"
        score = utils.calculate_match_score(resume, jd)
        self.assertGreater(score, 0)
        
    def test_analyze_skill_gap(self):
        resume = "Python"
        jd = "Python Java"
        gap = utils.analyze_skill_gap(resume, jd)
        self.assertIn("java", gap["missing_skills"])
        self.assertIn("python", gap["matching_skills"])

if __name__ == '__main__':
    unittest.main()
