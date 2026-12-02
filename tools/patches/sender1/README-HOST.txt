Collaborative Architecture website, patch 2026-12-02-sender1: the emails of the contact form are sent as
websitemails@collaborativearchitecture.com

This is a small patch for a server that shows version 2026-12-01-press1 (checked live on 2 December 2026). It holds two files
and no password or key.

1. Upload the CONTENTS of the folder "upload" over the site:
     api/lib.php      replaces the file of the same name
     version.txt      replaces the file of the same name
   Do not touch api/mail.php, api/mailchimp.php, api/security.php or api/config.php. No page, script, style or server rule
   changes, so there is nothing to purge in Cloudflare.

2. What it does. The form emails still go out through Google with the press@ account, as now. Their sender line changes from
   press@ to "Collaborative Architecture website <websitemails@collaborativearchitecture.com>", so each mailbox can file the
   website's emails by their sender. websitemails@ is an alias of press@ that the studio adds in Google. Until the studio
   has added it, Google puts press@ back as the sender by itself and every email is delivered as before: nothing can break
   in the meantime, and the upload does not have to wait for the studio.
   The newsletter notice keeps its own sender (newsletter@). A mailbox that has its own app password in api/mail.php keeps
   sending as itself.

3. Optional setting. To use another alias, or none, add one line to api/mail.php on the server, inside the list:
       'send_as' => 'another-alias@collaborativearchitecture.com',     or     'send_as' => '',
   Without that line the sender is websitemails@collaborativearchitecture.com.

4. Check: https://collaborativearchitecture.com/version.txt shows version 2026-12-02-sender1. Then open the mail check
   (https://collaborativearchitecture.com/api/mail-check.php?key=KEY&send=all, KEY being check_key in api/mail.php) or send one
   inquiry from the Contact page: the email arrives as before. Once the studio has added the alias, its sender reads
   websitemails@collaborativearchitecture.com.

5. Reply to the studio that version 2026-12-02-sender1 is live.

Tried before sending: on a stand-in mail server, five set-ups (the default, the setting empty, another alias, a mailbox with its
own app password, a mailbox whose own password is wrong). In each one every email was sent, with the expected sender, and
"Reply-To" still names the visitor.
