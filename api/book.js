// Emails a booking request to the clinic. Nothing is stored or logged here.
// Settings in Vercel: RESEND_API_KEY and BOOKING_EMAIL (required), BOOKING_FROM (optional).
const CHOICES={who:['Me','A family member','My child'],how:['At the clinic','By video','Either'],when:['Morning','Afternoon','Evening','Any time']};
const clean=(v,n)=>String(v??'').replace(/\s+/g,' ').trim().slice(0,n);

export async function POST(request){
  const viaScript=request.headers.get('x-requested-with')==='fetch';
  const answer=(status,message)=>viaScript?Response.json({ok:status<300,message},{status})
    :status<300?new Response(null,{status:303,headers:{Location:'/thanks.html'}})
    :new Response(`<!doctype html><html lang="en"><meta name="viewport" content="width=device-width"><title>Not sent</title><body style="font:18px/1.6 sans-serif;max-width:36em;margin:15vh auto;padding:0 20px"><h1>Your request was not sent</h1><p>${message}</p><p><a href="/book.html">Back to the form</a></p><p>In danger? Call 112. Tele-MANAS is free, 24 hours: 14416.</p>`,{status,headers:{'Content-Type':'text/html; charset=utf-8'}});

  const origin=request.headers.get('origin');
  if(origin&&origin!=='null'&&new URL(origin).host!==(request.headers.get('host')||new URL(request.url).host))return answer(403,'Please use the form on the clinic’s website.');
  let f;try{f=await request.formData()}catch{return answer(400,'Please fill in the form again.')}
  if(clean(f.get('website'),10))return answer(200,'ok');   // hidden field: only spam programs fill it in
  const name=clean(f.get('name'),100),phone=clean(f.get('phone'),25),digits=phone.replace(/\D/g,'').length;
  if(!name||digits<10||digits>15)return answer(400,'Please add your name and a phone number with at least 10 digits.');
  const pick=k=>CHOICES[k].includes(f.get(k))?f.get(k):'Not given';

  const {RESEND_API_KEY:key,BOOKING_EMAIL:to,BOOKING_FROM:from}=process.env,sorry='We couldn’t send your request. Please try again, or contact the clinic directly.';
  if(!key||!to){console.error('Booking email is not set up: add RESEND_API_KEY and BOOKING_EMAIL.');return answer(503,sorry)}
  try{
    const r=await fetch('https://api.resend.com/emails',{method:'POST',signal:AbortSignal.timeout(8000),headers:{Authorization:`Bearer ${key}`,'Content-Type':'application/json'},body:JSON.stringify({
      from:from||'Clinic website <onboarding@resend.dev>',to:[to],subject:'New visit request',
      text:`Name: ${name}\nPhone: ${phone}\nVisit for: ${pick('who')}\nMeeting: ${pick('how')}\nBest time: ${pick('when')}\nSent: ${new Date().toLocaleString('en-IN',{timeZone:'Asia/Kolkata'})}\n\nThis is a request, not a confirmed appointment. Please contact them to agree a time.`})});
    if(!r.ok)throw Error(`status ${r.status}`);
  }catch(e){console.error('Booking email failed:',e.name,String(e.message).startsWith('status')?e.message:'');return answer(502,sorry)}
  return answer(200,'ok');
}
