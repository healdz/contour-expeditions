# Guest booking email

Emails each guest from Contour's own Google account after they pay on the website. `Code.gs` runs in Google Apps Script every 5 minutes, reads completed checkouts from Stripe, and sends:

- **Card, or a bank payment that has cleared:** "We have your deposit" (or "payment", when paid in full).
- **Bank payment still clearing:** a short note, then the email above once the money arrives.
- **Anything that doesn't add up** (no start date, unexpected amount): an email to info@ only, so Zane can write to the guest.

It works even if the guest closes the page after paying. It can send email but can't read the inbox, and the Stripe key can only read checkouts. Not installed yet (2026-12-23): wording edited by Zane, waiting on the setup below.

## Set it up (Zane, about 10 minutes, on a computer)

Start with Stripe's **test** key. With a test key, every email goes to info@ and never to a guest.

1. **Stripe key.** In the Stripe sandbox, open https://dashboard.stripe.com/test/apikeys, click **Create secret key**, choose **custom permissions**, name it `Booking emails`, set **Checkout Sessions** to **Read** and leave everything else at **None**. Click **Create key** and copy it (it is shown once and starts with `rk_test_`).
2. **Script.** Signed in as the Contour Google account, open https://script.google.com and click **New project**. Name it `Booking emails`. Delete what's in the editor, paste all of `Code.gs`, and save.
3. **Add the key.** Click the gear (**Project Settings**), then **Add script property**. Property: `STRIPE_KEY`. Value: the key. Save. Don't paste the key anywhere else, including chat.
4. **See the emails.** Back in the editor, pick `sendSamples` next to **Run** and click **Run**. Google asks for permission the first time. Six samples arrive at info@.
5. **Switch it on.** Pick `turnOn` and click **Run**. Then make a test booking; the email arrives at info@ within about 5 minutes, titled `[TEST]`.

**Going live:** make the same key in the live account (starts with `rk_live_`), replace the `STRIPE_KEY` value, and run `turnOn` again. From then on emails go to guests, with a copy to info@. **To stop:** run `turnOff`.

## When a guest replies about the balance

The email offers a different card or paying early. The automatic charge always uses the original card or bank account and doesn't know about either, so in both cases, before the charge date:

1. Send the guest a Stripe payment link or invoice for the balance.
2. Once it's paid, open the guest in Stripe (**Customers**) and under **Metadata** add `balance` with the value `skip`. Without this they're charged a second time.

## For Claude

- `node tools/booking-email/test.js [preview folder]` tests it with made-up bookings and checks prices against `payments.py`. Run it after changing a price, deposit or trip, and ask Zane to paste the new `Code.gs`: the copy in Google doesn't update itself.
- Keep the wording in line with the booking received page, the Terms (3 business days, 45-day balance) and the cancellation policy (90 days).
- Sender (owner, 2026-12-23): the "From" address is the Google account that runs the script (zane@), with info@ in the sign-off and as the reply address. Zane may move to bookings@ later: create the address first, then change `OWNER` (sign-off, replies, copies and alerts). A different "From" needs `GmailApp` and full Gmail access, or a bookings@ account running the script.
- A new payable trip needs an entry in `TRIPS`.
- Google Workspace allows 1,500 recipients a day; the script needs far less than its daily running time.
