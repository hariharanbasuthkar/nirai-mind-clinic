"""Builds the site. Put the clinic's details in src/site.json, then run:  python src/build.py
Anything left empty shows as a yellow placeholder, and search engines are told not to list the site yet."""
import json, re, html, math, pathlib
import more
SRC = pathlib.Path(__file__).resolve().parent; OUT = SRC.parent
SITE = json.loads((SRC/'site.json').read_text(encoding='utf-8'))
E = html.escape
def ph(k, label): return f'<span class="ph" data-f="{k}">{label}</span>'

NAV = [('conditions.html','What we help with'),('first-visit.html','First visit'),('doctor.html','The doctor'),('fees.html','Visits and fees'),('guides.html','Guides'),('contact.html','Find us')]
MORE = [('treatments.html','How treatment works'),('video-visits.html','Video visits'),('faq.html','Questions'),('urgent.html','Urgent help'),('privacy.html','Privacy')]
BOOK = '<a class="btn" href="book.html">Book a visit</a>'

# ------------------------------------------------------------- one-line drawings
def line(f, n=700):
    return 'M' + 'L'.join('%.1f %.1f' % f(i/n) for i in range(n+1))
P = math.pi*2
ART = {
 'anxiety': line(lambda u:(160+math.sin(u*P*7+.4)*62+math.sin(u*P*17)*20, 100+math.sin(u*P*9+1.3)*46+math.cos(u*P*13)*16)),
 'depression': line(lambda u:(24+u*2.2*136, 44+96*(u*2.2)**3) if u<.4545 else (160+math.sin((u-.4545)*P*5.5)*(20+70*(u-.4545)), 140+16*(1-math.cos((u-.4545)*P*7.3))/2)),
 'sleep': 'M196 38A66 66 0 1 0 222 138A54 54 0 1 1 196 38',
 'adhd': line(lambda u:(38+u*244+math.sin(u*P*9)*(20+9*math.sin(u*P*2.3)), 100+math.sin(u*P*1.4+.6)*44+math.cos(u*P*9)*(20+9*math.sin(u*P*2.3)))),
 'else': 'M116 74C116 34 204 34 204 80C204 112 160 108 160 138M160 164v1',
 'bipolar': line(lambda u:(10+u*300, 100-math.sin(u*P*2)*66)),
 'alcohol-and-drugs': line(lambda u:(160+math.cos(u*P*6)*(58+7*math.sin(u*P*5.17)), 100+math.sin(u*P*6)*(58+7*math.cos(u*P*4.3)))),
 'for-families': line(lambda u:(160+math.sin(u*P)*104, 100+math.sin(u*P*2)*52)),
}
def art(k): return f'<svg viewBox="0 0 320 200" aria-hidden="true"><path d="{ART[k]}" fill="none" stroke="#ffb52e" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/></svg>'

# ------------------------------------------------------------- shared pieces
def ul(items, c='plainl'): return f'<ul class="{c}">' + ''.join(f'<li>{i}</li>' for i in items) + '</ul>'
def qa(items): return ''.join(f'<details{" open" if n==0 else ""}><summary>{q}</summary><p>{a}</p></details>' for n,(q,a) in enumerate(items))
def rows(items): return '<div class="rows">' + ''.join(f'<div><h3>{a}</h3><p>{b}</p></div>' for a,b in items) + '</div>'
def band(inner, c=''): return f'<section class="band {c}"><div class="in">{inner}</div></section>\n'
def top(h, p, scene=None, crumb='', acts=''):
    if scene: return f'<section class="top"><div id="person" data-scene="{scene}" aria-hidden="true"></div><div class="in"><div class="txt">{crumb}<h1>{h}</h1><p>{p}</p>{acts}</div></div></section>\n'
    return f'<section class="top plain"><div class="in"><div class="txt">{crumb}<h1>{h}</h1><p>{p}</p>{acts}</div></div></section>\n'
def nxt(h='Ready when you are.', p='Ask for a time. A name and a number are enough.'):
    return f'<section class="band next"><div class="in"><div><h2>{h}</h2><p>{p}</p></div>{BOOK}</div></section>\n'
URGENT = '<p>Call <a href="tel:14416">Tele-MANAS 14416</a> (free, 24 hours). In danger now, <a href="tel:112">call 112</a>.</p>'

# ------------------------------------------------------------- conditions
C = [
 dict(id='anxiety', nav='Worry and panic', h='When your mind won’t stand down', p='Anxiety is the body’s alarm going off too often, too loudly, or for too long. It’s common, and it can be treated.',
  signs=['Worry that’s hard to switch off, even when things are fine','A racing heart, tight chest, shaking or an upset stomach','Sudden waves of panic that usually peak within minutes','Avoiding places, people or tasks in case the feeling comes back','Trouble sleeping or concentrating, or feeling constantly on edge'],
  soon=['You’re having thoughts of ending your life or hurting yourself','You can’t eat, sleep, work or leave home because of fear','You’re using alcohol or pills to get through the day'],
  extra='Chest pain or breathlessness that is new, severe or doesn’t settle needs emergency care first. Don’t assume it’s panic.',
  treat=[('Talking therapy','Cognitive behavioural therapy (CBT) helps you notice what feeds the fear, then face it in small, planned steps.'),('Medicine','Certain antidepressants also treat anxiety. They usually take a few weeks to help, and some people feel more unsettled at first.'),('Checking your health','Thyroid problems, some medicines and too much caffeine can look like anxiety, so the doctor may suggest tests.')],
  now=['Breathe out for longer than you breathe in, for a minute or two','Cut back on caffeine, especially after midday','Write the worry down, with one small thing you could do about it','Go back to avoided places gradually rather than all at once'],
  faq=[('Can a panic attack harm me?','It feels frightening, but a panic attack itself isn’t usually dangerous. Because the symptoms overlap with heart and breathing problems, get a first or unusual attack checked.'),('Will I need medicine for life?','Many people don’t. Your doctor will review how you’re doing, and any stopping is planned and gradual.')]),
 dict(id='depression', nav='Low mood', h='When everything takes more effort', p='Depression is more than a bad week. It changes how you sleep, think and feel, and it isn’t a weakness or a choice.',
  signs=['Feeling low, empty or irritable most of the day, for two weeks or more','Losing interest in things you used to enjoy','Sleeping or eating much more, or much less','Feeling tired, slowed down, guilty or worthless','Finding it hard to think, decide or get started'],
  soon=['You’re having thoughts of death or suicide, or have made a plan','You’ve stopped eating, drinking or getting out of bed','You’re hearing or believing things that others don’t'],
  extra='',
  treat=[('Talking therapy','CBT and similar therapies help you loosen harsh patterns of thought and rebuild your days. For milder depression, this may be enough.'),('Medicine','Antidepressants can take several weeks to work fully. Under-25s in particular need closer follow-up for suicidal thoughts at the start.'),('Rebuilding routine','Small, planned activities, movement, regular sleep and contact with people are part of treatment, not an afterthought.')],
  now=['Pick one small task a day and count it when it’s done','Get up at the same time, even after a bad night','Tell one person how it’s really been','Hold off on big decisions until you’re steadier, if you can'],
  faq=[('Are antidepressants addictive?','They don’t cause cravings the way alcohol or nicotine can. Stopping suddenly can cause unpleasant symptoms, so your doctor will help you reduce slowly.'),('What if I’ve felt like this for years?','It’s still worth coming. Long-lasting low mood can be treated too, and it helps the doctor to know how long it’s been.')]),
 dict(id='sleep', nav='Sleep', h='When nights are the hardest part', p='Poor sleep wears down everything else. Often there’s a reason for it, and a treatment that doesn’t rely on sleeping pills.',
  signs=['Lying awake for long stretches, or waking far too early','Dreading bedtime, or watching the clock','Feeling worn out, foggy or short-tempered in the day','Sleeping long hours and still not feeling rested','Relying on alcohol or tablets to fall asleep'],
  soon=['You feel sleepy while driving or using machinery','You’re sleeping very little but feel full of energy','Someone has noticed you stop breathing or gasp in your sleep'],
  extra='',
  treat=[('CBT for insomnia','Usually the first choice for long-term insomnia. It resets the link between bed and sleep, and retrains your timing.'),('Treating the cause','Anxiety, low mood, pain, some medicines and sleep apnoea can all break sleep. Treating them often helps the nights.'),('Medicine','Sleeping tablets can help for a short time in some situations. They can cause dependence, so they need a clear plan.')],
  now=['Keep the same wake-up time every day','If you’re awake and frustrated, get up and do something quiet in low light','Keep the bed for sleep and sex, not work or scrolling','Get daylight early in the day'],
  faq=[('How much sleep do I need?','Most adults do best with about seven to nine hours. How you function in the day matters as much as the number.'),('Should I stop my sleeping tablets before I come?','No. Stopping some of them suddenly can be unsafe. Bring them with you, and you can plan it together.')]),
 dict(id='adhd', nav='Focus and ADHD', h='When your attention won’t cooperate', p='ADHD isn’t laziness or a lack of willpower. It starts in childhood, though many people only find out as adults.',
  signs=['Starting many things and finishing few','Losing track of time, belongings or conversations','Feeling restless, or talking and acting before thinking','Putting things off until the pressure is unbearable','Having been this way since childhood, at home and at school or work'],
  soon=['You’re having thoughts of hurting yourself','Your focus has changed suddenly rather than being lifelong','You’re at risk of losing work, studies or relationships over it'],
  extra='',
  treat=[('A careful assessment','There’s no single scan or blood test. The doctor looks at your history, school years and daily life, and checks for other causes.'),('Practical strategies','Coaching and therapy build systems for time, planning and emotions that suit the way your mind works.'),('Medicine','Stimulant and non-stimulant medicines help many people. Pulse, blood pressure, sleep and appetite are checked along the way.')],
  now=['Put everything in one list, not five','Work in short bursts, with a timer and a real break','Make the first step tiny: open the file, find the shoes','Keep keys, phone and wallet in one place by the door'],
  faq=[('What should I bring?','Old school reports if you have them, and the name of someone who knew you as a child. Come even if you have neither.'),('Could it be something else?','Yes. Poor sleep, anxiety, low mood and thyroid problems can all affect focus, which is why a full assessment matters.')]),
 dict(id='bipolar', nav='Big mood swings', h='When the highs and lows take over', p='Everyone has ups and downs. Bipolar disorder brings distinct spells of high and low mood that last days or weeks and disrupt life.',
  signs=['Spells of unusual energy, confidence or irritability','Needing very little sleep without feeling tired','Racing thoughts, fast speech, or risky spending and decisions','Spells of deep low mood, often lasting longer than the highs','Other people noticing you’re “not yourself”'],
  soon=['You’ve barely slept for several nights and feel wired','You’re hearing or believing things that others don’t','You’re taking risks with money, safety or sex that aren’t like you','You’re having thoughts of suicide'],
  extra='',
  treat=[('Mood-stabilising medicine','Lithium and some other medicines lower the chance of further episodes. Several need regular blood tests.'),('Therapy and routine','Learning your early signs, and protecting sleep and daily rhythm, helps you act before an episode builds.'),('A plan for bad days','You agree in advance who to call, what helps, and what you’d want if you became unwell.')],
  now=['Keep a simple daily note of mood and sleep','Protect your sleep, especially when life gets exciting or stressful','Ask someone you trust to tell you when they notice a change','Don’t stop medicine because you feel well. Talk to your doctor first'],
  faq=[('Are mood swings always bipolar disorder?','No. Stress, hormones, sleep loss, trauma and other conditions can cause them. The pattern over time is what helps tell them apart.'),('What if I’m planning a pregnancy?','Tell your doctor early. Some medicines, valproate in particular, can seriously harm a developing baby. Don’t stop on your own, as there are safer ways to plan.')]),
 dict(id='alcohol-and-drugs', nav='Alcohol and drugs', h='When it’s become hard to stop', p='Dependence is a health condition, not a failure of character. You can come before you’ve decided to quit.',
  signs=['Using more, or for longer, than you meant to','Needing more to feel the same effect','Feeling shaky, sweaty or anxious when you go without','Hiding it, or arguing with people about it','Carrying on although it’s hurting your health, work or family'],
  soon=['You shake, sweat or vomit when you stop drinking','You’ve had a seizure, or seen or heard things, after stopping','You’re mixing alcohol with sleeping tablets or opioids','You’re having thoughts of suicide'],
  extra='If you drink heavily every day, don’t stop suddenly on your own. Withdrawal can be life-threatening. A seizure, confusion, or someone who can’t be woken is an emergency: call 112.',
  treat=[('Stopping safely','Some people can cut down at home with support. Others need medicines and monitoring, sometimes in hospital.'),('Medicine to stay well','For alcohol and opioids, there are medicines that reduce cravings or protect against relapse and overdose.'),('Therapy and support','You work out what the substance was doing for you, and what can take its place. Family and support groups can be part of it.')],
  now=['Write down what you use and when, without judging it','Eat before drinking, and stay with people who’ll look out for you','Don’t mix substances','Tell one person that you’re thinking about changing'],
  faq=[('Will I be judged?','You should be met with questions, not lectures. Being honest about how much you use helps keep treatment safe.'),('What if I relapse?','It’s common, and it isn’t the end of treatment. Come back as soon as you can, so the plan can be adjusted.')]),
 dict(id='for-families', nav='Someone I love', h='When you’re worried about them', p='You may have noticed the change before they did. You can come and talk, even if they aren’t ready to.',
  signs=['They’ve withdrawn from people or things they loved','Their sleep, eating, hygiene or work has slipped','They seem unusually suspicious, elated, angry or flat','They talk about being a burden, or about not being here','You’re exhausted, or walking on eggshells'],
  soon=['They talk about suicide, or are giving things away or saying goodbye','They’re not eating, drinking or sleeping','They might hurt themselves or someone else'],
  extra='Stay with them if you can do so safely, and move medicines, pesticides and sharp objects out of reach.',
  signs_h='What you might have noticed', treat_h='How we can help you',
  treat=[('A visit for you','Come on your own to talk through what you’ve seen and how to respond. You don’t need their diagnosis to start.'),('A gentle way in','You can plan how to raise it, and make the first visit feel smaller. A video visit is sometimes an easier start.'),('Working together','With their agreement, family can join part of a visit and know what to watch for. An adult’s own visits stay private unless there’s a serious safety risk.')],
  now_h='Ways to start the conversation',
  now=['Pick a calm, private moment, not the middle of an argument','Say what you’ve seen: “You’ve not been sleeping, and I’m worried”','Listen more than you advise, and avoid “just be positive”','Ask directly about suicide. Asking doesn’t put the idea in someone’s head'],
  faq=[('What if they refuse to come?','That’s common. Keep the door open, look after yourself, and book a visit to plan next steps. If there’s immediate danger, call 112.'),('Can someone be treated against their will?','Only in limited situations set out in law, and with safeguards. The doctor can explain what applies.')]),
]
def cond(c):
    others=[o for o in C if o is not c]; i=C.index(c); rel=[C[(i+1)%len(C)],C[(i+2)%len(C)],C[(i+3)%len(C)],C[(i+4)%len(C)]]
    b=top(c['h'],c['p'],c['id'],'<p class="crumb"><a href="conditions.html">What we help with</a></p>',f'<div class="acts">{BOOK}</div>')
    b+=band(f'<div class="half"><div><h2>{c.get("signs_h","What it can feel like")}</h2>{ul(c["signs"],"signs")}<p class="note">You don’t need to tick every line to ask for help. This page is general information, not a diagnosis.</p></div>'
            f'<aside class="soon"><h2>Get help sooner if</h2>{ul(c["soon"],"")}{"<p>"+c["extra"]+"</p><br>" if c["extra"] else ""}{URGENT}</aside></div>')
    b+=band(f'<h2>{c.get("treat_h","What treatment can involve")}</h2>{rows(c["treat"])}<p class="note">Please don’t stop or change a prescribed medicine without speaking to a doctor. <a href="treatments.html">How treatment works</a></p>','ways')
    b+=band(f'<div class="half"><div><h2>Before you come in, people ask</h2>{qa(c["faq"])}</div><div><h2>{c.get("now_h","What you can try today")}</h2>{ul(c["now"])}</div></div>')
    if more.for_condition(c['id']): b+=band('<h2>Guides that may help</h2>'+more.for_condition(c['id']),'ways')
    b+=nxt()
    b+=band('<h2 style="margin-bottom:36px">You might also want to read</h2><div class="cards">'+''.join(card(o) for o in rel)+'</div>')
    return b
def card(c): return f'<a href="{c["id"]}.html">{art(c["id"])}<h2>{c["nav"]}</h2><p>{c["h"]}.</p></a>'

# ------------------------------------------------------------- pages
home=(SRC/'home.html').read_text(encoding='utf-8')
FORM=re.search(r'<form id="form".*?id="again">.*?</div>',home,re.S)[0]
pages={}
def page(f,title,desc,body): pages[f]=(title,desc,body)
page('index.html','','Psychiatric care in Chennai with Dr Anugraha at Nirai Mind Clinic, in person and by video. See what a first visit is like and ask for a time.',home)
for c in C: page(c['id']+'.html',c['nav'],E(re.sub('<.*?>','',c['p'])),cond(c))
page('conditions.html','What we help with','Anxiety, low mood, sleep, ADHD, mood swings, alcohol and drugs, and support for families at Nirai Mind Clinic, Chennai.',
 top('Start with what it feels like.','You don’t need a diagnosis, or the right words. Pick the one that sounds closest.','conditions')
 +band('<div class="cards">'+''.join(card(c) for c in C)+f'<a href="#else">{art("else")}<h2>Something else</h2><p>When it doesn’t fit a heading.</p></a></div>')
 +band('<div class="half" id="else"><div><h2>Not on the list?</h2><p class="lead">Many people come with something that doesn’t fit a heading: grief, stress at work, a hard year after a baby, obsessive thoughts, memory worries, or simply “something’s off”. Come anyway. If someone else would be better placed to help, the doctor will tell you.</p></div><aside class="soon"><h2>If it can’t wait</h2><p>If you might hurt yourself or someone else, don’t wait for an appointment.</p><br>'+URGENT+'</aside></div>','ways')+nxt())
page('first-visit.html','Your first visit','What happens at a first psychiatric visit at Nirai Mind Clinic, what to bring, and what you’ll leave with.',
 top('Your first visit, without the mystery.','What happens, what you’ll be asked, and what you can say no to.','first-visit')
 +re.search(r'<section class="band visit".*?</section>',home,re.S)[0].replace('Your first visit, start to finish','From asking to leaving').replace(' <a href="first-visit.html">More about the first visit</a>','')
 +band('<div class="half"><div><h2>What you might be asked</h2>'+ul(['What’s been happening, and when did it start?','How are you sleeping, eating and coping with work or study?','Have you been unwell or had treatment before?','Do you take any medicines, or use alcohol, tobacco or drugs?','Has anyone in your family had similar problems?','Have you had thoughts of harming yourself? Everyone is asked this'],'signs')+'</div><div><h2>You can always</h2>'+ul(['Bring someone, and ask them to step out for part of it','Say “I’d rather not answer that yet”','Ask why a question matters','Ask for a break','Ask about side effects, costs and other options','Take time to decide, or get a second opinion'])+'</div></div>')
 +band('<h2>What to bring</h2>'+rows([('Medicines','Everything you take, including tablets bought without a prescription and herbal remedies. Photos of the strips are fine.'),('Past records','Old prescriptions, discharge summaries or blood tests, if you have them.'),('A few notes','Three things you’d like to be different. It’s easy to forget them in the room.'),('For a video visit','A private spot, headphones, a charged phone or laptop, and your current location in case of an emergency.')])+f'<p class="note">Length of a first visit: {ph("timeFirst","Minutes, to confirm")}</p>','ways')
 +band('<h2>Afterwards</h2>'+rows([('The same day','You’ll know what the doctor thinks is going on, or what still needs checking, and the first step of your plan.'),('Between visits','You’ll know who to contact about side effects or worries, and what to do in an emergency.'),('Follow-up','The next visit looks at what’s changed and adjusts the plan. How often you come depends on what you need.')]))+nxt())
page('doctor.html','Dr Anugraha','Meet Dr Anugraha, psychiatrist at Nirai Mind Clinic in Chennai.',
 top('Meet Dr Anugraha.','Psychiatrist at Nirai Mind Clinic, Chennai.')
 +'<section class="band"><div class="in doc"><div class="slot"><b>Doctor’s portrait</b>A real photo in the clinic,<br>natural light, looking at the camera</div><div><h2>In the doctor’s own words</h2><p class="lead">'+ph('bio','Two or three sentences: why psychiatry, and what a good visit looks like.')+'</p><dl class="facts">'
 +''.join(f'<div><dt>{a}</dt><dd>{ph(k,l)}</dd></div>' for a,k,l in [('Qualifications','quals','Degrees and institutions'),('Registration','reg','Council and number'),('Experience','years','Years in practice'),('Training','training','Hospitals and further training'),('Special interests','interests','Areas of focus'),('Languages','langs','Languages spoken'),('Ages seen','ages','Adults, teenagers, children'),('Affiliations','affil','Hospitals and societies')])+'</dl></div></div></section>'
 +band('<h2>What you can expect</h2>'+rows([('Plain words','Your diagnosis, options and side effects explained without jargon, and time for your questions.'),('Decisions made with you','Medicine is one option, not a given. You’ll hear why something is suggested and what happens if you wait.'),('Privacy','What you say is confidential, with narrow exceptions for serious safety risks or where the law requires it.')])+f'<p class="note">How the doctor likes to work: {ph("approach","Doctor to confirm or rewrite this section")}</p>','ways')+nxt())
def tr(a,b,c,d): return f'<tr><th scope="row">{a}</th><td>{b}</td><td>{c}</td><td>{d}</td></tr>'
page('fees.html','Visits and fees','Clinic and video visits with Dr Anugraha in Chennai: length, fees, payment and cancellations.',
 top('Know the cost before you come.','What each visit is for, how long it takes and what it costs.')
 +band('<h2>Fees</h2><div class="scroll"><table class="stack"><thead><tr><th>Visit</th><th>Length</th><th>At the clinic</th><th>By video</th></tr></thead><tbody>'
  +tr('First visit',ph('timeFirst','Minutes'),ph('feeClinic','Clinic fee'),ph('feeVideo','Video fee'))+tr('Follow-up',ph('timeFollow','Minutes'),ph('feeFollowClinic','Clinic fee'),ph('feeFollowVideo','Video fee'))+'</tbody></table></div><p class="note">Medicines, blood tests and therapy with other professionals are usually charged separately.</p>')
 +band('<h2>In the room, or from home</h2>'+re.search(r'<div class="two">.*?</div>\n  </div>',home,re.S)[0].replace(ph('feeClinic','Clinic fee'),'').replace(ph('feeVideo','Video fee'),'').replace('<p class="fee"></p>',''),'ways')
 +band('<h2>Paying, changing and cancelling</h2>'+rows([('How to pay',ph('payment','UPI, card, cash: which are accepted, and when')),('Insurance',ph('insurance','Whether receipts or claims support are provided')),('Changing or cancelling',ph('cancel','Notice needed, and any charge')),('If cost is a worry','Tell us before you book. Government hospitals offer low-cost or free psychiatric care, and Tele-MANAS (14416) is free.')]))+nxt())
page('contact.html','Find us','Address, hours, phone and directions for Nirai Mind Clinic, Chennai.',
 top('Find us in Chennai.','Where we are, when we’re open and how to reach us.','contact')
 +'<section class="band" id="direct"><div class="in half"><div><h2>Nirai Mind Clinic</h2><dl class="facts">'+''.join(f'<div><dt>{a}</dt><dd>{ph(k,l)}</dd></div>' for a,k,l in [('Address','address','Clinic address'),('Hours','hours','Days and times'),('Phone','phone','Clinic phone number'),('WhatsApp','whatsapp','WhatsApp number'),('Email','email','Clinic email')])+'</dl><p class="note">Please don’t send medical details by WhatsApp or email. We can’t respond to emergencies there: call 112 or Tele-MANAS on 14416.</p></div><div class="slot map"><b>Map</b>Added once the address is confirmed</div></div></section>'
 +band('<h2>Getting here</h2>'+rows([('Parking',ph('parking','Where to park')),('Public transport',ph('transit','Nearest metro, station or bus stop')),('Step-free access',ph('access','Lift, ramp and accessible toilet'))])+'<div class="tour"><div class="slot"><b>Consulting room</b>Wide photo or 360° tour</div><div class="slot"><b>Waiting area</b>Photo</div><div class="slot"><b>Entrance</b>Photo from the street</div></div>','ways')+nxt())
page('faq.html','Questions people ask','Answers about confidentiality, medicine, diagnosis, video visits and booking at Nirai Mind Clinic.',
 top('Questions people ask.','If yours isn’t here, ask when you book. No question is too small.')
 +''.join(band(f'<div class="ask"><h2>{h}</h2><div>{qa(q)}</div></div>',k) for h,k,q in [
 ('Before you book','',[('Do I need a referral?','Usually not. If you have a letter or past records, bring them.'),('Psychiatrist or psychologist: who should I see?','A psychiatrist is a medical doctor who can diagnose, prescribe and check for physical causes. A psychologist assesses and offers talking therapy. Many people see both, and starting with either is fine.'),('Is my problem serious enough?','If it’s affecting your sleep, work, relationships or peace of mind, that’s reason enough.'),('How soon can I be seen?','The usual wait for a visit: '+ph('wait','Days to first opening')+'. If it can’t wait, go to <a href="urgent.html">urgent help</a>.')]),
 ('Privacy','ways',[('Is what I say confidential?','Yes. Your doctor has a legal and professional duty to keep it private. There are narrow exceptions, such as a serious risk to someone’s safety or a court order.'),('Will my family or employer be told?','Not without your agreement, apart from those narrow exceptions. Parents or guardians are normally involved in a child’s care.'),('Can I see my own records?','You can ask for them. The clinic can explain how, and any limits that apply.')]),
 ('Treatment','',[('Will I have to take medicine?','Not necessarily. Some conditions respond well to talking therapy, some to medicine, and some to both. You decide together.'),('Will medicine change who I am?','The aim is to feel more like yourself. If you feel flat, foggy or unlike yourself, say so, as the dose or medicine can often be changed.'),('How long will treatment take?','It depends on what’s going on. Some people need a few visits and others benefit from longer support. You’ll review it together.'),('Can I drink alcohol with my medicine?','It’s often best avoided, and with some medicines it’s dangerous. Ask about yours.')]),
 ('Visits','ways',[('Can I bring someone?','Yes. They can join for all or part of the visit.'),('Do video visits work as well?','They suit many follow-ups and some first visits. A physical check, or certain medicines, will need you to come in.'),('Can I book for someone in my family?','Yes. It’s best if they know and agree. If they won’t come, <a href="for-families.html">you can still talk to us</a>.')])])+nxt())
page('book.html','Book a visit','Ask for a clinic or video visit with Dr Anugraha at Nirai Mind Clinic, Chennai.',
 top('Ask for a time.','It takes about a minute. Please leave out medical details; those are for the visit.','book')
 +'<section class="band book" id="book"><div class="in"><div><h2>What happens next</h2><ol class="plainl"><li>The clinic contacts you to agree a time.</li><li>You get the address or video link, and the fee.</li><li>You come as you are.</li></ol><div class="direct" id="direct"><p><b>Prefer to call?</b><br>'+ph('phone','Clinic phone number')+'</p><p><b>WhatsApp</b><br>'+ph('whatsapp','WhatsApp number')+'</p><p><b>Hours</b><br>'+ph('hours','Days and times')+'</p></div></div><div>'+FORM+'</div></div></section>\n')
page('urgent.html','Urgent help','Crisis numbers for India and what to do if you or someone else is in danger.',
 top('If it can’t wait, start here.','You don’t need an appointment for any of this.')
 +'<section class="band urgent"><div class="in"><div><h2>Call now</h2><p style="margin-top:14px;max-width:50ch">Call 112 if someone is in danger, has taken an overdose, is badly hurt, or can’t be woken. Or go to the nearest hospital emergency department.</p></div><div class="lines"><a href="tel:112"><span>Emergency services</span><b>112</b></a><a href="tel:14416"><span>Tele-MANAS, free mental health helpline, 24 hours</span><b>14416</b></a></div></div></section>'
 +band('<div class="half"><div><h2>If you’re thinking about suicide</h2>'+ul(['Tell someone now: a friend, a relative, or the person who answers 14416','Don’t stay alone. Go where other people are, or ask someone to come','Put distance between you and anything you could use to hurt yourself','Avoid alcohol and drugs, which make these feelings harder to resist','Just get through the next ten minutes, then the next. These feelings can pass'],'signs')+'</div><div><h2>If it’s someone else</h2>'+ul(['Ask directly: “Are you thinking about ending your life?”','Listen, without arguing or promising to keep it secret','Stay with them if it’s safe','Move medicines, pesticides and sharp objects out of reach','Call 14416 with them, or 112 if they’re in danger'])+'</div></div>')
 +band('<h2>Also treat these as emergencies</h2>'+rows([('Alcohol withdrawal','Seizures, confusion, or seeing things after stopping or cutting down.'),('A bad reaction to medicine','High fever with stiff muscles or confusion, swelling of the face or throat, or a spreading, blistering rash.'),('Sudden confusion','Someone who quickly becomes confused, very drowsy or unlike themselves may have a physical illness.')])+'<p class="note">Nirai Mind Clinic’s booking form, WhatsApp and email aren’t monitored for emergencies.</p>','ways'))
page('privacy.html','Privacy','How the Nirai Mind Clinic website handles personal information.',
 top('Your privacy.','What this website collects, and what it doesn’t.')
 +'<section class="band"><div class="in"><div class="prose"><p><b>Draft.</b> The clinic and a legal adviser need to review this page before the site goes live. Last updated: '+ph('policyDate','Date')+'</p>'
 '<h2>What we ask for</h2><p>The booking form asks who the visit is for, how and when you’d like to meet, and your name and phone number. It doesn’t ask why you’re coming, and we’d rather you didn’t tell us there.</p>'
 '<h2>How we use it</h2><p>Only to arrange your visit. Requests pass through Vercel, the company that hosts this site, and are emailed to the clinic by Resend. Both may handle or keep data outside India. The clinic reads them by email. How long booking requests are kept: '+ph('retention','Period to confirm')+'</p>'
 '<h2>Visiting this site</h2><p>This site doesn’t set advertising or analytics cookies. It loads its fonts from Google and its 3D graphics software from jsDelivr, so those companies receive your IP address and basic browser details.</p>'
 '<h2>Medical records</h2><p>What you share in a visit is part of your medical record, not this website. It’s confidential, with narrow exceptions such as a serious safety risk or a legal requirement.</p>'
 '<h2>WhatsApp and email</h2><p>These are run by other companies. Use them to arrange visits, not to share medical details.</p>'
 '<h2>Your choices</h2><p>You can ask what we hold about you, and ask us to correct or delete it, although some records must be kept by law. Contact: '+ph('email','Clinic email')+'</p></div></div></section>\n')
page('thanks.html','Request sent','Your booking request has been sent.',top('Your request has been sent.','This isn’t a confirmed appointment yet. The clinic will contact you to agree a time. If you’re in danger, call 112.',None,'','<div class="acts"><a class="btn" href="index.html">Back to the homepage</a></div>'))
more.add(globals())
page('404.html','Page not found','This page could not be found.',top('This page has wandered off.','The link may be old, or mistyped. Let’s find you a better one.',None,'','<div class="acts"><a class="btn" href="index.html">Go to the homepage</a><a href="conditions.html">What we help with</a></div>'))

# ------------------------------------------------------------- write
tel='tel:'+re.sub(r'[^\d+]','',SITE['phone']) if SITE['phone'] else 'contact.html#direct'
wa='https://wa.me/'+re.sub(r'\D','',SITE['whatsapp']) if SITE['whatsapp'] else 'contact.html#direct'
def fill(s):
    s=re.sub(r'<span class="ph" data-f="(\w+)">(.*?)</span>',lambda m:E(SITE[m[1]]) if SITE.get(m[1]) else m[0],s)
    return s
def shell(f,title,desc,body):
    cur=lambda h:' aria-current="page"' if h==f or (h=='conditions.html' and f[:-5] in ART) else ''
    links=''.join(f'<a href="{h}"{cur(h)}>{t}</a>' for h,t in NAV)
    full=f'{SITE["name"]}, psychiatrist in {SITE["city"]} | {SITE["clinic"]}' if f=='index.html' else f'{title} | {SITE["clinic"]}'
    draft=not all(SITE[k] for k in ('phone','address','reg','quals')); head=''
    if draft or f in ('404.html','thanks.html'): head+='<meta name="robots" content="noindex">\n'
    if SITE['url']: head+=f'<link rel="canonical" href="{SITE["url"].rstrip("/")}/{"" if f=="index.html" else f}">\n'
    if f=='index.html':
        ld={'@context':'https://schema.org','@type':'MedicalClinic','name':SITE['clinic'],'medicalSpecialty':'Psychiatric','address':{'@type':'PostalAddress','addressLocality':SITE['city'],'addressCountry':'IN'},'employee':{'@type':'Person','name':SITE['name'],'jobTitle':'Psychiatrist'}}
        if SITE['phone']: ld['telephone']=SITE['phone']
        if SITE['address']: ld['address']['streetAddress']=SITE['address']
        head+='<script type="application/ld+json">'+json.dumps(ld,ensure_ascii=False).replace('<','\\u003c')+'</script>\n'
    three='<script src="person.js"></script>\n' if 'id="person"' in body else ''
    ft=lambda t,ls:f'<div><h2>{t}</h2><div class="links">'+''.join(f'<a href="{h}">{x}</a>' for h,x in ls)+'</div></div>'
    return fill(f'''<!DOCTYPE html>
<html lang="en-IN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{E(full)}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#0f4a4c">
{head}<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Figtree:wght@400;500;600;700&family=Young+Serif&display=swap" rel="stylesheet">
<link rel="stylesheet" href="site.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<div class="help">Thinking about suicide? Call <a href="tel:14416">Tele-MANAS 14416</a>, free, 24 hours. In danger? <a href="tel:112">Call 112</a>.</div>
<header><div class="in">
  <a class="logo" href="index.html">{E(SITE["clinic"])}<small>{E(SITE["name"])}, psychiatrist</small></a>
  <nav aria-label="Main">{links}</nav>
  <div class="quick"><a href="{tel}">Call</a><a href="{wa}">WhatsApp</a>{BOOK}</div>
  <details class="menu"><summary>Menu</summary><div>{links}{"".join(f'<a href="{h}"{cur(h)}>{t}</a>' for h,t in MORE)}</div></details>
</div></header>
<main id="main">
{body}</main>
<footer><div class="in">
  <div><p class="logo">{E(SITE["clinic"])}</p><p>{E(SITE["name"])}, psychiatrist</p><address>{ph("address","Clinic address")}<br>{ph("phone","Clinic phone number")}</address></div>
  {ft("What we help with",[(c["id"]+".html",c["nav"]) for c in C])}
  {ft("Your visit",[*[n for n in NAV[1:] if n[0]!='guides.html'],('video-visits.html','Video visits'),("book.html","Book a visit")])}
  {ft("More",[MORE[0],("guides.html","Guides"),*MORE[2:]])}
  {'<p class="draft">Draft site. Text highlighted in yellow is waiting for the clinic’s real details.</p>' if draft else ''}
</div></footer>
<div class="bar"><a href="{tel}">Call</a><a href="{wa}">WhatsApp</a>{BOOK}</div>
<script src="site.js"></script>
{three}</body>
</html>
''')
for f,(t,d,b) in pages.items(): (OUT/f).write_text(shell(f,t,d,b),encoding='utf-8',newline='\n')
if SITE['url']:
    u=SITE['url'].rstrip('/')
    (OUT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{u}/{"" if f=="index.html" else f}</loc></url>' for f in pages if f not in ('404.html','thanks.html'))+'</urlset>\n',encoding='utf-8')
missing=[k for k,v in SITE.items() if not v]
print(f'{len(pages)} pages built. Still empty in site.json: {", ".join(missing) or "nothing"}')
