import datetime as dt
import unittest
import json
import tempfile
from pathlib import Path
from unittest.mock import patch

from backend.generate import merge_realtime_stories, realtime_story_id, write_realtime

from backend.generate import category_for, clean_html, parse_date, build_prompt, extract_structured_stories, clean_source_title, resolved_host_is_expected


class GeneratorUtilityTests(unittest.TestCase):
    def test_clean_html(self):
        self.assertEqual(clean_html("<p>News&nbsp;<b>update</b></p>"), "News update")

    def test_google_news_publisher_suffix_is_removed_from_headline(self):
        self.assertEqual(clean_source_title("Headline text - The Hindu", "The Hindu"), "Headline text")
        self.assertEqual(clean_source_title("Headline text", "The Hindu"), "Headline text")

    def test_resolved_link_host_must_match_requested_source(self):
        item = {"requested_source": "The Hindu"}
        self.assertTrue(resolved_host_is_expected(item, "www.thehindu.com"))
        self.assertFalse(resolved_host_is_expected(item, "example.com"))
        official = {"requested_source": "Official regulators and Government"}
        self.assertTrue(resolved_host_is_expected(official, "rbi.org.in"))

    def test_parse_date_converts_to_ist(self):
        date, timestamp = parse_date("Sun, 13 Dec 2026 02:30:00 GMT")
        self.assertEqual(date, "2026-12-13")
        self.assertTrue(timestamp.endswith("+05:30"))

    def test_category_for_tax_regulatory_news(self):
        self.assertEqual(category_for("RBI issues GST and audit directions", ""), "CA, Audit, Tax & Regulation")

    def test_category_for_sports_news(self):
        self.assertEqual(category_for("India cricket team wins ODI", ""), "Sports")

    def test_category_for_politics_and_economy(self):
        self.assertEqual(category_for("Parliament debates a new public policy bill", ""), "India, Politics & Public Policy")
        self.assertEqual(category_for("RBI reduces the policy repo rate", ""), "Economy, Business & Financial Markets")

    def test_broad_india_reference_does_not_override_specific_topics(self):
        self.assertEqual(category_for("India braces for heavy monsoon rainfall", ""), "Climate, Environment & Agriculture")
        self.assertEqual(category_for("Indian AI startup raises funding", ""), "Technology, Science & AI")
        self.assertEqual(category_for("Government of India announces a new public policy", ""), "India, Politics & Public Policy")

    def test_v3_prompt_has_professional_analysis_and_learning_sections(self):
        prompt = build_prompt("daily", [], [])
        self.assertIn("## 2. AI news analysis and implications", prompt)
        self.assertIn("## 7. CA, audit, taxation and regulatory watch", prompt)
        self.assertIn("## 6. Economy, business and financial markets", prompt)
        self.assertIn("## 12. English learning practice", prompt)
        self.assertIn("### Comprehension questions", prompt)
        self.assertIn("### Answer key", prompt)
        self.assertIn("DWB_STORIES_JSON_START", prompt)
        self.assertIn("source_article_ids", prompt)
        self.assertIn("antonyms", prompt)

    def test_structured_stories_join_only_known_source_ids(self):
        items = [{"id": "N001", "title": "RBI update", "url": "https://rbi.org.in/x", "category": "CA, Audit, Tax & Regulation"}]
        model = "Edition\nDWB_STORIES_JSON_START\n" + '{"stories":[{"source_article_ids":["N001","N999"],"category":"Sports","summary":"A paraphrase.","vocabulary":[{"word":"prudent","meaning":"careful","synonyms":["cautious"],"antonyms":["reckless"]}]}]}' + "\nDWB_STORIES_JSON_END"
        markdown, stories = extract_structured_stories(model, items)
        self.assertEqual(markdown, "Edition")
        self.assertEqual(stories[0]["source_article_ids"], ["N001"])
        self.assertEqual(stories[0]["category"], "CA, Audit, Tax & Regulation")
        self.assertEqual(stories[0]["vocabulary"][0]["antonyms"], ["reckless"])

    def test_structured_output_fallback_keeps_source_metadata(self):
        items = [{"id": "N001", "title": "RBI update", "url": "https://rbi.org.in/x", "category": "CA, Audit, Tax & Regulation"}]
        markdown, stories = extract_structured_stories("Edition only", items)
        self.assertEqual(markdown, "Edition only")
        self.assertEqual(stories[0]["source_article_ids"], ["N001"])
        self.assertFalse(stories[0]["structured_summary_available"])


    def test_realtime_ids_are_stable_for_same_source_url(self):
        one = {"title": "Policy announcement", "url": "https://example.com/story"}
        two = {"title": "Policy announcement revised", "url": "https://example.com/story"}
        self.assertEqual(realtime_story_id(one), realtime_story_id(two))

    def test_realtime_merge_keeps_archive_and_deduplicates(self):
        generated = "2026-12-13T12:00:00+05:30"
        old = [{"id": "RT-old", "title": "Earlier item", "published_at": "2026-12-13T10:00:00+05:30", "first_seen_at": "2026-12-13T10:05:00+05:30", "sources": []}]
        fresh = [
            {"title": "New policy update", "url": "https://example.com/a", "rss_source": "Publisher A", "published_at": "2026-12-13T11:55:00+05:30", "published_date": "2026-12-13", "summary": "RSS preview", "category": "India, Politics & Public Policy"},
            {"title": "New policy update duplicate", "url": "https://example.com/a", "rss_source": "Publisher B", "published_at": "2026-12-13T11:55:00+05:30", "published_date": "2026-12-13", "summary": "Other preview", "category": "India, Politics & Public Policy"},
        ]
        result = merge_realtime_stories(fresh, old, generated)
        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]["id"], realtime_story_id(fresh[0]))
        self.assertEqual(result[1]["id"], "RT-old")
        self.assertEqual(result[0]["first_seen_at"], generated)

    def test_realtime_merge_drops_out_of_retention_stories(self):
        generated = "2026-12-13T12:00:00+05:30"
        old = [{"id": "RT-old", "title": "Old item", "published_at": "2026-12-08T10:00:00+05:30"}]
        result = merge_realtime_stories([], old, generated, retention_hours=72)
        self.assertEqual(result, [])

    def test_write_realtime_creates_separate_feed_without_daily_payload(self):
        item = {
            "title": "Sample breaking headline", "summary": "A source-provided preview.",
            "url": "https://example.com/news", "rss_url": "https://example.com/news",
            "link_type": "publisher_article_url", "rss_source": "Example Publisher",
            "requested_source": "The Hindu", "published_date": "2026-12-13",
            "published_at": "2026-12-13T11:55:00+05:30",
            "category": "India, Politics & Public Policy", "also_found_in_records": [],
        }
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory)
            with patch("backend.generate.collect_realtime_articles", return_value=([item], [])):
                write_realtime(output)
            payload = json.loads((output / "realtime.json").read_text(encoding="utf-8"))
            self.assertEqual(payload["kind"], "realtime")
            self.assertEqual(payload["stories"][0]["title"], item["title"])
            self.assertFalse((output / "latest.json").exists())
            first_generated_at = payload["generated_at"]
            with patch("backend.generate.collect_realtime_articles", return_value=([item], [])):
                write_realtime(output)
            payload_again = json.loads((output / "realtime.json").read_text(encoding="utf-8"))
            self.assertEqual(payload_again["generated_at"], first_generated_at)


if __name__ == "__main__":
    unittest.main()
