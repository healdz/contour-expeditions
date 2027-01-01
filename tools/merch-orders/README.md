# Merchandise orders

Takes the shop's orders. `Code.gs` runs in Google Apps Script, in Contour's own Google account:

1. **Payment.** The shop's payment button sends the cart to the script. The script looks up every price itself (`tools/site-builder/shop/shop.json` on GitHub) and opens a Stripe payment page (card or bank, US addresses only).
2. **Order.** Every 5 minutes it looks for paid orders. Each one is saved at Printful as a **draft**, and Zane gets an email with the items and address. Nothing is made or charged until Zane presses Confirm at Printful. A bank payment only counts once it has cleared.

Without a Printful key, the email has everything needed to enter the order by hand. If something doesn't add up, or Printful refuses the order, the email says so and nothing is sent on. The customer gets our own confirmation and tracking emails, and a receipt from Stripe.

The copy in Google was brought up to date on 2026-12-31 (version 7 of the deployment, with the clothing colors, discount codes and the free shipping rule for the steel bottles, still in test mode). Zane allowed it to read the codes Sheet the same day, and carts with an at-cost code came out right to the cent.

Built 2026-12-30. Installed 2026-12-30 in **test mode** (Stripe sandbox key, no Printful key) as "Merchandise orders", script ID `1Gdv94WbE16VgN7s1oQNLxYmVouvz35uY3wM0KZy0_YdpWbSOQ89Poomv`, web app address:

`https://script.google.com/macros/s/AKfycbwVyh3L6KR_d_l9JeHgOC0CGmaaUvfPUtjq8PSlZKv2GTDXRJCrZ3l79mUx3CXf8X59/exec`

To update it, push the code and point this same deployment at a new version, so the address stays the same. A cart opens a sandbox payment page (checked). The website isn't connected to it yet. Gift cards can't be bought until the script can issue and redeem codes.

## Set it up in test mode (Zane, about 10 minutes, on a computer)

1. **Stripe key.** In the Stripe sandbox, open https://dashboard.stripe.com/test/apikeys, click **Create secret key**, choose **custom permissions**, name it `Merchandise orders`, set **Checkout Sessions** to **Write** and leave everything else at **None**. Create it and copy it (it starts with `rk_test_`). Never paste a key in chat.
2. **Script.** Signed in as zane@contour-expeditions.com, open https://script.google.com and click **New project**. Name it `Merchandise orders`. Delete what's in the editor, paste all of `Code.gs`, and save. Add a second script file called `Emails` and paste in `Emails.gs`.
3. **Settings.** Click the gear on the left (**Project Settings**). Tick **Show "appsscript.json" manifest file in editor**. Under **Script Properties**, add `STRIPE_KEY` with the key, and save. Back in the **Editor**, replace everything in `appsscript.json` with this folder's `appsscript.json`, and save.
4. **Switch it on.** Open `Code.gs`, pick `turnOn` next to **Run**, click **Run**, and allow what Google asks for.
5. **Web address.** Click **Deploy**, **New deployment**, the gear, **Web app**. Execute as **Me**, access **Anyone**. Click **Deploy** and send Claude the web app address (it isn't secret).

**Printful, once the account and products exist:** in Printful, make a private token for the store with permission to view and manage orders, and add it as the Script Property `PRINTFUL_KEY`.

**Going live:** put a live Stripe key (`rk_live_`) in `STRIPE_KEY`, run `turnOn` again, and turn on receipts for successful payments in Stripe (**Settings**, **Customer emails**). **Fully automatic orders**, once the first ones have gone well: add the Script Property `AUTO_CONFIRM` with the value `yes`. **To stop:** run `turnOff`, and take the shop off the website.

## Discount codes (2026-12-31)

Codes are rows in the private Google Sheet "Contour shop: discount codes and costs (private)", tab **Codes**: the code, `10%` or `At cost`, On or Off, how many orders may use it, the last day, one email it's locked to, and a note. A change counts at once, with nothing to install. **Times used** fills in after each paid order.

- The script never lets a code take an order below our cost: making it, shipping it, Printful's sales tax (12% to be safe; set it to 0 in **Settings** once Printful has the resale certificate) and the card fee. Then the cart says it's the lowest price we can offer.
- Costs come from the **Costs** and **Shipping** tabs. Refresh them when Printful changes its prices, and add a row for each new item or size. On 2026-12-31 the shipping sum matched Printful's own estimate for a mixed cart to the cent.
- Not in the costs: the one-time $6.50 to set up each stitched logo.
- Trip codes are Stripe promotion codes and don't work here. These codes don't exist at Stripe, so they don't work on trips.
- `OPEN` (Script Property): `yes` lets anyone order. Without it, a live shop only takes orders with a code. A test key doesn't need it.
- `node tools/merch-orders/test.js` checks 3,000 made-up carts against made-up costs.

## For Claude

- `node tools/merch-orders/test.js` tests it with made-up carts and orders. Run it after changing `Code.gs` or `shop.json`. After updating the copy in Google, a new version of the web app must also be deployed (**Manage deployments**, edit, **New version**), or the old code keeps answering.
- `SHOP_ORDERS` in `build.py` is the web app address. Empty: the payment button only shows a note. To try it in the preview: `CONTOUR_SHOP_ORDERS=<address>` before `build_preview.py`, opened from a local server. The payment page returns to the live merchandise page.
- Printful items are found by our own item code as the external ID of the variant: product, trip, cut, size, color, such as `hoodie-hex.vajolet.women.M` or `fivepanel.khaki` or `hoodie-ridge.L.forest-green`. Set these when making the products there. Not checked against a real Printful account yet.
- The order's number at Printful is the Stripe payment number, so an order can't be made twice.
- Shipping ($9, or $5 for stickers only) and the prices are in `shop.json`. Zane agreed to all of them on 2026-12-31.
- Sales tax isn't collected. Settle that before opening.

## Order numbers, free shipping, receipts and tracking (2026-12-31)
- Each payment gets an order number such as `CE-7KQ4XM`. It is in the payment's `order` metadata, its description, the order email and the thank-you message on `/trip-catalog?order=<number>`. Printful keeps the Stripe payment number as its own reference, which is what stops a second copy of an order.
- Orders of `shipping.freeFrom` dollars of items or more ship free. Items with `notForFree` (the two 17 oz steel bottles) don't count toward that amount (since 2026-12-31, script version 7). The limit is in `shop.json` on `main`, so changing it needs no Google update. The script stops if the limit is missing, so it must stay in the file.
- Stripe emails receipts in live mode only, after "Successful payments" is turned on at https://dashboard.stripe.com/settings/emails. Test payments never send one.
- Tracking: see "Customer emails" and "Order page" below.
- Colors: the order email gives Printful's own name for each clothing color (`fabric` in `shop.json`), such as Pepper for a grey T-shirt. Pick that one when entering an order by hand: Printful also has a color called "Grey" that isn't ours.
- **Customer emails (Zane's OK, 2026-12-31):** `Emails.gs` writes them, `Code.gs` sends them from info@. Both files go into Google. (1) The order confirmation goes out with Zane's order email, once the payment has cleared. (2) Once an hour the script asks Printful about shipments and sends one email for each package that has a tracking link. With a test key they all go to Zane, marked [TEST]. No phone number in them (Zane): questions go to a reply or the contact page. Pictures of both: `node tools/merch-orders/preview_emails.js OUT_DIR`.
- **Order page:** "Track Your Order" opens `/order#<number>` (`build_order()` in `build.py`, "Order page" in `main.js`). It sends `{"track": "<number>"}` to the script and shows the items, how far the order is, and the tracking links. It never shows a name, address or price, because anyone with the number can open it.
- **Tracking needs `PRINTFUL_KEY`,** and only works for orders the script sent to Printful. For an order entered there by hand, the page stays on "Being Made" and the customer gets no tracking email, so send the link yourself. Not checked with a real shipment yet.
