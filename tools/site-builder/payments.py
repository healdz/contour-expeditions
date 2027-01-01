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

Discount codes (built 2026-12-31): a percentage off the whole trip price. With a deposit, all of it comes off the balance, never the deposit
(owner). Each "deposit" link has a second line, "Trip balance (not due today)", at $0. Codes are Stripe promotion codes on a percentage coupon
limited (applies_to) to that product and the trips' "full" products: on a deposit Stripe checks and counts the code but takes nothing off,
and stripe_balances.py takes the discount off the balance. Paying in full, Stripe takes it off. Never add a "deposit" product to the coupon.
How to make a code: tools/trip-codes.md.
- A new trip's "deposit" links need the same $0 line (sandbox product prod_VujQRdqI62TFBh, price_1UstxeFGdtFHYF74Poc85nZh), and its
  "full" product must be on the coupon, which means a new coupon: Stripe can't change applies_to later.

MODE:
- "off":  no payment step on the site.
- "test": payment step appears only after visiting /reserve?pay=test (sandbox links, test cards).
- "live": payment step shown to everyone. Switch to live links first.
Payment Links are public URLs, so they are safe in this (public) repo. Never put API keys here.
"""

MODE = "test"

# Discount codes the booking page can work out by itself, so "Your Trip" shows the discount and the total after it (owner, 2026-12-31).
# {SHA-256 of the code in capitals: percent off}. Stripe still decides whether a code is valid: this only shows the amounts.
# A code that isn't listed still works, and the summary says the discount is worked out on the payment page.
# Get the line for a code: python3 -c "import hashlib; print(hashlib.sha256(b'THE-CODE').hexdigest())"
CODES = {
    "70aac7f52cc31bc059862ba85712477b77f146446d795d85874ae2f6ea1ee594": 10,  # the first guests' offer
}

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
                    1: "https://book.stripe.com/test_3cIcN5badeMV4dAcO5ds40B",
                    2: "https://book.stripe.com/test_dRm5kDdil5cl39wcO5ds40A",
                    3: "https://book.stripe.com/test_fZu4gz3HLgV39xU3dvds40C",
                    4: "https://book.stripe.com/test_4gM14na69dIR11og0hds40D",
                    5: "https://book.stripe.com/test_28EbJ1a699sB8tQ29rds40E",
                    6: "https://book.stripe.com/test_bJe9AT5PTgV37pMcO5ds40F",
                },
                "full": {
                    1: "https://book.stripe.com/test_00w9AT2DHawF6lIcO5ds40a",
                    2: "https://book.stripe.com/test_4gMfZha69dIR11o8xPds40b",
                    3: "https://book.stripe.com/test_00w00j1zDdIR4dA5lDds40c",
                    4: "https://book.stripe.com/test_eVq9AT7Y1bAJ5hE29rds40d",
                    5: "https://book.stripe.com/test_aFa28r7Y148h11o4hzds40e",
                    6: "https://book.stripe.com/test_7sY7sL7Y1dIRh0m5lDds40f",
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
                    1: "https://book.stripe.com/test_28E00jceheMVcK63dvds40G",
                    2: "https://book.stripe.com/test_28E3cv0vz34dfWi5lDds40H",
                    3: "https://book.stripe.com/test_fZucN57Y134d7pMcO5ds40I",
                    4: "https://book.stripe.com/test_fZuaEXfqt48hbG2g0hds40J",
                    5: "https://book.stripe.com/test_bJedR99252096lI4hzds40K",
                    6: "https://book.stripe.com/test_dRm4gzfqtbAJdOadS9ds40L",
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
    return {"mode": MODE, "trips": trips, "codes": CODES}
