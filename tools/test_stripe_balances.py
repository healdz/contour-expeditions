"""Tests stripe_balances.py with made-up bookings. No Stripe key or network needed.
Run: python3 tools/test_stripe_balances.py"""
import contextlib
import datetime
import io
import stripe_balances as sb

sb.KEY = "rk_test_x"
START = datetime.date(2027, 7, 12)
COUPON = {"percent_off": 10, "amount_off": None}


def run(day, trip="swiss-via-alpina", group=2, coupon=None, off=0, broken=False):
    """One paid deposit, checked on a given day. Returns (cents charged or None, exit code, report)."""
    sub, posts = sb.PAYMENTS[trip]["deposit"] * group * 100, []
    session = {"id": "cs_1", "customer": "cus_1", "customer_details": {"email": "g@example.com"}, "amount_subtotal": sub, "amount_total": sub - off,
               "metadata": {"kind": "deposit", "trip": trip, "group": str(group)}, "client_reference_id": f"{trip}_{START}_g{group}",
               "payment_intent": {"id": "pi_1", "status": "succeeded", "payment_method": "pm_1"}, "total_details": {"amount_discount": off}}

    def call(method, path, params=None, idem=None, version=sb.VERSION):
        if method == "POST":
            posts.append((path, params))
            return {"id": "in_1", "status": "paid"}
        if path == "checkout/sessions":
            return {"data": [session]}
        if path == "checkout/sessions/cs_1":
            assert version == sb.DISCOUNT_VERSION
            if not coupon and not broken:
                return {"discounts": []}
            if not (params or {}).get("expand"):
                return {"discounts": [{"promotion_code": "promo_1"}]}
            if broken:
                raise sb.StripeError(403, {"error": {"message": "no permission"}})
            return {"discounts": [{"promotion_code": {"code": "CONTOUR10", "promotion": {"type": "coupon", "coupon": coupon}}}], "total_details": {"amount_discount": off}}
        return {"data": []} if path == "invoices" else {"latest_charge": {"refunded": False}} if path.startswith("payment_intents") else {"metadata": {}}

    sb.call, sb.TODAY, out, code = call, day, io.StringIO(), 0
    with contextlib.redirect_stdout(out):
        try:
            sb.main()
        except SystemExit as e:
            code = e.code
    items = [p for path, p in posts if path == "invoiceitems"]
    return (items[0]["amount"] if items else None), code, out.getvalue() + (items[0]["description"] if items else "")


DUE = START - datetime.timedelta(days=45)
assert run(DUE)[:2] == (130000, 0)
amount, code, text = run(DUE, coupon=COUPON)
assert (amount, code) == (117000, 0) and "10% discount taken off" in text, text
assert run(DUE, "dolomites-hut-to-hut-vajolet", 3, COUPON)[:2] == (159030, 0)  # $1,590.30
assert run(DUE - datetime.timedelta(days=5), coupon=COUPON)[0] is None
assert "$1,170 from" in run(DUE - datetime.timedelta(days=5), coupon=COUPON)[2]
assert run(DUE - datetime.timedelta(days=30), broken=True)[:2] == (None, 0)  # not due: nothing to report yet
# Anything but a percentage for the balance: charge nothing, and tell Zane
for bad, off, why in [({"percent_off": None, "amount_off": 4000}, 0, "isn't a percentage"), (COUPON, 4000, "off the deposit"),
                      ({"percent_off": 80}, 0, "not a whole percentage"), ({"percent_off": 7.5}, 0, "not a whole percentage")]:
    amount, code, text = run(DUE, coupon=bad, off=off)
    assert amount is None and code == 1 and why in text, (why, text)
amount, code, text = run(DUE, broken=True)
assert amount is None and code == 1 and "no permission" in text
print("all balance tests pass")
