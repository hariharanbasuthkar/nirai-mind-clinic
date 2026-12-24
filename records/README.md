# Patient Management Software

Private patient records for one psychiatrist, as a Windows app. Records stay on that computer. There is no online server and no monthly fee.

**This is a practice version. Use made-up patients only.**

## Run it on Windows

Open the latest "Windows app" run under Actions, download `patient-management-software-windows`, unzip it, and open `Patient Management Software.exe`. The app is not code-signed, so Windows may warn before the first start.

## Run it from the code

    pip install -r requirements.txt
    python main.py --browser

Then open the address it prints. Tests: `python test_records.py`

## How records are protected

- What is typed about patients is encrypted (AES-256-GCM) before it is written to disk, including drafts and backups. Entry types, dates, internal numbers and the activity log are not encrypted. They contain no names or notes.
- The key is unlocked by the password or the recovery code. If both are lost, the records are lost.
- Changes add a version. Nothing is overwritten or deleted by the app. Someone with full control of the computer could still alter the file or the log.
- The screen locks after 10 minutes without use. Five wrong passwords start a waiting period.
- An encrypted backup is saved to `Documents\Patient Management Software backups` on every lock and close; the newest 30 are kept.

There is no second sign-in code: with the file on one computer, it would not protect a stolen copy. A long password, the Windows sign-in and BitLocker do.

## Restoring a backup

Close the app. Copy a backup into `%LOCALAPPDATA%\Patient Management Software` and rename it `practice.db`, keeping the old file under another name.

## Before real patients

1. Dr Anugraha reviews the forms, risk rules and wording, and tries every task with made-up patients
2. An independent security check
3. A legal adviser confirms consent, how long to keep records, patient copies, erasure requests and prescription contents
4. BitLocker and a Windows password are on, a backup has been restored on another computer, and backups are kept off-site
5. A written plan for who reaches urgent patients when Dr Anugraha is ill or locked out
6. Set `PRACTICE = False` in `app.py`. This starts a new, empty records file

## Not included

Interaction or dose checks, automatic reminders, video calls, online payments, and links to the clinic website or ABDM.
