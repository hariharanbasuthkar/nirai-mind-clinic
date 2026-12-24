"""What each kind of entry holds. Change wording and fields here; screens follow automatically.
A field is (name, label, type, options). '*' on a label means it is required. A '#' line is a heading."""
RISK = ['Not assessed', 'None identified', 'Low', 'Medium', 'High']
MODE = ['At the clinic', 'Video']
FORMS = {
'patient': ('Patient details', [
 ('name','Full name*','text'),('dob','Date of birth','date'),('sex','Gender','text'),('phone','Phone','tel'),('email','Email','text'),('address','Address','area'),('language','Preferred language','text'),
 ('contactnote','Contact rules','text','For example: call only after 6 pm, no voicemail'),
 ('#','People'),
 ('econtact','Emergency contact and relationship','text'),('ephone','Emergency phone','tel'),('guardian','Guardian, if under 18','text'),('nominee','Nominated representative','text'),('directive','Advance directive','area','Leave empty if there is none'),
 ('share','Who may be told what','area','Name each person and exactly what they may be told'),('referred','Referred by','text'),
 ('#','Background'),
 ('allergies','Allergies','text','Write “None known” once you have asked'),('psych','Past psychiatric history','area'),('medical','Medical history','area'),('family','Family history','area'),('substance','Alcohol, tobacco and drug use','area')]),
'visit': ('Visit note', [
 ('date','Date*','date'),('mode','Visit type','select',MODE),('reason','Main concern','area'),('history','History and changes since last visit','area'),
 ('#','Mental state examination'),
 ('appearance','Appearance and behaviour','area'),('speech','Speech','text'),('moodx','Mood and affect','text'),('thought','Thought','area'),('perception','Perception','text'),('cognition','Cognition','text'),('insight','Insight and judgement','text'),
 ('#','Risk'),
 ('selfrisk','Suicide or self-harm*','select',RISK),('otherrisk','Harm to others*','select',RISK),('risknote','What this is based on','area'),
 ('#','Assessment'),
 ('diagnosis','Diagnosis','area'),('plan','Plan','area'),('private','Private note','area','Left out of the patient’s copy')]),
'med': ('Medicine', [
 ('drug','Medicine*','text'),('dose','Strength and dose*','text'),('how','How to take it*','text','For example: one tablet at night, after food'),('start','Started*','date'),('days','Supply','text','For example: 30 days'),('stop','Stopped','date'),('why','Reason for starting, changing or stopping','area'),('effects','Side effects','area')]),
'test': ('Test', [('test','Test*','text'),('due','Due*','date'),('done','Done on','date'),('result','Result','area')]),
'safety': ('Safety plan', [
 ('date','Reviewed on*','date'),('signs','Warning signs','area'),('cope','Things I can do myself','area'),('people','People and places that help','area'),('ask','People I can ask for help','area'),('pros','Professional and crisis contacts','area'),('home','Making home safer','area')]),
'consent': ('Consent', [
 ('date','Date*','date'),('what','Consent for*','select',['Treatment','Video visits','Keeping and using personal data','Sharing information','Other']),('answer','Answer*','select',['Given','Refused','Withdrawn']),('how','How it was given','select',['In writing','Spoken','By guardian','By nominated representative']),('details','Details','area')]),
'appt': ('Appointment', [
 ('date','Date*','date'),('time','Time*','time'),('mode','Visit type','select',MODE),('status','Status*','select',['Booked','Came','Missed','Cancelled']),('action','What you did about a missed visit','area','Filling this in clears it from the Today list')]),
'bill': ('Bill', [('date','Date*','date'),('item','For*','text','Printed on the bill. Keep it neutral, such as “Consultation”'),('amount','Amount in rupees*','number'),('paid','Payment*','select',['Unpaid','UPI','Cash','Card','Bank transfer'])]),
'letter': ('Letter or certificate', [('date','Date*','date'),('title','Title*','text'),('to','To','text'),('body','Text*','area')]),
'clinic': ('Clinic details', [('doctor','Doctor’s name*','text'),('quals','Qualifications','text'),('reg','Medical registration number','text'),('clinic','Clinic name*','text'),('billname','Name on bills','text','A discreet name, if your adviser says the rules allow it'),('address','Clinic address','area'),('phone','Clinic phone','tel')]),
}
KINDS = [k for k in FORMS if k not in ('patient', 'clinic')] + ['score']
TITLES = {k: v[0] for k, v in FORMS.items()} | {'score': 'Questionnaire'}
OFTEN = ['Not at all', 'Several days', 'More than half the days', 'Nearly every day']
SCALES = {
'PHQ-9': (['Little interest or pleasure in doing things','Feeling down, depressed, or hopeless','Trouble falling or staying asleep, or sleeping too much','Feeling tired or having little energy','Poor appetite or overeating','Feeling bad about yourself, or that you are a failure or have let yourself or your family down','Trouble concentrating on things, such as reading the newspaper or watching television','Moving or speaking so slowly that other people could have noticed? Or the opposite, being so fidgety or restless that you have been moving around a lot more than usual','Thoughts that you would be better off dead or of hurting yourself in some way'],
  [(0,'Minimal'),(5,'Mild'),(10,'Moderate'),(15,'Moderately severe'),(20,'Severe')]),
'GAD-7': (['Feeling nervous, anxious or on edge','Not being able to stop or control worrying','Worrying too much about different things','Trouble relaxing','Being so restless that it is hard to sit still','Becoming easily annoyed or irritable','Feeling afraid as if something awful might happen'],
  [(0,'Minimal'),(5,'Mild'),(10,'Moderate'),(15,'Severe')]),
}
band = lambda tool, n: [b for a, b in SCALES[tool][1] if n >= a][-1]
