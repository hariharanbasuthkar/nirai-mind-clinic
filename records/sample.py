"""Made-up patients for the practice version. No real person is described here."""
from datetime import timedelta
from vault import now
def fill(V, key):
    d = lambda n: (now().date() + timedelta(n)).isoformat()
    add = lambda pid, kind, **k: V.save(key, pid, kind, k)
    a = add(0, 'patient', name='Sample Meena', dob='1991-04-12', sex='Woman', phone='00000 00001', language='Tamil', contactnote='Call after 6 pm. No messages about the clinic', econtact='Sample Ravi, brother', ephone='00000 00002', allergies='None known', share='Brother may be told appointment times only')
    add(a, 'consent', date=d(-60), what='Treatment', answer='Given', how='In writing', details='')
    add(a, 'visit', date=d(-60), mode='At the clinic', reason='Low mood and poor sleep for two months', history='', appearance='Tired, cooperative', speech='Soft', moodx='Low', thought='Worries about work', perception='', cognition='Clear', insight='Good', selfrisk='Low', otherrisk='None identified', risknote='Passing thoughts, no plan', diagnosis='Depressive episode', plan='Start treatment, weekly talking therapy', private='')
    add(a, 'visit', date=d(-14), mode='Video', reason='Mood worse after losing her job', history='Not sleeping. Stopped going out', appearance='Tearful', speech='Slow', moodx='Very low', thought='Hopeless about the future', perception='', cognition='Clear', insight='Good', selfrisk='High', otherrisk='None identified', risknote='Thoughts most days. Safety plan updated, brother aware with consent', diagnosis='Depressive episode', plan='See weekly. Call the same day if she misses a visit', private='')
    for n, i in ((-60, [2,2,2,2,1,1,1,0,1]), (-14, [3,3,3,2,2,3,2,1,2])): add(a, 'score', date=d(n), tool='PHQ-9', items=i, total=sum(i))
    add(a, 'med', drug='Sample medicine A', dose='50 mg', how='One tablet in the morning', start=d(-60), days='30 days', stop='', why='', effects='Mild nausea in the first week')
    add(a, 'safety', date=d(-14), signs='Not sleeping, not answering friends', cope='Walk to the beach, call Ravi', people='Library, cousin’s house', ask='Ravi', pros='Dr Anugraha. Tele-MANAS 14416. Emergency 112', home='Ravi keeps the medicines')
    add(a, 'appt', date=d(-1), time='17:30', mode='At the clinic', status='Missed', action='')
    b = add(0, 'patient', name='Sample Arjun', dob='1984-09-30', sex='Man', phone='00000 00003', language='English', allergies='Penicillin')
    add(b, 'consent', date=d(-200), what='Treatment', answer='Given', how='In writing', details='')
    add(b, 'visit', date=d(-30), mode='At the clinic', reason='Review', history='Steady', appearance='Well', speech='Normal', moodx='Even', thought='Clear', perception='', cognition='Clear', insight='Good', selfrisk='None identified', otherrisk='None identified', risknote='', diagnosis='Bipolar disorder, stable', plan='Continue. Blood test before next visit', private='')
    add(b, 'med', drug='Sample medicine B', dose='400 mg', how='One tablet at night', start=d(-200), days='30 days', stop='', why='', effects='')
    add(b, 'test', test='Sample medicine B blood level', due=d(5), done='', result='')
    add(b, 'appt', date=d(0), time='11:00', mode='At the clinic', status='Booked', action='')
    add(b, 'bill', date=d(-30), item='Consultation', amount='1000.00', paid='Unpaid')
    c = add(0, 'patient', name='Sample Divya', dob=(now().date() - timedelta(16 * 366)).isoformat(), sex='Girl', phone='00000 00004', language='Tamil')
    add(c, 'appt', date=d(0), time='16:00', mode='Video', status='Booked', action='')
    add(c, 'score', date=d(-3), tool='GAD-7', items=[2,2,1,2,1,1,1], total=10)
