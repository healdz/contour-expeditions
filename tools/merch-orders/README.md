# Merchandise orders

Takes the shop's orders. `Code.gs` runs in Google Apps Script, in Contour's own Google account:

1. **Payment.** The shop's payment button sends the cart to the script. The script looks up every price itself (`tools/site-builder/shop/shop.json` on GitHub) and opens a Stripe payment page (card or bank, US addresses only).
2. **Order.** Every 5 minutes it looks for paid orders. Each one is saved at Printful as a **draft**, and Zane gets an email with the items and address. Nothing is made or charged until Zane presses Confirm at Printful. A bank payment only counts once it has cleared.

Without a Printful key, the email has everything needed to enter the order by hand. If something doesn't add up, or Printful refuses the order, the email says so and nothing is sent on. The customer's receipt comes from Stripe.

The code here is newer than the copy in Google since 2026-12-31 (sizes per item, and dashes in color codes): paste it in before connecting Printful.

Built 2026-12-30. Installed 2026-12-30 in **test mode** (Stripe sandbox key, no Printful key) as "Merchandise orders", script ID `1Gdv94WbE16VgN7s1oQNLxYmVouvz35uY3wM0KZy0_YdpWbSOQ89Poomv`, web app address:

`https://script.google.com/macros/s/AKfycbwVyh3L6KR_d_l9JeHgOC0CGmaaUvfPUtjq8PSlZKv2GTDXRJCrZ3l79mUx3CXf8X59/exec`

To update it, push the code and point this same deployment at a new version, so the address stays the same. A cart opens a sandbox payment page (checked). The website isn't connected to it yet. Gift cards can't be bought until the script can issue and redeem codes.

## Set it up in test mode (Zane, about 10 minutes, on a computer)

1. **Stripe key.** In the Stripe sandbox, open https://dashboard.stripe.com/test/apikeys, click **Create secret key**, choose **custom permissions**, name it `Merchandise orders`, set **Checkout Sessions** to **Write** and leave everything else at **None**. Create it and copy it (it starts with `rk_test_`). Never paste a key in chat.
2. **Script.** Signed in as zane@contour-expeditions.com, open https://script.google.com and click **New project**. Name it `Merchandise orders`. Delete what's in the editor, paste all of `Code.gs`, and save.
3. **Settings.** Click the gear on the left (**Project Settings**). Tick **Show "appsscript.json" manifest file in editor**. Under **Script Properties**, add `STRIPE_KEY` with the key, and save. Back in the **Editor**, replace everything in `appsscript.json` with this folder's `appsscript.json`, and save.
4. **Switch it on.** Open `Code.gs`, pick `turnOn` next to **Run**, click **Run**, and allow what Google asks for.
5. **Web address.** Click **Deploy**, **New deployment**, the gear, **Web app**. Execute as **Me**, access **Anyone**. Click **Deploy** and send Claude the web app address (it isn't secret).

**Printful, once the account and products exist:** in Printful, make a private token for the store with permission to view and manage orders, and add it as the Script Property `PRINTFUL_KEY`.

**Going live:** put a live Stripe key (`rk_live_`) in `STRIPE_KEY`, run `turnOn` again, and turn on receipts for successful payments in Stripe (**Settings**, **Customer emails**). **Fully automatic orders**, once the first ones have gone well: add the Script Property `AUTO_CONFIRM` with the value `yes`. **To stop:** run `turnOff`, and take the shop off the website.

## For Claude

- `node tools/merch-orders/test.js` tests it with made-up carts and orders. Run it after changing `Code.gs` or `shop.json`. After updating the copy in Google, a new version of the web app must also be deployed (**Manage deployments**, edit, **New version**), or the old code keeps answering.
- `SHOP_ORDERS` in `build.py` is the web app address. Empty: the payment button only shows a note. To try it in the preview: `CONTOUR_SHOP_ORDERS=<address>` before `build_preview.py`, opened from a local server. The payment page returns to the live merchandise page.
- Printful items are found by our own item code as the external ID of the variant: product, trip, cut, size, color, such as `hoodie-hex.vajolet.women.M` or `fivepanel.khaki` or `hoodie-ridge.L.forest-green`. Set these when making the products there. Not checked against a real Printful account yet.
- The order's number at Printful is the Stripe payment number, so an order can't be made twice.
- Shipping ($9, or $5 for stickers only) is a suggestion in `shop.json`, like the prices. Zane still has to confirm both.
- Sales tax isn't collected. Settle that before opening.
