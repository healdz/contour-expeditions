# Guest booking email

Emails each guest from Contour's own Google account after they pay on the website. `Code.gs` runs in Google Apps Script every 5 minutes, reads completed checkouts from Stripe, and sends:

- **Card, or a bank payment that has cleared:** "We've received your deposit" (or "payment", when paid in full).
- **Bank payment still clearing:** a short note, then the email above once the money arrives.
- **Anything that doesn't add up** (no start date, unexpected amount): an email to zane@ only, so Zane can write to the guest.

It works even if the guest closes the page after paying. It can send email but can't read the inbox, and the Stripe key can only read checkouts. Installed 2026-12-23 with the sandbox key; card and bank test bookings both worked. Still to do: the live key at launch.

## Set it up (Zane, about 10 minutes, on a computer)

Start with Stripe's **test** key. With a test key, every email goes to zane@ and never to a guest.

1. **Sender address.** In Gmail (signed in as zane@contour-expeditions.com), click the gear, **See all settings**, **Accounts**. Next to **Send mail as**, check that bookings@contour-expeditions.com is listed. If it isn't, click **Add another email address** and add it. Without this, emails show zane@ as the sender.
2. **Stripe key.** In the Stripe sandbox, open https://dashboard.stripe.com/test/apikeys, click **Create secret key**, choose **custom permissions**, name it `Booking emails`, set **Checkout Sessions**, **Coupons** and **Promotion Codes** to **Read** and leave everything else at **None**. Click **Create key** and copy it (it is shown once and starts with `rk_test_`).
3. **Script.** In the same Google account, open https://script.google.com and click **New project**. Name it `Booking emails`. Delete what's in the editor, paste all of `Code.gs`, and save.
4. **Permissions file and key.** Click the gear on the left (**Project Settings**).
   - Tick **Show "appsscript.json" manifest file in editor**.
   - Under **Script Properties**, click **Add script property**. Property: `STRIPE_KEY`. Value: the key. Save. Don't paste the key anywhere else, including chat.
   - Go back to the **Editor** (`< >` on the left), open `appsscript.json`, replace everything in it with this project's `appsscript.json`, and save. This lets the script send email without being able to read the inbox.
5. **See the emails.** Open `Code.gs` in the editor, pick `sendSamples` next to **Run** and click **Run**. Google asks for permission the first time. Six samples arrive at zane@. Check that they come from bookings@. If they aren't in the inbox, look in **Sent**.
6. **Switch it on.** Pick `turnOn` and click **Run**. Then make a test booking; the email arrives at zane@ within about 5 minutes, titled `[TEST]`.

**Going live:** make the same key in the live account (starts with `rk_live_`), replace the `STRIPE_KEY` value, and run `turnOn` again. From then on emails go to guests, with a copy to zane@. **To stop:** run `turnOff`.

## When a guest replies about the balance

The email offers a different card or paying early. The automatic charge always uses the original card or bank account and doesn't know about either, so in both cases, before the charge date:

1. Send the guest a Stripe payment link or invoice for the balance.
2. Once it's paid, open the guest in Stripe (**Customers**) and under **Metadata** add `balance` with the value `skip`. Without this they're charged a second time.

## Discount codes

A code takes a percentage off the whole trip price, all from the balance, not the deposit. The email shows the lower balance (or the lower amount when paid in full) and a "Discount" line. To read the code, the Stripe key needs **Coupons** and **Promotion Codes** set to **Read**, as well as Checkout Sessions. Without that, or if the discount isn't a whole percentage up to 50%, zane@ is told and the guest isn't emailed. See `tools/trip-codes.md`.

## For Claude

- `node tools/booking-email/test.js [preview folder]` tests it with made-up bookings and checks prices against `payments.py`. Run it after changing `Code.gs`, then update the copy in Google (CLAUDE.md, "Updating the email scripts in Google"): it doesn't update itself.
- Keep the wording in line with the booking received page, the Terms (3 business days, 45-day balance) and the cancellation policy (90 days).
- Sender (owner, 2026-12-23): guests see bookings@ as the sender, in the sign-off and as the reply address (`SENDER`). Copies, alerts and test emails go to zane@ (`OWNER`), not info@: Gmail doesn't put mail you send to your own alias in the inbox. It uses the Gmail advanced service with the send-only permission in `appsscript.json`; `GmailApp` would need full access to the inbox.
- Trip names, prices and huts come from https://contour-expeditions.com/assets/data/trips.json at every check (`loadTrips`), made from `tools/site-builder/trip_emails.py`. A new or renamed trip needs no change here. If the list can't be read, the last good copy (in Script Properties, `trip_...`) is used; with no copy, nothing is sent and the next check tries again.
- Google Workspace allows 1,500 recipients a day; the script needs far less than its daily running time.
