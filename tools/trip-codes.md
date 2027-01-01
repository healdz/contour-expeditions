# Trip discount codes

**The first guests' offer (Zane, 2026-12-31):** 10% off for the first 12 bookings. One code per person, used once, within 60 days. It replaced the $100 founding guest offer.

A code takes a percentage off the whole trip price, for everyone on that booking.

| 2 people, Via Alpina, 10% off | Without a code | With a code |
| --- | --- | --- |
| Deposit today | $400 | $360 |
| Balance, 45 days before | $1,300 | $1,170 |
| Total | $1,700 | $1,530 |

Paying in full takes the percentage off the full price. A refund is based on what the guest paid.

## Make a code for someone

1. In Stripe, open **Product catalog**, then **Coupons**, and click **10% off your trip**.
2. Next to **Promotion codes**, click **+**.
3. Type the code, such as `FIRST-ANNA`. Letters, numbers and dashes only.
4. Limit it to 1 use, and set it to expire 60 days from today.
5. Send the guest the code, or a link that fills it in: `https://contour-expeditions.com/reserve?trip=swiss-via-alpina&code=FIRST-ANNA` (or `trip=dolomites-hut-to-hut-vajolet`).

To cancel a code, open the coupon, click the three dots beside the code, then **Archive promotion code**. The coupon's own limit caps the whole offer, however many codes exist. If a guest cancels, their code stays used: make a new one if you want to give it back.

## Rules

- **Percentages only**, whole numbers up to 50%. With a dollar amount the balance can't be worked out, so nothing is charged automatically and Zane is told.
- **Every coupon must be limited to the trip products** (`applies_to`: each trip's deposit and full-price product). Stripe can't change this later, so a new bookable trip needs a new coupon.
- Another discount, such as friends and family at 20%, is another coupon with the same limits.
- Merchandise codes are separate and must never be Stripe promotion codes without a product limit: they would work on trips too.
- Trips booked by request (guided trips and groups of 7 or more) don't take codes online. Zane takes the discount off the payment link by hand.
- Never write a guest's code or name in this repo. It's public.

## Before live mode

- Make the coupon in the live account, limited to the live deposit and full-price products, with a limit of 12 uses in total. (The sandbox coupon allows 25, so that tests don't use up the offer. Stripe can't change that limit later.)
- Turn on `allow_promotion_codes` on every live payment link, with the same text as the sandbox links.
- `STRIPE_SECRET_KEY` for the balances also needs to read Coupons and Promotion Codes. The key for the emails needs nothing extra.
- The updated `Code.gs` of both guest emails must be in Google first. The old ones treat a discounted payment as a wrong amount and tell Zane instead of emailing the guest.
