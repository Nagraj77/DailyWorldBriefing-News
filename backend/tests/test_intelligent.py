import unittest, os, json
from unittest.mock import patch, Mock
from backend.intelligent import group_items, fallback, enrich, vocabulary

def row(i, title, publisher):
    return dict(id=i,title=title,rss_source=publisher,category='Economy',published_date='2026-12-13',url='https://example.org/'+i)

class IntelligentTests(unittest.TestCase):
    def test_group_candidates(self):
        a=row('A','European council approves bilateral trade agreement signing','One')
        b=row('B','European council approves bilateral trade agreement signing today','Two')
        c=row('C','Cricket team wins match','Three')
        groups=group_items([a,b,c]);self.assertEqual(len(groups),2)
        s=fallback(groups[0],1);self.assertEqual(s['source_article_ids'],['A','B']);self.assertEqual(s['source_comparison']['status'],'Not established')
        self.assertEqual(s['event_date'],'')
    def test_vocabulary_only_selected(self):
        self.assertEqual([v['word'] for v in vocabulary('The ratification and the tariffs')],['ratification','tariffs'])
    def test_no_api_default(self):
        with patch.dict(os.environ,{},clear=True), patch('backend.intelligent.requests.post') as post:
            self.assertEqual(enrich([]),0);post.assert_not_called()
    def test_mock_ai_rejects_unknown_refs_and_same_publisher(self):
        stories=[fallback([row('A','Bilateral agreement','One'),row('B','Agreement details','Two')],1)]
        result=[{'id':'S001','summary':'A reported development [R1].','differences':[{'refs':['R1','R2'],'detail':'Potential difference'},{'refs':['R1','R9'],'detail':'Invalid'},{'refs':['R1','R1'],'detail':'Invalid'}]}]
        response=Mock(status_code=200);response.json.return_value={'candidates':[{'content':{'parts':[{'text':json.dumps(result)}]}}]}
        with patch.dict(os.environ,{'DWB_ENABLE_FREE_AI':'true','GEMINI_API_KEY':'test','DWB_FREE_MODEL':'gemini-test'},clear=True),patch('backend.intelligent.requests.post',return_value=response):
            self.assertEqual(enrich(stories),1)
        self.assertEqual(len(stories[0]['source_comparison']['differences']),1)
        self.assertEqual(stories[0]['reporting_type'],'AI draft · RSS evidence only')
    def test_quota_fallback(self):
        stories=[fallback([row('A','Trade agreement','One')],1)]
        with patch.dict(os.environ,{'DWB_ENABLE_FREE_AI':'true','GEMINI_API_KEY':'test','DWB_FREE_MODEL':'gemini-test'},clear=True),patch('backend.intelligent.requests.post',return_value=Mock(status_code=429)):
            self.assertEqual(enrich(stories),0)
        self.assertFalse(stories[0]['structured_summary_available'])
