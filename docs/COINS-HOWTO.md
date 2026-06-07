# AliExpress Coins — what they are and how we detect them

> Understanding the discount system that Alicoins optimizes for.

## What are AliExpress Coins?

AliExpress Coins are the platform's **loyalty/reward currency**. Users earn them by:
- Making purchases
- Leaving reviews (with photos = more coins)
- Daily check-in
- Playing promotional games
- Special events

Users **spend** them at checkout to get a discount. Typically:
- 100 coins ≈ **$1 USD** off
- The exact rate can vary slightly by category

The discount is **stacked** with other promotions: coupon codes, sale prices, free shipping. So a product with a 20% sale, a $5 coupon, AND 200 coins can be 30%+ off.

## How they appear on a product page

On the product detail page, AliExpress shows something like:

> ⭐ Get **$2.00 off** with **100 coins**
>
> Available coins: 50. Collect 50 more to redeem.

This is the **maximum** discount the user can get on this product using coins. The actual discount depends on how many coins they have in their account.

## What's actually happening

Each product has a "coin discount program" configured by the seller:
- `coinsRequired`: how many coins to spend to unlock the discount
- `saveCoinAmount`: how much money off (in the product's currency)
- Sometimes also `saveCoinPrice`: the discounted price

A typical configuration: 100 coins → $1.00 off. Or for higher-value items: 500 coins → $10.00 off.

The same product sold by a different seller might have a **different** coin configuration. Some sellers offer better coin deals than others.

## How Alicoins detects them

The official AliExpress Affiliate API does **not** expose this data. The API returns price, title, image, but not the coin discount.

So Alicoins does a two-step process:

### Step 1: Fetch product details (via API)

```python
# Via python-aliexpress-api
details = client.get_product_details(product_id)
# Returns: title, price, image, category, etc.
# NOT: coin info
```

### Step 2: Scrape the public product page

```python
# Via httpx (sync, fast)
import httpx
response = httpx.get("https://www.aliexpress.com/item/1005003091506814.html")
html = response.text
# Extract from window.__INIT_DATA__
```

AliExpress embeds the entire product data as a JSON blob in the HTML:

```html
<script>
  window.__INIT_DATA__ = {
    "data": {
      "root": {
        "fields": {
          "couponInfo": { ... },
          "coinInfo": {
            "coinsCount": 100,
            "saveCoinAmount": 200,    // cents
            "saveCoinPrice": "18.99"
          }
        }
      }
    }
  };
</script>
```

We use regex to find this blob, parse the JSON, and walk the tree looking for the coin-related keys.

### What if the scraper fails?

The AliExpress HTML structure changes occasionally. If our regex doesn't match, we:
1. Log a warning (visible in backend logs)
2. Set `coins.fetched = false` in the response
3. Return the product anyway (with price, image, etc., but no coin info)

The endpoint **doesn't fail** just because the coin scraper failed. Graceful degradation.

## The "fetched" field

In the API response:

```json
{
  "coins": {
    "amount": "2.00",        // discount in EUR
    "percent": "10.00",      // discount as %
    "coins_required": 100,   // coins to redeem
    "fetched": true          // true if scraper worked
  }
}
```

If `fetched: false`, the other coin fields are `null`. The frontend can show "No coin info available" instead of displaying wrong numbers.

## Limitations of our approach

### Static HTML scraping is fragile

AliExpress sometimes serves different HTML structures to:
- Different countries (geo-based)
- Logged-in vs anonymous users
- Mobile vs desktop user agents
- Bot detection (rate limiting, captchas)

We've optimized for desktop + anonymous + EU geo. Other combinations may not work.

**Mitigation (Phase 2)**: Playwright fallback that renders the page in a real browser.

### We only see the discount the *seller configured*

We don't know:
- The user's actual coin balance
- Whether the discount is even available in the user's region
- If there's a "new user bonus" that gives extra coins

So the `coins.amount` is "max discount if you have enough coins", not "actual discount for you".

### Coin programs change over time

Sellers can update their coin configs. A product with coins today might not have them tomorrow. Our cache is 6h, so the info can be up to 6h stale.

**Mitigation**: the frontend shows a "last checked" timestamp so users know how fresh the data is.

## How AliExpress could change and break us

| Change | Impact | Our response |
|---|---|---|
| HTML structure changes | Scraper returns empty | Update regex; add Playwright fallback |
| Coins feature removed | Always returns `fetched: false` | Drop the feature; simplify the API |
| Coins only visible to logged-in users | Scraper blocked | Use the official API if they add the field |
| Anti-bot measures (Cloudflare, captchas) | Some requests blocked | Rate-limit; use residential proxies |

## Future improvements (Phase 2+)

- **Playwright fallback**: when the static scraper fails, use a real browser.
- **Multi-country**: detect the user's country and use the right geo.
- **Cache invalidation**: when the user has a specific coin balance (we'd need login), don't show "max" but "your actual" discount.
- **Trending products**: identify products with the best coin discounts in the last 24h and surface them.

---

## Useful links

- AliExpress Coins help: https://help.aliexpress.com/aliexpress/seller/knowledgeCenter?module=coinsPromo
- Affiliate program: https://portals.aliexpress.com/
- Open Platform docs: https://developers.aliexpress.com/en/doc.htm
