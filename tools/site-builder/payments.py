"""Online payments (Stripe Payment Links) for the reserve page.

How it works (set up 2026-12-18):
- Each trip that takes online payment has one Stripe Payment Link per group size (1-8 people),
  so the guest can't change the number of people at checkout.
- "deposit" links charge DEPOSIT per person and save the card for later (off-session).
  The daily job tools/stripe_balances.py charges the BALANCE per person BALANCE_DAYS before the start.
- "full" links charge the full price, used when the start date is BALANCE_DAYS days away or less,
  or when the guest chooses to pay in full on the last booking step (owner, 2026-12-23).
- The reserve page passes trip, start date and group to Stripe as client_reference_id,
  e.g. "swiss-via-alpina_2027-07-12_g2". The balance job reads the start date from it.

Discount codes (built 2026-12-31): each link has allow_promotion_codes on. Codes are Stripe promotion codes on a percentage coupon
that is limited (applies_to) to these trips' "deposit" and "full" products, so they never work on merchandise. Stripe takes the
percentage off what is paid today; stripe_balances.py takes the same percentage off the balance. How to make one: tools/trip-codes.md.
- A new trip's products must be added to the coupon, which means a new coupon: Stripe can't change applies_to later.

MODE:
- "off":  no payment step on the site.
- "test": payment step appears only after visiting /reserve?pay=test (sandbox links, test cards).
- "live": payment step shown to everyone. Switch to live links first.
Payment Links are public URLs, so they are safe in this (public) repo. Never put API keys here.
"""

MODE = "test"

PAYMENTS = {
    "swiss-via-alpina": {
        "name": "Swiss Via Alpina",
        "price": 850,
        "deposit": 200,
        "balance": 650,
        "balance_days": 45,
        "links": {
            "test": {
                "deposit": {
                    1: "https://book.stripe.com/test_dRm8wP0vz5cl11o29rds402",
                    2: "https://book.stripe.com/test_dRmaEX1zD20911og0hds403",
                    3: "https://book.stripe.com/test_8x228ra69209eSe3dvds404",
                    4: "https://book.stripe.com/test_4gM14n6TX48hbG229rds405",
                    5: "https://book.stripe.com/test_fZufZh0vz8oxaBY3dvds406",
                    6: "https://book.stripe.com/test_3cI7sLfqt7kt4dAbK1ds407",
                    7: "https://book.stripe.com/test_14A00j925dIRaBYdS9ds408",
                    8: "https://book.stripe.com/test_dRmdR9fqt2094dAcO5ds409",
                },
                "full": {
                    1: "https://book.stripe.com/test_00w9AT2DHawF6lIcO5ds40a",
                    2: "https://book.stripe.com/test_4gMfZha69dIR11o8xPds40b",
                    3: "https://book.stripe.com/test_00w00j1zDdIR4dA5lDds40c",
                    4: "https://book.stripe.com/test_eVq9AT7Y1bAJ5hE29rds40d",
                    5: "https://book.stripe.com/test_aFa28r7Y148h11o4hzds40e",
                    6: "https://book.stripe.com/test_7sY7sL7Y1dIRh0m5lDds40f",
                    7: "https://book.stripe.com/test_00wcN5guxfQZ25seWdds40g",
                    8: "https://book.stripe.com/test_9B6bJ1emp9sBbG26pHds40h",
                },
            },
            "live": {"deposit": {}, "full": {}},
        },
    },
    # Test links for 1-6 people (7+ sends a request). Sandbox products: trip prod_VrbQCGav7Igsw8, deposit prod_VrbQMsTDtqadOi.
    "dolomites-hut-to-hut-vajolet": {
        "name": "Vajolet Towers",
        "price": 789,
        "deposit": 200,
        "balance": 589,
        "balance_days": 45,
        "links": {
            "test": {
                "deposit": {
                    1: "https://book.stripe.com/test_9B6eVd9255cl7pM8xPds40i",
                    2: "https://book.stripe.com/test_dRmdR9empbAJbG23dvds40j",
                    3: "https://book.stripe.com/test_4gM14n2DHawF9xUg0hds40k",
                    4: "https://book.stripe.com/test_28E00j92534dfWi8xPds40l",
                    5: "https://book.stripe.com/test_7sY9ATempawF6lI8xPds40m",
                    6: "https://book.stripe.com/test_eVqfZh5PT34deSe5lDds40n",
                },
                "full": {
                    1: "https://book.stripe.com/test_cNicN5a695cl5hE01jds40u",
                    2: "https://book.stripe.com/test_8x2dR9925gV3cK68xPds40v",
                    3: "https://book.stripe.com/test_3cI8wPceheMVfWicO5ds40w",
                    4: "https://book.stripe.com/test_aFaeVd9258oxdOa7tLds40x",
                    5: "https://book.stripe.com/test_6oUdR97Y19sBdOa9BTds40y",
                    6: "https://book.stripe.com/test_3cIbJ17Y1eMVdOadS9ds40z",
                },
            },
            "live": {"deposit": {}, "full": {}},
        },
    },
}


def site_config():
    """What the reserve page needs (embedded as JSON). Empty when payments are off."""
    if MODE == "off":
        return None
    links_mode = "live" if MODE == "live" else "test"
    trips = {}
    for slug, p in PAYMENTS.items():
        links = p["links"][links_mode]
        if not links["deposit"]:
            continue
        trips[slug] = {k: p[k] for k in ("name", "price", "deposit", "balance", "balance_days")}
        trips[slug]["links"] = {kind: {str(n): u for n, u in urls.items()} for kind, urls in links.items()}
    return {"mode": MODE, "trips": trips}
