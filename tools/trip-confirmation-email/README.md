# Trip confirmation email

The email a guest gets once every night of their trip is booked. It is its own Google Apps Script project (called "Trip Confirmation Email" in Zane's account), separate from the first booking email (`tools/booking-email`), so a change here can't affect that one.

It has the trip details, each night's hut, the trip sheet (PDF attached), the app code, and buttons to three Google Forms:
- **Traveler form and waiver:** one person can fill it in for up to 6 travelers. Everyone reads the waiver first, then each traveler has their own pages and signs with their own typed name.
- **Travel insurance:** once per policy, with the names it covers.
- **Travel plans (optional, every question too):** flights and hotels before and after the trip.

## Using it

Everything happens in the Google Sheet **Contour Expeditions: guest bookings**, one row per booking.

1. Fill in a row for the booking and leave **App code** empty (one is made). Paid website bookings appear by themselves if you added the Stripe key.
2. Book the huts. Add each hut's booking code if there is one.
3. In the **Email** column choose one of these. It happens within 5 minutes, also from the Sheets app on a phone.
   - **Send test to Zane:** see it first.
   - **Make a Gmail draft:** the finished email, with the PDF, waits in the Drafts of zane@. Open it, change anything or add a personal message, and press **Send**. The row changes to **Sent** within 5 minutes of the draft leaving Drafts (also if you delete it, so choose **Make a Gmail draft** again if you did).
   - **Send to guest:** sends it as it is.
4. The **Email** column then shows the result, and it stays there:
   - **Sent:** the guest's email has gone. It stays Sent even if you send yourself another test later.
   - **Test sent:** only zane@ got it, not the guest. Until `confirmationsLive` is run, "Send to guest" ends here too.
   - **Draft ready:** a draft is waiting in Gmail.
   - **Not sent yet:** nothing has gone, or the send failed.

   Rows are light red when not sent yet, light yellow when in progress or testing, and light green when sent. **What happened** says more, or why it failed.
5. **Traveler forms** and **Insurance** count the people we have answers for ("1 of 2", by name, so a name spelled two ways counts twice). **Travel plans** says if they've been received. zane@ gets a short note each time. The answers stay in the Google Forms.

Claude can do steps 1 to 3 too: the sheet was made with the Google account connected to Claude and shared with zane@ (2026-12-24).

In a draft, leave the buttons, the app code and the waiver lines as they are: the buttons carry the guest's own form links.

## Set it up (Zane, about 10 minutes, on a computer, signed in as zane@contour-expeditions.com)

If `Confirmation.gs` was already added to the **Booking emails** project, undo that first: run `confirmationsOff` there, delete the `Confirmation` file, and put back that project's own `Code.gs` and `appsscript.json` from `tools/booking-email`.

1. Open https://script.google.com and click **New project**. Name it `Trip confirmations`.
2. Delete what's in the editor, paste all of `Code.gs`, and save.
3. Click the gear on the left (**Project Settings**) and tick **Show "appsscript.json" manifest file in editor**.
4. Go back to the **Editor** (`< >`), open `appsscript.json`, replace everything in it with this folder's `appsscript.json`, and save. It lets the script send email and make drafts, but not read the inbox.
5. Open `Code.gs`, pick `setUpConfirmations` next to **Run** and click **Run**. Accept the permissions. This connects the bookings sheet and makes the three forms. It can take a few minutes, because the traveler form is long; if it stops partway, run it again. The log shows the links to the sheet and the forms.
6. Open the traveler form's link in a private browser window. If it asks you to sign in, open the form in Google Forms and set the **Responders** (next to **Publish**) to **Anyone with the link**. Do the same for the other two forms.
7. In the sheet, set the sample row's **Email** to **Send test to Zane**, and once that has arrived, to **Make a Gmail draft**.

**Optional: add paid website bookings to the sheet by themselves.** Make a second Stripe key like the one for the booking email (custom permissions, **Checkout Sessions**, **Coupons** and **Promotion Codes** set to **Read**, everything else **None**), add it under **Project Settings > Script Properties** as `STRIPE_KEY`, and run `setUpConfirmations` again. Use a test key until launch. Don't paste the key anywhere else, including chat.

**Going live:** until you run `confirmationsLive`, "Send to guest" and drafts are only addressed to zane@. Run it once the waiver has been approved. If the text of the waiver changes, Claude updates `Code.gs` in Google and the form follows within 5 minutes, with the same link and answers (`updateWaiver`; zane@ gets an email). If a question or a waiver heading changes, run `remakeForms` too, which makes new forms. **To stop:** run `confirmationsOff`.

## Still open

- The app isn't in the stores, so the email says the download link will follow, and the App Store and Google Play badges go to the app section of the website. When it is, fill in `APP_LINKS` and email the link to guests who were already confirmed.
- A new app code does nothing until the booking is in the app (`app/src/lib/bookings.ts`), and that file is in this public repo: never put a real guest's name or hut codes there. The app should read bookings from the sheet instead (to-do T181).
- The privacy policy doesn't list travel plans (flights and hotels) yet: Zane has a suggested line to OK before going live.
- Ask the lawyer about typed signatures, and about one person filling in the form for a group.
- Delete health answers within 12 months of the trip (privacy policy).

## For Claude

- `node tools/trip-confirmation-email/test.js [preview folder]` tests it with made-up bookings. It also checks prices against `payments.py`, and that the code copied from `tools/booking-email/Code.gs` (trip list, Stripe, dates, signature) is still the same in both. Change a shared helper in both places.
- Trips come from the website's list (`tools/site-builder/trip_emails.py`, published as `assets/data/trips.json`), also the huts, facts and trip sheet name. Nothing about a trip is typed in here.
- The sheet's **Trip ID** column ties a row to its trip. The script fills it in from the Trip column. After a rename on the website, `syncTrips` updates the Trip list and the names in the rows. Rows typed in by Claude only need the Trip name, as it is now. A trip with more nights gets its own booking code columns.
- **Discount** (last column, added by the script): the discount code's percentage. Website bookings fill it in; for a booking typed in by hand, type `10%`. It lowers the balance in the email. See `tools/trip-codes.md`.
- The copy in Google doesn't update itself. Update it with `clasp` on Zane's Mac (see CLAUDE.md, "Updating the email scripts in Google"), or ask Zane to paste the change.
- Guests see bookings@ as the sender (`SENDER`). Copies, alerts, tests and drafts are with zane@ (`OWNER`), because Gmail doesn't put mail you send to your own alias in the inbox.
- The row colors and the Email list live in the sheet itself (conditional formatting and data validation), set 2026-12-26. `makeSheet` only sets them on a new sheet. The Email list refuses anything not on it, so add a new status to the sheet before updating the script.
