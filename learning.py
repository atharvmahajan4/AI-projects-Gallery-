import re
from urllib.parse import quote_plus
URLS=["aws.amazon.com/certification/certified-cloud-practitioner/","learn.microsoft.com/en-us/credentials/certifications/azure-fundamentals/","learn.microsoft.com/en-us/credentials/certifications/data-analyst-associate/","www.freecodecamp.org/learn/","www.coursera.org/professional-certificates/google-data-analytics","www.coursera.org/professional-certificates/google-project-management","www.coursera.org/professional-certificates/google-digital-marketing-ecommerce","www.coursera.org/professional-certificates/google-ux-design","www.coursera.org/professional-certificates/google-cybersecurity","www.coursera.org/professional-certificates/meta-back-end-developer","www.coursera.org/professional-certificates/meta-front-end-developer","developers.google.com/machine-learning/crash-course","cs50.harvard.edu/python/","cs50.harvard.edu/sql/","www.kaggle.com/learn","learn.microsoft.com/en-us/training/","www.coursera.org/professional-certificates/ibm-machine-learning"]
NAMES=['AWS Certified Cloud Practitioner','Microsoft Azure Fundamentals (AZ-900)','Power BI Data Analyst (PL-300)','freeCodeCamp curriculum','Google Data Analytics','Google Project Management','Google Digital Marketing & E-commerce','Google UX Design','Google Cybersecurity','Meta Back-End Developer','Meta Front-End Developer','Google Machine Learning Crash Course','Harvard CS50 Python','Harvard CS50 SQL','Kaggle Learn','Microsoft Learn','IBM Machine Learning']
URLS.append("aws.amazon.com/training/digital/aws-cloud-practitioner-essentials/")
NAMES.append("AWS Cloud Practitioner Essentials")
TRACKS={}
def track(names,terms,course,credential,project):
    for name in names.split('|'):
        TRACKS[name]=(terms,course,credential,project)

track('Backend Developer|Software Engineer|Python Developer|Java Developer|API Developer|Full Stack Developer|MERN Developer|Node.js Developer|Software Intern|Backend Intern|SDE|Django Developer|Spring Boot Developer|Web Developer|Software Development Engineer','Python|SQL|Git|REST|Testing|Docker',12,9,'Build a small API with tests and publish its setup instructions.')
track('Frontend Developer|Frontend Intern|React Developer|Angular Developer|Vue Developer|JavaScript Developer|UI Developer|Web Designer|Next.js Developer','HTML|CSS|JavaScript|Accessibility|Git',3,10,'Build a responsive page and test keyboard navigation.')
track('Cloud Engineer|Cloud Intern|AWS Engineer|Cloud Architect|Solutions Architect|Cloud Support Engineer|Cloud Consultant|Cloud Administrator|DevOps Engineer|DevOps Intern|Site Reliability Engineer|Platform Engineer|Infrastructure Engineer|Linux Administrator|Systems Administrator|Kubernetes Engineer|Cloud Operations Engineer|Network Engineer','AWS|Linux|Networking|Docker|Terraform',15,0,'Document a deployment with monitoring, access controls and a cost estimate.')
track('Azure Engineer|Azure Administrator|Azure Cloud Architect|Azure DevOps Engineer','Azure|Networking|Linux|Terraform',15,1,'Draw an Azure network and explain each access rule.')
track('Data Analyst|Data Analytics Intern|Business Analyst|Business Intelligence Analyst|BI Developer|Reporting Analyst|Power BI Developer|SQL Developer|Database Administrator|Data Engineer|Analytics Engineer|ETL Developer|Product Analyst|Operations Analyst|Marketing Analyst|Financial Analyst|Risk Analyst|Sales Analyst|Supply Chain Analyst|Research Analyst|HR Analyst|Business Intelligence Developer|Data Engineer Intern','SQL|Excel|Power BI|Python|Statistics',13,4,'Analyse a public dataset and publish a dashboard with three findings.')
track('ML Engineer|AI Engineer|AI Intern|Data Scientist|Data Science Intern|Machine Learning Engineer|NLP Engineer|Computer Vision Engineer|Generative AI Engineer|AI Researcher|Research Scientist|MLOps Engineer|Deep Learning Engineer|Applied Scientist|Bioinformatics Analyst','Python|Pandas|Machine Learning|Statistics|NumPy',11,16,'Compare a baseline with a trained model on held-out data.')
track('Security Engineer|Cybersecurity Analyst|SOC Analyst|Cloud Security Engineer|Information Security Analyst|Security Analyst|Cybersecurity Intern|Network Security Engineer|Security Consultant|Application Security Engineer','Linux|Networking|Cybersecurity|Python',15,8,'Write an incident review using sample logs and recommend preventive controls.')
track('Product Manager|Project Manager|Program Manager|Scrum Master|Product Owner|Project Coordinator|Operations Manager|Associate Product Manager|Management Consultant|Business Consultant|Product Intern','Agile|Strategy|Communication|Leadership|Analytics',15,5,'Publish a project brief with milestones, risks and a success metric.')
track('UX Designer|UI Designer|UI/UX Designer|Product Designer|UX Researcher|Interaction Designer|UX Intern|Graphic Designer','Figma|Research|Accessibility|Prototyping',3,7,'Create a prototype and document changes made after user testing.')
track('SEO Analyst|Marketing Manager|Digital Marketing Specialist|Social Media Manager|Growth Marketer|Content Marketer|E-commerce Manager|Marketing Intern|SEO Specialist|Brand Manager','SEO|Marketing|Analytics|Strategy',15,6,'Design a campaign with a target audience, budget and measurement plan.')

def recommend(text,role,gaps,level,has):
    profile=TRACKS.get(role)
    missing=list(dict.fromkeys(gaps))
    if not profile and not missing:return []
    topic=missing[0] if missing else role
    course,cert,project=profile[1:] if profile else (15,None,'Build a small project that demonstrates the target skill.')
    specific={'SQL':13,'Python':12,'Pandas':14,'Machine Learning':11,'HTML':3,'CSS':3,'JavaScript':3,'Power BI':15,'Azure':15,'AWS':17}
    course=specific.get(topic,course)
    if (missing and topic not in specific) or (course==15 and topic not in ('Azure','Power BI')):course=None
    if role in ('Power BI Developer','BI Developer') or (cert==4 and topic=='Power BI'):cert=2
    items=[]
    if course is None:
        title='Find courses on '+topic
        url='https://www.coursera.org/search?query='+quote_plus(topic)
        cost='Course search · fees vary'
    else:
        title=NAMES[course]
        url='https://'+URLS[course]
        cost='Free learning · certificate terms vary' if course!=17 else 'AWS training · check delivery options'
    items.append(dict(title=title,url=url,cost=cost,why=('First term to verify in your resume: '+topic if missing else 'Optional practice for '+role)+'. Check the syllabus before enrolling.'))
    if cert is not None and not has(text,NAMES[cert]) and not (cert==1 and has(text,'AZ-900')) and not (cert==2 and has(text,'PL-300')):
        items.append(dict(title=NAMES[cert],url='https://'+URLS[cert],cost='Certification · paid exam' if cert<3 else 'Coursera professional certificate · fees may apply',why='Optional foundation for the '+role+' track. Compare with actual job requirements first.'))
    return {'items':items,'project':project,'level':level}
