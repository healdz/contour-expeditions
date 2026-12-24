# Guest emails: booking received, and trip confirmed

Two emails, one Google Apps Script project. `Code.gs` sends the first one when a guest pays. `Confirmation.gs` sends the second one when every night is booked and Zane says so.

## 1. Booking email

Emails each guest from Contour's own Google account after they pay on the website. `Code.gs` runs in Google Apps Script every 5 minutes, reads completed checkouts from Stripe, and sends:

- **Card, or a bank payment that has cleared:** "We've received your deposit" (or "payment", when paid in full).
- **Bank payment still clearing:** a short note, then the email above once the money arrives.
- **Anything that doesn't add up** (no start date, unexpected amount): an email to zane@ only, so Zane can write to the guest.

It works even if the guest closes the page after paying. It can send email but can't read the inbox, and the Stripe key can only read checkouts. Installed 2026-12-23 with the sandbox key; card and bank test bookings both worked. Still to do: the live key at launch.

## Set it up (Zane, about 10 minutes, on a computer)

Start with Stripe's **test** key. With a test key, every email goes to zane@ and never to a guest.

1. **Sender address.** In Gmail (signed in as zane@contour-expeditions.com), click the gear, **See all settings**, **Accounts**. Next to **Send mail as**, check that bookings@contour-expeditions.com is listed. If it isn't, click **Add another email address** and add it. Without this, emails show zane@ as the sender.
2. **Stripe key.** In the Stripe sandbox, open https://dashboard.stripe.com/test/apikeys, click **Create secret key**, choose **custom permissions**, name it `Booking emails`, set **Checkout Sessions** to **Read** and leave everything else at **None**. Click **Create key** and copy it (it is shown once and starts with `rk_test_`).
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

## 2. Trip confirmation email

Sent from the Google Sheet **Contour Expeditions: guest bookings**, one row per booking. It has the trip details, each night's hut, the trip sheet (PDF attached), the app code, and buttons to three Google Forms:
- **Traveler form and waiver:** one person can fill it in for up to 6 travelers. Everyone reads the waiver first, then each traveler has their own pages and signs with their own typed name.
- **Travel insurance:** once per policy, with the names it covers.
- **Travel plans (optional, every question too):** flights and hotels before and after the trip.

**Using it**
1. A paid website booking appears in the sheet by itself. For any other booking, fill in a row (leave **App code** empty and one is made).
2. Book the huts. Add each hut's booking code if there is one.
3. Set **Email** to **Send test to Zane** to see it first, or **Send to guest** to send it. It goes out within 5 minutes, also when you do this from the Sheets app on a phone. **What happened** says if it was sent, or why not.
4. **Traveler forms** and **Insurance** count the people we have answers for ("1 of 2", by name, so a name spelled two ways counts twice). **Travel plans** says if they've been received. zane@ gets a short note each time. The answers stay in the Google Forms.

Claude can do steps 1 to 3 too, once the sheet is shared with the Google account connected to Claude.

**Set it up (about 10 minutes, on a computer, in the same "Booking emails" project)**
1. In https://script.google.com open **Booking emails**. Open `Code.gs`, replace everything with the new `Code.gs`, and save.
2. Next to **Files**, click **+**, choose **Script** and name it `Confirmation`. Replace what's in it with all of `Confirmation.gs`, and save.
3. Open `appsscript.json`, replace everything with the new one, and save. It adds permission to use Google Sheets and Forms.
4. In `Confirmation.gs`, pick `setUpConfirmations` next to **Run** and click **Run**. Accept the permissions. It can take a few minutes, because the traveler form is long; if it stops partway, run it again. The log shows the links to the sheet and the three forms.
5. Open the traveler form's link in a private browser window. If it asks you to sign in, open the form in Google Forms and set the **Responders** (next to **Publish**) to **Anyone with the link**. Do the same for the other two forms.
6. In the sheet, set the sample row's **Email** to **Send test to Zane**. The email arrives at zane@ within 5 minutes.
7. Share the sheet (as Editor) with the Google account you connected to Claude, if you want Claude to send confirmations for you.

**Going live:** until you run `confirmationsLive`, "Send to guest" only sends to zane@. Run it once the waiver has been approved. If the waiver or a question changes, Claude updates `Confirmation.gs`, you paste it again and run `remakeForms`. **To stop:** run `confirmationsOff`.

**Still open**
- The app isn't in the stores, so the email says the download link will follow, and the App Store and Google Play badges go to the app section of the website. When it is, fill in `APP_LINKS` and email the link to guests who were already confirmed.
- A new app code does nothing until the booking is in the app (`app/src/lib/bookings.ts`), and that file is in this public repo: never put a real guest's name or hut codes there. The app should read bookings from the sheet instead (to-do T181).
- The privacy policy doesn't list travel plans (flights and hotels) yet: suggest a line to Zane before going live.
- Ask the lawyer about typed signatures, and about one person filling in the form for a group.
- Delete health answers within 12 months of the trip (privacy policy).

## For Claude

- `node tools/booking-email/test.js [preview folder]` tests it with made-up bookings and checks prices against `payments.py`. Run it after changing a price, deposit or trip, and ask Zane to paste the new `Code.gs`: the copy in Google doesn't update itself.
- Keep the wording in line with the booking received page, the Terms (3 business days, 45-day balance) and the cancellation policy (90 days).
- Sender (owner, 2026-12-23): guests see bookings@ as the sender, in the sign-off and as the reply address (`SENDER`). Copies, alerts and test emails go to zane@ (`OWNER`), not info@: Gmail doesn't put mail you send to your own alias in the inbox. It uses the Gmail advanced service with the send-only permission in `appsscript.json`; `GmailApp` would need full access to the inbox.
- A new payable trip needs an entry in `TRIPS`, and one in `CONFIRM` (`Confirmation.gs`).
- Google Workspace allows 1,500 recipients a day; the script needs far less than its daily running time.
