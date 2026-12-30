# Nirai Mind Clinic website

Website for Dr Anugraha, psychiatrist, Nirai Mind Clinic, Chennai. Plain HTML, CSS and JavaScript, so any static host can serve it.

## Changing the clinic's details

Edit `src/site.json`, then run:

    python src/build.py

Empty values show as yellow placeholders. Edit page text in `src/build.py` and the homepage in `src/home.html`, not in the generated `.html` files.

## Files

- `site.css`, `site.js`: shared design, menu and booking form
- `person.js`: the 3D story on the homepage and the character on other pages (three.js, loaded from jsDelivr)

## Hosting on Vercel

Import this repository at vercel.com/new. `vercel.json` holds the build settings, and every push to `main` publishes the site. Booking requests go to `api/book.js`, which emails them through Resend. Add these under Settings > Environment Variables, then redeploy:

- `RESEND_API_KEY`: from resend.com
- `BOOKING_EMAIL`: where requests should go
- `BOOKING_FROM`: optional sender, once a domain is verified in Resend. Until then Resend may deliver only to the address its account was opened with

Vercel's free Hobby plan is for personal, non-commercial sites, so a clinic needs Pro.

Tests: `node --test`

## Before going live

- Fill in the details and add real photos
- Send a test booking and check the email arrives. Without the settings below, the form tells visitors their request was not sent
- Have the psychiatrist review all medical wording, and a legal adviser review the privacy page
- Pages carry a `noindex` tag until phone, address, registration and qualifications are filled in
