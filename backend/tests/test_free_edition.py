import datetime as dt
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from backend import generate, refresh

class FreeEditionTests(unittest.TestCase):
    def test_no_paid_call_and_separate_feeds(self):
        article = {'id':'N001','title':'RBI issues circular','rss_source':'Example','published_date':'2026-12-13','category':'CA, Audit, Tax & Regulation','url':'https://example.org/report'}
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d)
            (folder/'realtime.json').write_text('{"kind":"realtime"}')
            with patch.object(generate,'collect_articles',return_value=([article],[])), patch.object(generate,'call_openai',side_effect=AssertionError('Paid call forbidden')):
                generate.write_feed('daily',folder)
                original=(folder/'latest.json').read_bytes()
                generate.write_feed('weekly',folder)
            self.assertEqual(original,(folder/'latest.json').read_bytes())
            self.assertEqual(json.loads((folder/'realtime.json').read_text())['kind'],'realtime')
            payload=json.loads(original)
            self.assertEqual(payload['model'],'local-rss-digest-v1')
            self.assertFalse(payload['web_search_enabled'])
            self.assertEqual(payload['articles'][0]['url'],article['url'])
            self.assertFalse(payload['structured_stories'][0]['structured_summary_available'])
            self.assertIn('English learning practice',payload['markdown'])
    def test_schedule_and_no_duplicate_daily(self):
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d)
            self.assertEqual(refresh.due_editions(dt.datetime(2026,12,13,7,59),folder),[])
            self.assertEqual(refresh.due_editions(dt.datetime(2026,12,13,8,0),folder),['daily'])
            self.assertEqual(refresh.due_editions(dt.datetime(2026,12,13,9,0),folder),['daily','weekly'])
            (folder/'latest.json').write_text('{"edition_date":"2026-12-13"}')
            self.assertEqual(refresh.due_editions(dt.datetime(2026,12,13,9,5),folder),['weekly'])
    def test_empty_sources_does_not_overwrite(self):
        with tempfile.TemporaryDirectory() as d:
            folder=Path(d); p=folder/'latest.json'; p.write_text('existing')
            with patch.object(generate,'collect_articles',return_value=([],[])):
                with self.assertRaises(RuntimeError): generate.write_feed('daily',folder)
            self.assertEqual(p.read_text(),'existing')
