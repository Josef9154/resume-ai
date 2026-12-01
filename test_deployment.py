import ast
import unittest
from pathlib import Path
from text_retrieval import TextResumeIndex

ROOT = Path(__file__).resolve().parent

class DeploymentTests(unittest.TestCase):
    def test_python_syntax(self):
        ast.parse((ROOT / "main.py").read_text(encoding="utf-8"))

    def test_resume_facts_are_retrieved(self):
        docs = TextResumeIndex(ROOT).similarity_search("What is your current title and functional scope?", 6)
        self.assertTrue(any("Associate Director" in d.page_content for d in docs))

    def test_languages_retrieved(self):
        docs = TextResumeIndex(ROOT).similarity_search("What programming languages Python do you know?", 6)
        self.assertTrue(any("Python" in d.page_content for d in docs))

    def test_subpath_compatible_assets_and_chat(self):
        html = (ROOT / "static/index.html").read_text(encoding="utf-8")
        self.assertIn('src="static/profile.png"', html)
        self.assertIn("ai-portfolio-banner.png", html)
        self.assertIn("Joseph Rochelle", html)
        self.assertIn("Jrochelle1056@outlook.com", html)
        self.assertIn('fetch("chat",', html)
        self.assertIn("VIRTUAL RESUME", html)
        self.assertIn('download="Joseph-Rochelle-Virtual-Resume.pdf"', html)
        self.assertNotIn('fetch("/chat",', html)

    def test_download_resume_is_separate_from_conversational_sources(self):
        download = (ROOT / "resume_download.txt").read_text(encoding="utf-8")
        conversational = (ROOT / "resume.txt").read_text(encoding="utf-8")
        self.assertIn("Jrochelle1056@outlook.com", download)
        self.assertIn("+1 931 257 1056", download)
        self.assertIn("CORPORATE EXPERIENCE", download)
        self.assertIn("ENTREPRENEURIAL EXPERIENCE", download)
        self.assertIn("ACADEMIC OPPORTUNITIES", download)
        self.assertNotIn("rounded from", download)
        self.assertLess(download.index("CORPORATE EXPERIENCE"), download.index("EDUCATION:"))
        self.assertLess(download.index("ENTREPRENEURIAL EXPERIENCE"), download.index("EDUCATION:"))
        self.assertNotIn("VIRTUAL RESUME", conversational)

    def test_private_listener(self):
        service = (ROOT / "deploy/resume-ai.service").read_text()
        self.assertIn("--host 127.0.0.1 --port 8200", service)
        self.assertIn("MemoryMax=384M", service)

class StreamingTests(unittest.TestCase):
    def test_stream_emits_tokens_and_releases_slot(self):
        import json
        from unittest.mock import MagicMock, patch
        import main
        response = MagicMock()
        response.__enter__.return_value = response
        response.iter_lines.return_value = [b'{"message":{"content":"Joseph: "}}', b'{"message":{"content":"Hello"}, "done":true}']
        self.assertTrue(main.CHAT_SLOT.acquire(blocking=False))
        with patch.object(main.requests, "post", return_value=response):
            events = [json.loads(line) for line in main.stream_ollama("test")]
        self.assertEqual("".join(e.get("delta", "") for e in events), "Joseph: Hello")
        self.assertTrue(events[-1]["done"])
        self.assertTrue(main.CHAT_SLOT.acquire(blocking=False))
        main.CHAT_SLOT.release()

    def test_stream_error_releases_slot(self):
        import json
        from unittest.mock import patch
        import main
        self.assertTrue(main.CHAT_SLOT.acquire(blocking=False))
        with patch.object(main.requests, "post", side_effect=main.requests.Timeout):
            events = [json.loads(line) for line in main.stream_ollama("test")]
        self.assertIn("error", events[-1])
        self.assertTrue(main.CHAT_SLOT.acquire(blocking=False))
        main.CHAT_SLOT.release()

    def test_closed_stream_releases_slot(self):
        from unittest.mock import MagicMock, patch
        import main
        response = MagicMock()
        response.__enter__.return_value = response
        response.iter_lines.return_value = [b'{"message":{"content":"Hello"}}', b'{"done":true}']
        self.assertTrue(main.CHAT_SLOT.acquire(blocking=False))
        with patch.object(main.requests, "post", return_value=response):
            stream = main.stream_ollama("test")
            next(stream)
            stream.close()
        self.assertTrue(main.CHAT_SLOT.acquire(blocking=False))
        main.CHAT_SLOT.release()

class ProfileCoverageTests(unittest.TestCase):
    def test_specific_degree_avoids_unrelated_career_sections(self):
        docs = TextResumeIndex(ROOT).similarity_search("Which university awarded your Executive MBA?", 3)
        self.assertIn("Bethel University", docs[0].page_content)
        self.assertLess(sum(len(d.page_content) for d in docs), 1500)

    def test_new_professional_topics_retrieved(self):
        for question, expected in (
            ("Explain artificial intelligence", "ARTIFICIAL INTELLIGENCE"),
            ("Explain machine learning", "MACHINE LEARNING"),
            ("Explain deep learning", "DEEP LEARNING"),
            ("Why PyCaret for quick models?", "PyCaret"),
            ("investment planning capital expense", "$7.5 billion"),
            ("My Code Experience fitness ecosystem", "My Code Experience"),
            ("social single sign-on APIs", "single sign-on"),
        ):
            with self.subTest(question=question):
                docs = TextResumeIndex(ROOT).similarity_search(question, 3)
                self.assertTrue(any(expected in d.page_content for d in docs))

    def test_new_quick_answers_and_unverified_provider(self):
        from answer_cache import ProfileAnswers
        answers = ProfileAnswers(ROOT)
        self.assertIn("PyCaret", answers.direct("What are your favorite Python libraries?"))
        self.assertIn("$7.5 billion", answers.direct("Tell me about investment planning"))
        self.assertIn("fitness", answers.direct("Tell me about your company"))
        self.assertIsNone(answers.direct("Is Facebook sign-in live?"))

    def test_eli_is_retrieved(self):
        docs = TextResumeIndex(ROOT).similarity_search("Tell me about Eli", 3)
        self.assertTrue(any("salt-and-pepper Schnauzer" in d.page_content for d in docs))

    def test_education_keeps_details(self):
        docs = TextResumeIndex(ROOT).similarity_search("What degrees have you earned?", 3)
        self.assertTrue(any("EDUCATION" in d.page_content and "Master of Business Administration" in d.page_content and "Delta Mu Delta" in d.page_content for d in docs))

    def test_education_honors_and_family_legacy_are_directly_answered(self):
        from answer_cache import ProfileAnswers
        answers = ProfileAnswers(ROOT)
        degree_answer = answers.direct("What degrees have you earned")
        accomplishment_answer = answers.direct("What are your greatest accomplishments")
        self.assertIn("Delta Mu Delta", degree_answer)
        self.assertIn("Magna cum laude", degree_answer)
        self.assertIn("Summa cum laude", degree_answer)
        self.assertIn("making my father proud", accomplishment_answer)

    def test_degree_short_forms_return_all_five_degrees_directly(self):
        from answer_cache import ProfileAnswers
        answers = ProfileAnswers(ROOT)
        for question in ("degrees?", "degree", "tell me about degrees?", "how many degrees?"):
            with self.subTest(question=question):
                answer = answers.direct(question)
                self.assertIsNotNone(answer)
                self.assertIn("I hold five degrees", answer)
                self.assertIn("Executive Master of Business Administration", answer)
                self.assertIn("MS in Organizational Leadership", answer)

    def test_interview_profile_questions_are_grounded_and_direct(self):
        from answer_cache import ProfileAnswers
        answers = ProfileAnswers(ROOT)
        expected = {
            "Where do you live?": "Nashville",
            "Are you remote?": "open to remote work",
            "Can you relocate?": "can relocate",
            "Are you a US citizen?": "U.S. citizen",
            "Did you serve in the military?": "did not serve",
            "Do you have a disability?": "do not have a disability",
            "What is your ethnicity?": "identify as White",
            "How old are you?": "contact me directly",
            "What organizations are you part of?": "contact me directly",
            "Do you have a criminal background?": "do not have a criminal background",
            "What is your social media?": "LinkedIn profile",
            "Do you know anyone who works at Netflix?": "do not know anyone",
        }
        for question, phrase in expected.items():
            with self.subTest(question=question):
                answer = answers.direct(question)
                self.assertIsNotNone(answer)
                self.assertIn(phrase, answer)

    def test_linkedin_profile_is_a_direct_reference_answer(self):
        from answer_cache import ProfileAnswers
        answers = ProfileAnswers(ROOT)
        answer = answers.direct("What is your LinkedIn profile?")
        self.assertIn("https://www.linkedin.com/in/joseph-rochelle-phd-3355941a6/", answer)
        self.assertIn("https://www.linkedin.com/in/joseph-rochelle-phd-3355941a6/", answers.direct("linked in?"))
        self.assertIn("contact me directly", answers.direct("What is your Instagram?"))

    def test_interview_reference_is_retrievable(self):
        docs = TextResumeIndex(ROOT).similarity_search("Where do you live and are you open to relocation?", 3)
        combined = "\n".join(d.page_content for d in docs)
        self.assertIn("Nashville", combined)
        self.assertIn("relocate", combined)

    def test_strategy_topics_route_to_fast_grounded_answers(self):
        from answer_cache import ProfileAnswers
        answers = ProfileAnswers(ROOT)
        cases = (
            ("Have you done project management?", "portfolio, product, and project management"),
            ("What is your change leadership strategy?", "dichotomy of people and process"),
            ("What is decision leadership?", "stakeholder alignment, cadence management"),
            ("How do you approach strategy?", "strategy as a team sport"),
        )
        for question, phrase in cases:
            with self.subTest(question=question):
                self.assertIn(phrase, answers.direct(question))

    def test_certification_short_forms_return_complete_answer_directly(self):
        from answer_cache import ProfileAnswers
        answers = ProfileAnswers(ROOT)
        for question in ("certifications?", "tell me about certifications"):
            with self.subTest(question=question):
                answer = answers.direct(question)
                self.assertIsNotNone(answer)
                self.assertIn("Master Black Belt Six Sigma", answer)
                self.assertIn("Six Sigma Green Belt", answer)
                self.assertIn("Six Sigma Yellow Belt", answer)

    def test_unknown_topic_has_no_arbitrary_matches(self):
        self.assertEqual(TextResumeIndex(ROOT).similarity_search("zebrafish", 3), [])

    def test_all_common_answers_have_valid_evidence(self):
        import json
        from answer_cache import ProfileAnswers
        answers = ProfileAnswers(ROOT)
        for record in json.loads((ROOT / "profile_answers.json").read_text(encoding="utf-8")):
            self.assertEqual(answers.direct(record["questions"][0]), record["answer"])

    def test_dog_age_not_invented(self):
        from answer_cache import ProfileAnswers
        self.assertIsNone(ProfileAnswers(ROOT).direct("How old is Eli?"))

    def test_source_changes_invalidate_cache_and_direct_answer(self):
        import tempfile, json
        from answer_cache import ProfileAnswers
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            (root / "resume.txt").write_text("old fact")
            (root / "profile_answers.json").write_text(json.dumps([{"questions":["fact"],"answer":"old","evidence":[{"file":"resume.txt","quote":"old fact"}]}]))
            answers = ProfileAnswers(root, capacity=2)
            key = answers.key("fact", "model")
            answers.put(key, "old")
            self.assertEqual(answers.get(key), "old")
            (root / "resume.txt").write_text("new fact")
            self.assertIsNone(answers.get(answers.key("fact", "model")))
            self.assertIsNone(answers.direct("fact"))

    def test_cache_is_bounded_and_language_names_distinct(self):
        from answer_cache import ProfileAnswers
        answers = ProfileAnswers(ROOT, capacity=2)
        for i in range(3): answers.put(str(i), "answer")
        self.assertIsNone(answers.get("0"))
        self.assertNotEqual(answers.normalize("C++"), answers.normalize("C#"))

if __name__ == "__main__":
    unittest.main()
