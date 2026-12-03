Collaborative Architecture website, patch 2026-12-03-sender2: the contact form's emails, and vendor enquiries sent by vendors@

This patch is for a server that shows version 2026-12-01-press1 (checked live on 3 December 2026). It replaces patch
2026-12-02-sender1, which was not uploaded: upload this one instead. It holds no password or key.

1. Upload the CONTENTS of the folder "upload" over the site:
     api/lib.php           replaces the file of the same name
     api/mail.sample.php   replaces the file of the same name (a template, closed to the web; it never runs)
     version.txt           replaces the file of the same name
   Do not replace api/mail.php, api/mailchimp.php, api/security.php or api/config.php. No page, script, style or server rule
   changes, so there is nothing to purge in Cloudflare.

2. One setting on the server, once the studio sends it: the app password of vendors@.
   The studio will send you a Google app password for vendors@collaborativearchitecture.com, separately and not in this
   package. Put it in api/mail.php on the server, in the list "accounts" (if there is no api/mail.php yet, copy
   api/mail.sample.php to api/mail.php first):
       'vendors@collaborativearchitecture.com' => 'the app password',
   Leave every other line as it is. The spaces Google shows inside the password can stay.
   With it, the Vendors form's emails go out through vendors@ itself, so press@ no longer keeps a copy of them. Without it,
   or if that password ever stops working, they go out through press@ as today and still arrive at vendors@.

3. What the emails look like afterwards
     Client, Consultants, Research   to enquiry@, sent through press@, sender "Collaborative Architecture website
                                     <websitemails@collaborativearchitecture.com>" (websitemails@ is an alias of press@)
     Vendors                         to vendors@, sent by vendors@ itself (step 2), sender vendors@
     Newsletter sign-up notices      unchanged: from and to newsletter@, sent through press@
   Every email still carries "Reply-To" with the visitor's address, so the studio's replies go to the visitor.

4. Check, and send the test emails (please do this part; the studio checks the mailboxes)
   - https://collaborativearchitecture.com/version.txt shows version 2026-12-03-sender2.
   - Open https://collaborativearchitecture.com/api/mail-check.php?key=KEY&send=all
     KEY is check_key in api/mail.php. If it is empty, put any 32 or more random letters and digits there first, and keep it
     to yourself. The page sends one test email through the live server to each mailbox, the same way the forms do:
     enquiry@ (Client, Consultants, Research), studio@ (Career), vendors@ (Vendors) and newsletter@ (sign-up notices). Each
     subject begins "Website mail check".
   - On that page every "test_email" line should read "handed to the mail server". Under "google_accounts",
     "own_app_password" lists vendors@ once step 2 is done, and the Vendors line then reads: leaves_through Google
     (smtp.gmail.com) as vendors@collaborativearchitecture.com.

5. Reply to the studio with: version 2026-12-03-sender2 is live, whether step 2 is done, and the time you opened the mail
   check, with a copy of what the page showed (it holds no password or key).

Tried before sending, on a stand-in mail server: vendors@ with its own app password (the vendor email is sent by vendors@,
Reply-To the visitor); no app password (sent through press@ as websitemails@); a wrong app password (falls back to press@,
nothing lost). The enquiry and newsletter emails went out as described above in all three. The sender1 set-ups (the default,
the setting empty, another alias, a mailbox with its own app password, a wrong one) still pass.
