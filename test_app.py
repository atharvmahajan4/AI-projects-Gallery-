import unittest,io
from unittest.mock import patch
from docx import Document
import app

class Tests(unittest.TestCase):
    def setUp(self):
        self.c=app.app.test_client()
        self.t='Projects\nBuilt Python API for 500 users\nSkills\nSQL Python\nEducation\n2025'
    def review(self,**data):
        return self.c.post('/api/analyze',data={'resume_text':self.t,**data})
    def test_length(self):
        for t in ('','x'*18001):
            self.assertEqual(self.review(resume_text=t).status_code,400)
    def test_match(self):
        r=self.review(jd='Python Python Java SQL AWS').json
        self.assertEqual(r['match'],50)
        self.assertEqual(r['atsScore'],sum(x['points'] for x in r['checks']))
        self.assertIsNone(self.review().json['match'])
    def test_word(self):
        d=Document()
        d.add_paragraph('Original content only')
        b=io.BytesIO()
        d.save(b)
        b.seek(0)
        self.assertEqual(self.review(resume_file=(b,'x.docx'),jd='Python').json['match'],100)
        r=self.c.post('/api/document',data={'text':self.t})
        self.assertIn('Built Python',Document(io.BytesIO(r.data)).paragraphs[1].text)
    @patch.object(app,'GEMINI_API_KEY','mock')
    @patch.object(app.requests,'post')
    def test_model(self,post):
        for value in ['87','{"atsScore":150}','invalid']:
            post.return_value.json.return_value={'candidates':[{'content':{'parts':[{'text':value}]}}]}
            d=self.review(ai='yes').json
            self.assertFalse(d['ai'])
            self.assertEqual(d['atsScore'],self.review().json['atsScore'])
    def test_upload(self):
        self.assertEqual(self.c.post('/api/extract',data={'resume_file':(io.BytesIO(b'bad'),'bad.pdf')}).status_code,400)
    def test_history(self):
        self.assertIn(self.c.get('/api/history',headers={'X-Studio':'1'}).status_code,[401,503])
    def test_learning(self):
        from scoring import GROUPS
        for role in GROUPS:
            d=self.review(role=role,level='Internship').json
            self.assertEqual(d['learning']['level'],'Internship')
            self.assertTrue(d['learning']['items'][0]['url'].startswith('https://'))
        d=self.review(role='Cloud Engineer',resume_text=self.t+' AWS Certified Cloud Practitioner').json
        self.assertEqual(len(d['learning']['items']),1)
        self.assertIn('sql',self.review(role='Custom',jd='SQL',resume_text='example '*10).json['learning']['items'][0]['url'])
