#!/usr/bin/env python3
"""Charge trip balances that are due (runs daily from .github/workflows/stripe-balances.yml).

For every completed Stripe Checkout deposit (Payment Link metadata kind=deposit):
  - read trip, start date and group from client_reference_id ("<trip>_<YYYY-MM-DD>_g<N>"),
  - once today >= start date - balance_days (45), create an invoice for balance x group,
    charged straight away to the card or bank account saved at checkout.
A discount code used on the deposit takes the same percentage off the balance (discount_percent). Only percentage codes
limited to the trip products work; a booking with any other code is reported and not charged.
Bank payments (ACH) take up to 4 business days: a deposit still clearing is waited for, a failed one is reported.
Skips a booking when its deposit was fully refunded (cancelled) or a balance invoice already exists.
Set the customer's metadata "start_date" (YYYY-MM-DD) in the Stripe Dashboard to fix or add a start date,
or "balance" = "skip" to never charge that customer's balance automatically.

Needs STRIPE_SECRET_KEY (a restricted key: read Checkout Sessions, Customers, PaymentIntents, Charges,
Coupons, Promotion Codes; write Invoices). Only the Python standard library is used.
Usage: python3 tools/stripe_balances.py [--dry-run]
"""
import base64
import datetime
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "site-builder"))
from payments import PAYMENTS  # noqa: E402

API = "https://api.stripe.com/v1/"
VERSION = "2024-06-20"
DISCOUNT_VERSION = "2026-09-30.endive"  # older versions leave the discount code out of the checkout
MAX_DISCOUNT = 50  # percent; the same limit as in both guest email scripts
KEY = os.environ.get("STRIPE_SECRET_KEY", "")
DRY = "--dry-run" in sys.argv
TODAY = datetime.date.fromisoformat(os.environ["TODAY"]) if os.environ.get("TODAY") else datetime.date.today()
LOOKAHEAD = 14  # days: list balances coming up soon in the report


class StripeError(Exception):
    def __init__(self, status, body):
        self.status, self.body = status, body
        err = body.get("error", {}) if isinstance(body, dict) else {}
        super().__init__(f"{status} {err.get('code') or ''} {err.get('message') or body}")


def flat(params, prefix=""):
    """Encode nested dicts/lists the way Stripe expects (a[b]=c, a[0]=d)."""
    out = []
    for k, v in params.items():
        key = f"{prefix}[{k}]" if prefix else k
        if isinstance(v, dict):
            out += flat(v, key)
        elif isinstance(v, list):
            for i, item in enumerate(v):
                out += flat(item, f"{key}[{i}]") if isinstance(item, dict) else [(f"{key}[{i}]", item)]
        elif v is not None:
            out.append((key, "true" if v is True else "false" if v is False else str(v)))
    return out


def call(method, path, params=None, idem=None, version=VERSION):
    data = urllib.parse.urlencode(flat(params or {})).encode()
    url = API + path
    if method == "GET" and params:
        url, data = url + "?" + data.decode(), None
    req = urllib.request.Request(url, data=data if method != "GET" else None, method=method)
    req.add_header("Authorization", "Basic " + base64.b64encode((KEY + ":").encode()).decode())
    req.add_header("Stripe-Version", version)
    if idem:
        req.add_header("Idempotency-Key", idem)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        raise StripeError(e.code, json.load(e)) from None


def list_all(path, params):
    params = dict(params, limit=100)
    while True:
        page = call("GET", path, params)
        yield from page["data"]
        if not page.get("has_more"):
            return
        params["starting_after"] = page["data"][-1]["id"]


def money(cents):
    return f"${cents / 100:,.0f}" if cents % 100 == 0 else f"${cents / 100:,.2f}"


def parse_ref(ref):
    """'swiss-via-alpina_2027-07-12_g3' -> ('swiss-via-alpina', date, 3)"""
    try:
        trip, start, g = (ref or "").rsplit("_", 2)
        return trip, datetime.date.fromisoformat(start), int(g.lstrip("g"))
    except ValueError:
        return None, None, None


def existing_balance_invoice(customer, session_id):
    for inv in list_all("invoices", {"customer": customer}):
        if inv.get("metadata", {}).get("deposit_session") == session_id and inv["status"] != "void":
            return inv
    return None


def still_clearing(inv):
    """True while a bank payment for this invoice is on its way (up to 4 business days)."""
    pi = inv.get("payment_intent")
    return bool(pi) and call("GET", f"payment_intents/{pi}").get("status") == "processing"


def discount_percent(session):
    """The percentage a discount code took off the deposit, so the balance gets the same. 0 without a code.
    Raises ValueError for a code that isn't a trip discount, so nobody is charged a wrong amount."""
    off = (session.get("total_details") or {}).get("amount_discount") or 0
    if not off:
        return 0
    full = call("GET", f"checkout/sessions/{session['id']}",
                {"expand": ["discounts.promotion_code"]}, version=DISCOUNT_VERSION)
    code = ((full.get("discounts") or [{}])[0]).get("promotion_code") or {}
    coupon_id = (code.get("promotion") or {}).get("coupon")
    if not coupon_id:
        raise ValueError("the discount code couldn't be read")
    coupon = call("GET", f"coupons/{coupon_id}", {"expand": ["applies_to"]}, version=DISCOUNT_VERSION)
    percent, name = coupon.get("percent_off"), code.get("code") or "unknown"
    if not percent:
        raise ValueError(f"the discount code {name} isn't a percentage")
    if percent != int(percent) or percent > MAX_DISCOUNT:
        raise ValueError(f"the discount code {name} is {percent:g}%, not a whole percentage up to {MAX_DISCOUNT}%")
    if not (coupon.get("applies_to") or {}).get("products"):
        raise ValueError(f"the discount code {name} isn't limited to trips")
    if off != round(session["amount_subtotal"] * percent / 100):
        raise ValueError(f"the discount code {name} took off {money(off)}, which isn't {percent:g}%")
    return int(percent)


def main():
    if not KEY:
        sys.exit("STRIPE_SECRET_KEY is not set")
    mode = "LIVE" if KEY.startswith(("sk_live", "rk_live")) else "TEST"
    lines, upcoming, problems = [], [], []
    since = int((datetime.datetime.now() - datetime.timedelta(days=550)).timestamp())
    sessions = list_all("checkout/sessions", {"status": "complete", "created": {"gte": since},
                                              "expand": ["data.payment_intent"]})
    for s in sessions:
        meta = s.get("metadata") or {}
        if meta.get("kind") != "deposit":
            continue
        who = (s.get("customer_details") or {}).get("email") or s.get("customer")
        customer_id = s.get("customer")
        pi = s.get("payment_intent") or {}
        if not customer_id or not isinstance(pi, dict):
            problems.append(f"{s['id']} ({who}): no customer or payment on the checkout session")
            continue
        cust = call("GET", f"customers/{customer_id}")
        cmeta = cust.get("metadata") or {}
        trip, start, group = parse_ref(s.get("client_reference_id"))
        trip = trip or meta.get("trip")
        group = group or int(meta.get("group") or 0)
        if cmeta.get("start_date"):
            start = datetime.date.fromisoformat(cmeta["start_date"])
        cfg = PAYMENTS.get(trip)
        if not cfg or not start or not group:
            problems.append(f"{s['id']} ({who}): missing trip/start date/group. Add start_date to the customer's metadata.")
            continue
        if cmeta.get("balance") == "skip":
            continue
        latest = call("GET", f"payment_intents/{pi['id']}", {"expand": ["latest_charge"]}).get("latest_charge") or {}
        if latest.get("refunded"):
            continue  # deposit fully refunded: booking cancelled
        if pi.get("status") != "succeeded":
            if pi.get("status") != "processing":  # bank payment bounced, or was never verified
                problems.append(f"{s['id']} ({who}): the deposit has not been paid ({pi.get('status')}). Don't book the huts yet.")
            continue
        due = start - datetime.timedelta(days=cfg["balance_days"])
        amount = cfg["balance"] * group * 100
        if (due - TODAY).days > LOOKAHEAD or start < TODAY:
            continue  # nothing to charge or report yet, or the trip has started; handle by hand
        try:
            percent = discount_percent(s)
        except (ValueError, StripeError) as err:
            problems.append(f"{who}: balance NOT charged, {err}. Send a payment link by hand, then add balance = skip to the customer's metadata.")
            continue
        amount = amount * (100 - percent) // 100  # whole dollars before the discount, so this is exact
        less = f", {percent}% discount taken off" if percent else ""
        label = f"{cfg['name']}, {group} {'person' if group == 1 else 'people'}, starting {start:%d %b %Y}{less}"
        if TODAY < due:
            upcoming.append(f"{due:%d %b}: {money(amount)} from {who} ({label})")
            continue
        inv = existing_balance_invoice(customer_id, s["id"])
        if inv:
            if inv["status"] == "open" and not still_clearing(inv):
                problems.append(f"{who}: balance invoice {inv['id']} is still unpaid ({label}). Pay link: {inv.get('hosted_invoice_url')}")
            continue
        pm = pi.get("payment_method")
        if DRY:
            lines.append(f"[dry run] would charge {money(amount)} to {who} ({label})")
            continue
        try:
            inv = call("POST", "invoices", {
                "customer": customer_id, "collection_method": "charge_automatically", "auto_advance": True,
                "default_payment_method": pm, "payment_settings": {"payment_method_types": ["card", "us_bank_account"]}, "currency": "usd", "pending_invoice_items_behavior": "exclude",
                "description": f"Balance for your {cfg['name']} trip starting {start:%d %B %Y}.",
                "footer": "Contour Expeditions LLC · info@contour-expeditions.com · +1 (970) 279-3439",
                "metadata": {"deposit_session": s["id"], "trip": trip, "start_date": start.isoformat(),
                             "group": group, "kind": "balance"},
            }, idem=f"balance-invoice-{s['id']}")
            call("POST", "invoiceitems", {
                "customer": customer_id, "invoice": inv["id"], "currency": "usd", "amount": amount,
                "description": f"{cfg['name']} balance: {group} x {money(cfg['balance'] * 100)}, starting {start:%d %B %Y}{less}",
            }, idem=f"balance-item-{s['id']}")
            inv = call("POST", f"invoices/{inv['id']}/finalize", idem=f"balance-final-{s['id']}")
            inv = call("POST", f"invoices/{inv['id']}/pay", {"off_session": True})
            verb = "Started a bank payment of" if inv["status"] == "open" else "Charged"
            lines.append(f"{verb} {money(amount)} to {who} ({label}): invoice {inv['id']} {inv['status']}")
        except StripeError as err:
            problems.append(f"{who}: balance of {money(amount)} NOT charged ({label}): {err}")

    report = [f"# Trip balances ({mode} mode, {TODAY:%d %b %Y})", ""]
    report += ["## Charged today", *[f"- {x}" for x in lines], ""] if lines else ["Nothing to charge today.", ""]
    if upcoming:
        report += [f"## Coming up in the next {LOOKAHEAD} days", *[f"- {x}" for x in sorted(upcoming)], ""]
    if problems:
        report += ["## Needs attention", *[f"- {x}" for x in problems], ""]
    text = "\n".join(report)
    print(text)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as f:
            f.write(text + "\n")
    # A failed run makes GitHub email the repo owner, so problems are never silent.
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
