# Trip discount codes

A code takes a percentage off the **whole trip price**, for everyone on that booking. All of it comes off the balance. The deposit never changes (Zane, 2026-12-31). Guests who pay in full get the same discount on that payment.

**The first guests' offer (Zane, 2026-12-31):** `CONTOUR10`, 10% off the trip price, for the first 12 bookings. It replaced the $100 founding guest offer. Everyone uses the same code, and Stripe stops it after 12 bookings.

| 2 people, Via Alpina, 10% off | Without a code | With a code |
| --- | --- | --- |
| Deposit today | $400 | $400 |
| Balance, 45 days before | $1,300 | $1,130 |
| Total | $1,700 | $1,530 |
| Or paid in full today | $1,700 | $1,530 |

## Give someone the code

Send the code, or a link that fills it in: `https://contour-expeditions.com/reserve?trip=swiss-via-alpina&code=CONTOUR10` (or `trip=dolomites-hut-to-hut-vajolet`). On the payment page for a deposit it shows as `CONTOUR10, 10% off, $0.00`, because the discount comes off later. The booking email shows the lower balance.

## Make another code, such as friends and family

1. In Stripe, open **Product catalog**, then **Coupons**. For another 10% code, open **10% off your trip**. For another percentage, click **New**, choose **Percentage discount**, turn on **Apply to specific products** and pick **Trip balance (not due today)** and each trip's full-price product, never a deposit product.
2. Next to **Promotion codes**, click **+** and type the code. Letters, numbers and dashes only.
3. Limit how many times it can be used, and add an expiry date if you want one.
4. Add the code to `CODES` in `tools/site-builder/payments.py` and rebuild (Claude can do this). Then "Your Trip" on the booking page shows the discount and the total after it. Only a scrambled form of the code goes in the file. Without this the code still works, but the page says the discount is checked on the payment page.

To cancel a code, open the coupon, click the three dots beside the code, then **Archive promotion code**. If a guest cancels, their use of the code still counts.

## Rules

- **Percentages only**, whole numbers up to 50%. With a dollar amount nothing is charged automatically and Zane is told.
- **Every trip coupon covers "Trip balance (not due today)" and the trips' full-price products, never a deposit product.** The balance product is a $0 line on every deposit payment link. That is how Stripe checks and counts a code without changing the deposit, and why trip codes don't work on merchandise. Stripe can't change the list later, so a new bookable trip needs a new coupon.
- Merchandise codes are separate (see `tools/merch-orders/README.md`) and must never be Stripe promotion codes without a product limit: they would take money off the deposit.
- Trips booked by request (guided trips and groups of 7 or more) don't take codes online. Zane takes the discount off the payment link by hand.
- Never write a guest's name or a personal code in this repo. It's public.

## Before live mode

- In the live account, make the product "Trip balance (not due today)" with a $0 price, and add it as the second line (quantity 1) on every live deposit link. Turn on `allow_promotion_codes` on every live deposit and "full" link, with the same text as the sandbox links.
- Make the coupon (10%, that product and both trips' full-price products) and the code `CONTOUR10` with a limit of **12 uses**. The sandbox code has no limit, so tests don't use up the offer.
- Three keys need **Coupons** and **Promotion Codes** set to **Read**, next to what they already have: `STRIPE_SECRET_KEY` for the balances, and `STRIPE_KEY` in both Google email scripts. Without it Zane is told about each booking with a code, and the guest isn't emailed.
