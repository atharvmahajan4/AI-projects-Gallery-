import re

GROUPS = {
    'Backend Developer':'Python|Java|Node.js|SQL|REST|Docker|PostgreSQL|Go',
    'Frontend Developer':'HTML|CSS|JavaScript|TypeScript|React|Vue|Angular|Accessibility',
    'Data Analyst':'SQL|Excel|Python|Tableau|Power BI|Statistics|Pandas',
    'Cloud Engineer':'AWS|Azure|GCP|Linux|Terraform|Networking|Docker|Kubernetes',
    'ML Engineer':'Python|PyTorch|TensorFlow|Scikit-learn|SQL|Pandas|NumPy',
    'Software Engineer':'Git|DSA|Testing|SQL|Java|C++|Python|System Design',
    'DevOps Engineer':'CI/CD|Docker|Kubernetes|Terraform|Linux|AWS|Jenkins',
    'Product Manager':'Analytics|Roadmap|Agile|A/B testing|Research|Strategy|SQL'
}
from learning import TRACKS, recommend
for name,profile in TRACKS.items():GROUPS.setdefault(name,profile[0])
TERMS=sorted(set('|'.join(GROUPS.values()).split('|')+'Flask|FastAPI|Django|MongoDB|Redis|MySQL|Figma|Spark|C#|Rust|Next.js|Spring Boot|GraphQL|Communication|Leadership|Sales|Marketing|SEO|Accounting|Finance|R|Tableau|Excel|Salesforce|SAP|GitHub|ETL|PowerPoint|JavaScript|React Native|Kotlin|Swift|PHP|Android|NLP|Machine Learning|Cybersecurity|Bash|Data Analysis'.split('|')))
def has(s,k):
    return bool(re.search(r'(?<![\w+#])'+re.escape(k)+r'(?![\w+#])',s,re.I))

def score(t,role,jd,level='Fresher'):
    role=next((k for k in GROUPS if k.casefold()==role.casefold()),role)
    wanted=[k for k in TERMS if has(jd,k)]
    present=[k for k in TERMS if has(t,k)]
    hits=[k for k in wanted if k in present]
    gaps=[k for k in wanted if k not in hits]
    checks=[]
    def add(name,points,values,tip):
        passed=sum(bool(v) for v in values)
        checks.append(dict(name=name,points=round(points*passed/len(values)),maximum=points,
                           reason=f'{passed} of {len(values)} checks',tip=tip))
    add('Contact',10,[re.search(r'\S+@\S+\.\w+',t),re.search(r'(?<!\d)(?:\d[ -]?){10,13}(?!\d)|linkedin\.com|github\.com',t,re.I)],'Include an email and phone or professional profile.')
    add('Sections',20,[re.search(r'(?im)^\s*(?:[•#*-]+\s*)?(?:'+x+r')\b',t) for x in ['education|academics|qualifications','(?:technical )?skills|technologies','(?:work |professional )?experience|employment|internships?|projects?','summary|profile|certifications?|achievements?|awards?|objective']],'Use clear headings for education, skills, work or projects, and a profile or achievements.')
    verbs=re.findall(r'\b(built|developed|led|reduced|grew|managed|designed|delivered|implemented|deployed|created|optimized|improved|increased|automated|analysed|analyzed|launched|maintained|tested|supported|trained)\b',t,re.I)
    metrics=re.findall(r'\d[\d,.]*\s*(?:%|x\b|users|customers|requests|orders|records|hours|clients|seconds|ms\b|students|teams|projects|reports|sales)',t,re.I)
    add('Evidence',30,[len(verbs)>=1,len(verbs)>=3,len(metrics)>=1,len(metrics)>=2],'Use action verbs in at least three places and two verifiable measures of impact.')
    add('Readability',15,[len(t.split())>=80,len(t.split())<=900,len(t.splitlines())>=6],'Check the extracted text for line breaks and aim for 80–900 words.')
    add('Timeline',10,[re.search(r'\b(?:19|20)\d\d\b',t)],'Include dates for education or experience.')
    add('Skills',15,[len(present)>=n for n in (1,3,5)],'List relevant tools explicitly. This check recognises up to five catalogue skills.')
    good=[c['name']+' passes all checks.' for c in checks if c['points']==c['maximum']]
    bad=[c for c in checks if c['points']<c['maximum']]
    skills=', '.join(present[:4]) or 'your main project'
    ranks=sorted(((sum(k in present for k in v.split('|')),r) for v,r in {v:r for r,v in reversed(list(GROUPS.items()))}.items()),key=lambda pair:-pair[0])
    role_terms=GROUPS.get(role,'').split('|') if role in GROUPS else []
    return dict(learning=recommend(t,role,gaps+[k for k in role_terms if k not in present],level,has),atsScore=sum(c['points'] for c in checks),checks=checks,
        match=round(100*len(hits)/len(wanted)) if wanted else None,hits=hits,missingSkills=gaps,
        roleIdeas=[f'{r} · {n} shared terms' for n,r in ranks if n][:3],
        explore=[k for k in role_terms if k not in present][:5],
        summary=f'{len(t.split())} words, {len(present)} recognised skills · impact markers: {len(metrics)}. Review the evidence below.',
        strengths=good,weaknesses=[c['name']+' needs review.' for c in bad],
        suggestions=[c['tip'] for c in sorted(bad,key=lambda c:c['points']-c['maximum'])],
        interviewQuestions=[f'How did you apply {skills} in a project?', 'Which trade-off did you make and why?', 'How did you validate the outcome?'])
