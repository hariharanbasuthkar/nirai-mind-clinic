{
const $=s=>document.querySelector(s),$$=s=>document.querySelectorAll(s);

if($('#rain')){
$('#rain').innerHTML=Array.from({length:90},(_,i)=>{const x=130+(i%15)*38,y=-30+Math.floor(i/15)*60+0;return [0,1].map(k=>`<path d="M${x+k*19-k*7} ${y+k*30+(k?60*3:0)}l-6 26"/>`).join('')}).join('');

const moods=[['tangled','Tangled','Everything knotted together? You can start with any end of it.'],['heavy','Heavy','That’s a lot to carry. You don’t have to explain it all at once.'],['foggy','Foggy','Hard to think or put into words? That’s enough to start with.'],['racing','Racing','When it won’t slow down, one small step counts. If you feel unsafe, call 14416 now.']];
$('#moods').innerHTML=moods.map(m=>`<button type="button" aria-pressed="false" data-m="${m[0]}">${m[1]}</button>`).join('');
$('#moods').onclick=e=>{const b=e.target.closest('button');if(!b)return;
  $$('#moods button').forEach(x=>x.setAttribute('aria-pressed',x===b));
  document.dispatchEvent(new CustomEvent('mood',{detail:b.dataset.m}));$('#reply').textContent=moods.find(m=>m[0]===b.dataset.m)[2]};

}
if($('#tabs')){
const needs=[
['Worry and panic','When your mind won’t stand down','Constant what-ifs, a racing heart, or avoiding places and people.','Working out the pattern, checking for physical causes such as thyroid problems, and learning what keeps the fear going.','Talking therapy such as CBT, medicine, or both.'],
['Low mood','When everything takes more effort','Feeling flat, tired or guilty, and losing interest in things you used to enjoy.','Understanding how long it’s lasted, what else is happening in your life, and whether you’re safe.','Talking therapy, medicine, and small steps back into routine.'],
['Sleep','When nights are the hardest part','Lying awake, waking too early, or sleeping long and still feeling worn out.','Looking at your sleep pattern, health, medicines, and any anxiety or low mood underneath.','CBT for insomnia is usually tried first. Treating an underlying cause matters too.'],
['Focus and ADHD','When your attention won’t cooperate','Unfinished tasks, lost things and restlessness, often since childhood.','A detailed history from childhood to now, and a check for other explanations such as poor sleep.','Practical strategies, therapy, and medicine for some people.'],
['Big mood swings','When the highs and lows take over','Stretches of very high energy and little sleep, or lows that stop you functioning.','Mapping your moods over time, often with help from someone who knows you well.','Mood-stabilising medicine, therapy, and a plan for early warning signs.'],
['Alcohol and drugs','When it’s become hard to stop','Using more than you meant to, or needing it to get through the day.','An honest talk without judgement. Stopping alcohol suddenly can be dangerous, so ask before you do.','A supervised plan to cut down or stop, medicine, and support to stay well.'],
['Someone I love','When you’re worried about them','Someone close has changed, withdrawn, or won’t accept help.','Talking through what you’ve seen, how to raise it, and what to do if things get worse.','Family guidance, and a gentle route into care for them.']];
const pages=['anxiety.html','depression.html','sleep.html','adhd.html','bipolar.html','alcohol-and-drugs.html','for-families.html'];
const tabs=$('#tabs');
tabs.innerHTML=needs.map((n,i)=>`<button type="button" role="tab" id="t${i}" aria-controls="panel">${n[0]}</button>`).join('');
const show=i=>{const n=needs[i];[...tabs.children].forEach((b,j)=>{b.setAttribute('aria-selected',j===i);b.tabIndex=j===i?0:-1});
  $('#panel').setAttribute('aria-labelledby','t'+i);
  $('#panel').innerHTML=`<h3>${n[1]}</h3><div><h4>It can look like</h4><p>${n[2]}</p></div><div><h4>A first visit covers</h4><p>${n[3]}</p></div><div><h4>What often helps</h4><p>${n[4]}</p></div><div class="acts"><a class="btn" href="book.html">Book a visit</a><a href="${pages[i]}">Read more about this</a></div>`};
tabs.onclick=e=>{const b=e.target.closest('button');if(b)show([...tabs.children].indexOf(b))};
tabs.onkeydown=e=>{const d={ArrowDown:1,ArrowRight:1,ArrowUp:-1,ArrowLeft:-1}[e.key];if(!d)return;e.preventDefault();
  const i=([...tabs.children].indexOf(document.activeElement)+d+needs.length)%needs.length;show(i);tabs.children[i].focus()};
show(0);
}
if($('#form')){
const form=$('#form'),nm=$('#nm'),ph=$('#ph'),send=$('#send');form.noValidate=true;
const chk=(el,ok,msg)=>{el.setAttribute('aria-invalid',!ok);$('#'+el.id+'E').textContent=ok?'':msg;return ok};
form.onsubmit=async e=>{e.preventDefault();if(send.disabled)return;
  const n=ph.value.replace(/\D/g,'').length;
  const a=chk(nm,nm.value.trim(),'Please add a name.'),b=chk(ph,n>=10&&n<=15,'Please add a phone number with at least 10 digits.');
  if(!a||!b)return (a?ph:nm).focus();
  const data=new URLSearchParams(new FormData(form));
  $('#sendE').textContent='';send.disabled=true;send.textContent='Sending…';
  try{
    const r=await fetch('/api/book',{method:'POST',headers:{'X-Requested-With':'fetch','Content-Type':'application/x-www-form-urlencoded'},body:data,signal:AbortSignal.timeout(20000)});
    if(!r.ok)throw Error(r.status);
    const v=k=>data.get(k).toLowerCase();
    $('#sum').textContent=`${nm.value.trim()}, ${ph.value.trim()}. Visit for: ${v('who')}. Meeting: ${v('how')}. Best time: ${v('when')}.`;
    form.hidden=true;form.reset();$('#done').hidden=false;$('#done').focus();
  }catch{$('#sendE').textContent='We couldn’t confirm that your request was sent. Your answers are still here, so please try again, or contact the clinic directly.'}
  finally{send.disabled=false;send.textContent='Request this visit'}};
$('#again').onclick=()=>{$('#done').hidden=true;form.hidden=false;nm.focus()};
}
}
// close the menu on Escape or an outside click
{const m=document.querySelector('.menu');document.addEventListener('click',e=>{if(!m.contains(e.target))m.open=false});document.addEventListener('keydown',e=>{if(e.key==='Escape'&&m.open){m.open=false;m.querySelector('summary').focus()}})}
