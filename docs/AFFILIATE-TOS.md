# Affiliate program — terms & compliance

> What the AliExpress Affiliate Program allows, what it doesn't, and how Alicoins stays compliant.

## What we participate in

Alicoins uses the [AliExpress Affiliate Program](https://portals.aliexpress.com/) (Portals). The commission structure is:

| Category | Commission |
|---|---|
| Most consumer electronics | 3% |
| Fashion, home, toys | 4-6% |
| Selected categories | up to 9% |

Cookie duration: **30 days**. If a user clicks our affiliate link and buys anything on AliExpress within 30 days, we earn the commission (even if they buy a different product than the one they clicked).

## ✅ What we ARE allowed to do

- Convert regular AliExpress URLs to affiliate URLs (using our `tracking_id`)
- Show the current price of any product (via the official API)
- Show the AliExpress Coins discount (scraped from the public product page)
- Search the catalog for the same product from different sellers
- Track outbound clicks (for our own analytics)
- Cache product data for performance
- Display an affiliate disclosure

## ❌ What we are NOT allowed to do

- **Induce the user to buy** — we can be a comparison tool, but not a sales pitch. No "BUY NOW" pressure, no urgency.
- **Show fake or misleading prices** — all prices must be current and accurate.
- **Hide the affiliate nature of links** — disclosure is mandatory.
- **Mass-scrape aggressively** — we throttle, we use the official API where possible, and we have retry-with-backoff.
- **Use AliExpress data to build a competing marketplace** — we don't show other AliExpress sellers' full inventory; only the same product across sellers.
- **Spam users with emails** — alerts are opt-in, one per product.
- **Self-click** — we don't generate fake commissions.
- **Use misleading cookie notices** — our click tracking is GDPR-friendly (hashed IP, no PII).

## 📜 Mandatory disclosure

In the **frontend** (and in any marketing material), the following disclosure must be visible, in clear language, before any affiliate link is shown:

> **English**: "Affiliate links. We may earn a commission on purchases made through these links. No cost to you."
>
> **Español**: "Enlaces de afiliado. Podemos ganar una comisión por compras realizadas a través de estos enlaces. Sin coste para ti."

We display this in the footer of the MVP frontend. The disclosure must be:
- **Visible** — not hidden in a T&C
- **Clear** — not in legalese
- **Near the links** — not on a separate page

## 🇪🇺 GDPR / privacy compliance

We collect minimal data. Specifically:

### What we collect

- **Product data** (price, title, image) from the public AliExpress catalog
- **Click events** (timestamp, hashed IP, user agent, referrer)
- **Alert subscriptions** (email + product ID + target price) — opt-in only
- **Aggregate analytics** (popular products, click-through rate)

### What we DON'T collect

- AliExpress user accounts
- Browsing history
- Any personal data not strictly necessary
- IPs in plaintext (always hashed with salt)

### User rights

- **Right to access** — email us and we'll export your alert subscriptions
- **Right to deletion** — DELETE `/api/v1/alerts/{id}` does this
- **Right to unsubscribe** — every alert email has an unsubscribe link
- **Right to object** — stop using the service

### Legal basis

For our service: **legitimate interest** (you gave us a URL, we processed it).
For alerts: **consent** (you opted in with your email).

## 🔒 Data retention

| Data | Retention |
|---|---|
| Cached product data | 6 hours (TTL) |
| Click events | 90 days |
| Alert subscriptions | Until you delete them |
| Logs | 30 days |

After retention, data is automatically purged. (Implementation: a Celery beat job in Phase 2.)

## 💰 Tax / legal entity

If you earn significant affiliate revenue, you may need to:
- Declare it as income (in Spain: in the IRPF, "rendimientos de actividades económicas" or "del capital")
- Register as autónomo (self-employed) if earnings are regular and substantial
- Issue invoices (facturas) if required

**This is not legal advice.** Consult a tax advisor. We mention it because it surprises many people.

## 🚨 What happens if you violate TOS

The AliExpress Affiliate Program can:
- **Warn you** (first time)
- **Withhold pending commissions**
- **Close your account** (repeat or serious violations)

The most common violations:
1. **Self-clicking** (testing the link yourself) — banned
2. **Incentivized clicks** ("click here to get a coupon") — banned
3. **Misleading claims** ("get 90% off everything") — banned
4. **Cookie stuffing** — banned

Alicoins does none of these. We're a transparent comparison tool.

## 🤝 What to do if you have a TOS question

1. **Read the official docs first**: https://portals.aliexpress.com/ → Terms of Service
2. **Contact your affiliate manager** (if AliExpress assigned you one)
3. **Ask in our community** (Discussions tab on GitHub)

When in doubt, **don't do it**. Affiliate networks are strict, and losing your account means losing all pending commissions.

---

## Summary

| Rule | How Alicoins complies |
|---|---|
| Affiliate disclosure | Footer of the frontend, in plain language |
| No fake prices | All data is fetched live or from the 6h cache |
| Throttled scraping | Tenacity retry with exponential backoff, max 3 attempts |
| GDPR | IP hashing, opt-in emails, no PII collection |
| TOS clarity | This document is public; code is open source |
