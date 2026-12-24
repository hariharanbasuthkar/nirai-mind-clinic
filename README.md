# Nirai Mind Clinic website

Website for Dr Anugraha, psychiatrist, Nirai Mind Clinic, Chennai. Plain HTML, CSS and JavaScript, so any static host can serve it.

## Changing the clinic's details

Edit `src/site.json`, then run:

    python src/build.py

Empty values show as yellow placeholders. Edit page text in `src/build.py` and the homepage in `src/home.html`, not in the generated `.html` files.

## Files

- `site.css`, `site.js`: shared design, menu and booking form
- `person.js`: the 3D story on the homepage and the character on other pages (three.js, loaded from jsDelivr)

## Before going live

- Fill in the details and add real photos
- Booking requests are stored in Netlify under Forms > booking. Add an email notification there so the clinic hears about them, and delete old requests
- Have the psychiatrist review all medical wording, and a legal adviser review the privacy page
- Pages carry a `noindex` tag until phone, address, registration and qualifications are filled in
