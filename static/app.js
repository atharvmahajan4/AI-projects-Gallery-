const $=id=>document.getElementById(id), key='resumegenius_history_v1'
let current, signed=false, prior
function note(s){$('notice').textContent=s;if(s)$('notice').scrollIntoView({block:'nearest'})}
function on(id,fn){$(id).onclick=async()=>{
 const b=$(id);b.disabled=true
 try{note('');await fn()}catch(e){if($('drawer').open)$('scope').textContent=e.message;else note(e.message)}
 finally{b.disabled=false}
}}
async function api(path,fields,method='POST'){
 const headers={'X-Studio':'1'}
 let body
 if(fields){
  if(path==='history'){headers['Content-Type']='application/json';body=JSON.stringify(fields)}
  else{body=new FormData();for(const [k,v] of Object.entries(fields))body.append(k,v)}
 }
 const r=await fetch('/api/'+path,{method,body,headers})
 if(r.ok&&path==='document')return r.blob()
 const d=await r.json().catch(()=>null)
 if(!r.ok||!d)throw Error(d?.error||'Service unavailable. Try again shortly.')
 return d
}
function local(){try{return JSON.parse(localStorage.getItem(key)||'[]')}catch{return []}}
function download(blob,name){
 const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=name;a.click()
 setTimeout(()=>URL.revokeObjectURL(a.href),5000)
}
function count(){$('count').textContent=$('resume').value.length.toLocaleString()+' / 18,000 characters'}
$('resume').oninput=count;count()
on('theme',()=>{document.body.classList.toggle('dark');localStorage.setItem('rg-dark',document.body.classList.contains('dark'))})
try{document.body.classList.toggle('dark',localStorage.getItem('rg-dark')==='true')}catch{}
on('clear',()=>{$('resume').value='';$('file').value='';count()})
async function upload(f){
 if(!f||$('resume').disabled||$('run').disabled)return
 if(f.size>10*1024*1024)return note('Choose a file under 10 MB.')
 if($('resume').value&&!confirm('Replace your current resume text?'))return
 $('run').disabled=$('resume').disabled=true;note('Reading document…')
 try{$('resume').value=(await api('extract',{resume_file:f})).text;count();note('Check the extracted text before reviewing.')}
 catch(e){note(e.message)}
 finally{$('run').disabled=$('resume').disabled=false;$('file').value=''}
}
$('file').onchange=e=>upload(e.target.files[0])
$('drop').ondragover=e=>e.preventDefault()
$('drop').ondrop=e=>{e.preventDefault();upload(e.dataTransfer.files[0])}
function resume(){if(!$('resume').value.trim())throw Error('Add your resume text first.');return $('resume').value}
on('doc',async()=>download(await api('document',{text:resume()}),'resume.docx'))
on('format',()=>{$('format').textContent=document.body.classList.toggle('modern')?'Modern PDF style':'Classic PDF style'})
on('pdf',()=>{$('sheet').textContent=resume();document.body.classList.add('paper');window.print()})
window.onafterprint=()=>document.body.classList.remove('paper')
on('print',()=>{document.body.classList.remove('paper');window.print()})
on('txt',()=>download(new Blob([$('report').innerText],{type:'text/plain'}),'review.txt'))
on('run',async()=>{
 const ai=$('ai').checked
 const fields={level:$('level').value,resume_text:resume(),role:$('role').value,jd:$('jd').value,ai:ai?'yes':'no'}
 note('Checking your resume…')
 for(const id of ['role','jd','resume','clear','ai'])$(id).disabled=true
 const enabled=$('ai').dataset.enabled
 try{
 const data=await api('analyze',fields)
 show(data,false)
 if(ai&&!data.ai)note('AI feedback unavailable. Your full rules-based review is ready.')
 }finally{for(const id of ['role','jd','resume','clear'])$(id).disabled=false;$('ai').disabled=enabled==='no'}
})
$('ai').dataset.enabled=$('ai').disabled?'no':'yes'
function el(parent,tag,text,cls){
 const n=document.createElement(tag);if(text!=null)n.textContent=text
 if(cls)n.className=cls;parent.append(n);return n
}
function show(d,saved){
 prior=current;current=d;note('')
 $('results').hidden=false;$('studio').hidden=true;$('save').hidden=saved
 const root=$('report');root.replaceChildren()
 el(root,'div',d.ai?'RULES + GEMINI FEEDBACK':d.checks?'RULES-BASED REVIEW':'LEGACY REPORT','eyebrow')
 el(root,'h1',d.role||'Resume review')
 learningPlan(root,d.learning)
 const grid=el(root,'div',null,'layout')
 const a=el(grid,'article');el(a,'h2',d.checks?'Readiness · out of 100':'Previous ATS estimate')
 const ring=el(a,'div',null,'ring');ring.style.setProperty('--pct',Number(d.atsScore)+'%');el(ring,'b',d.atsScore)
 el(a,'p',d.summary)
 if(prior?.checks&&d.checks&&prior!==d)el(a,'strong','Change from last viewed report: '+(d.atsScore-prior.atsScore)+' points')
 if(d.checks){
 const b=el(grid,'article');el(b,'h2','Score breakdown')
 for(const c of d.checks){
 const line=el(b,'details');el(line,'summary',c.name+' · '+c.points+'/'+c.maximum);el(line,'small',c.reason+'. '+c.tip)
 const bar=el(b,'progress');bar.max=c.maximum;bar.value=c.points;bar.setAttribute('aria-label',c.name)
 }
 const match=el(grid,'article');el(match,'h2',d.match==null?'Job comparison':'Keyword match · '+d.match+'%')
 el(match,'p',d.match==null?'Add a job post with recognised skills for a match percentage.':'Found: '+(d.hits.join(', ')||'None'))
 if(d.match!=null)el(match,'p','Not found: '+(d.missingSkills.join(', ')||'No gaps detected')+'. Include only skills you have.')
 el(match,'small','Exact terms from a limited skills list. This is not a hiring prediction.')
 }
 for(const [k,title] of Object.entries({roleIdeas:'Roles to explore',explore:'Role topics to check',suggestions:'Next edits',strengths:'What works',weaknesses:'Review closely',interviewQuestions:'Interview practice',...(!d.checks?{missingSkills:'Missing skills'}:{})})){
 if(!d[k]?.length)continue
 const card=el(grid,'article');el(card,'h2',title)
 const list=el(card,'ul');for(const x of d[k])el(list,'li',x)
 }
 $('coach').hidden=saved||!$('ai').checked;setupTask();window.scrollTo(0,0)
}
on('back',()=>{$('results').hidden=true;$('studio').hidden=false;window.scrollTo(0,0)})
function setupTask(){
 const t=$('task').value
 $('context').value=t==='interview'?(current.interviewQuestions?.[0]||'')+'\nMy answer: ':''
 $('context').hidden=['letter','plan'].includes(t)
 $('context').placeholder=t==='rewrite'?'Paste one original bullet':'Enter a question and answer'
 $('hint').textContent={rewrite:'Compare the suggestion with your original. Verify every fact before copying.',letter:'Uses your resume, role and job post. Check the draft before sending.',plan:'Build a four-week plan from the target role and gaps.',interview:'Edit the question and add your answer for feedback.'}[t]
 $('answer').textContent=''
}
$('task').onchange=setupTask
on('ask',async()=>{
 const task=$('task').value
 let context=$('context').value
 if(task==='letter')context=[$('role').value,resume(),$('jd').value].join('\n')
 if(task==='plan')context=[current.role,...current.missingSkills,...current.explore].join(' ')
 if(context.trim().length<5)throw Error('Add more detail or choose a target role.')
 $('answer').textContent='Working…'
 try{const d=await api('coach',{task,context});if(task===$('task').value)$('answer').textContent=d.result.join('\n\n')}
 catch(e){$('answer').textContent=e.message}
})
function account(value){
 signed=value;$('google').hidden=value;$('out').hidden=!value
 $('save').textContent=value?'Save to cloud':'Save on device'
}
on('save',async()=>{
 const report={date:new Date().toLocaleString(),fileName:current.role||'Resume review',atsScore:current.atsScore,data:current}
 if(!confirm('Save feedback, which may contain personal details, '+(signed?'in your cloud account':'in this browser')+'? The latest 20 reports are kept.'))return
 if(signed)await api('history',{report})
 else localStorage.setItem(key,JSON.stringify([report,...local()].slice(0,20)))
 note('Report saved.')
})
async function historyList(){
 const entries=signed?await api('history',null,'GET'):local()
 $('scope').textContent=(signed?'Google account':'This browser')+' · '+entries.length+' reports. Open two to compare scores.'
 $('entries').replaceChildren()
 for(const e of entries)el($('entries'),'button',e.fileName+' · '+e.atsScore+'/100 · '+e.date).onclick=()=>{$('drawer').close();show(e.data,true)}
}
on('history',async()=>{await historyList();$('drawer').showModal()})
on('close',()=>$('drawer').close())
on('erase',async()=>{
 if(!confirm('Delete all reports in this history?'))return
 if(signed)await api('history',null,'DELETE');else localStorage.removeItem(key)
 await historyList()
})
on('out',async()=>{await api('history',{action:'logout'});location.reload()})
account(false)
const client=document.body.dataset.client
if(client){
 const script=document.createElement('script')
 script.src='https://accounts.google.com/gsi/client'
 script.onload=()=>{
 google.accounts.id.initialize({client_id:client,callback:async r=>{
 try{await api('history',{action:'login',credential:r.credential});account(true);note('Signed in. Open History to see cloud reports.')}
 catch{note('Could not sign in. Retry Google sign-in.')}
 }})
 google.accounts.id.renderButton($('google'),{theme:'outline',size:'medium'})
 }
 script.onerror=()=>note('Google sign-in unavailable. Browser history is still available.')
 document.head.append(script)
 api('history',null,'GET').then(()=>account(true)).catch(()=>{})
}

function learningPlan(root,plan){
 if(!plan?.items?.length)return
 const box=el(root,'article',null,'learning')
 el(box,'div',plan.level+' · LEARNING PLAN','eyebrow')
 el(box,'h2','What to learn next')
 const row=el(box,'div',null,'layout')
 for(const item of plan.items){
  const panel=el(row,'div')
  el(panel,'small',item.cost)
  const link=el(panel,'a',item.title+' ↗')
  if(/^https:\/\//.test(item.url)){link.href=item.url;link.target='_blank';link.rel='noopener noreferrer'}
  el(panel,'p',item.why)
 }
 const stage={Internship:'Start with a guided exercise, then share your first portfolio piece.',Fresher:'Build a portfolio example before paying for a credential.',Experienced:'Skip familiar lessons and document a measurable improvement.'}
 el(box,'strong',stage[plan.level]||'Practice task')
 el(box,'p',plan.project)
}
