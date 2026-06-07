# AliExpress Affiliate setup

> Get your API credentials in 10 minutes. Required for the API to work — without these, every product request returns 502.

## What you need

- An AliExpress account
- A website, blog, YouTube channel, or social media account (to register as affiliate)
- ~10 minutes

## Commission rate

The AliExpress Affiliate Program pays **3% to 9%** of the order subtotal, depending on category. Examples:

| Category | Commission |
|---|---|
| Most consumer electronics | 3% |
| Fashion, home, toys | 4-6% |
| Some categories get bonuses | up to 9% |

The cookie lasts **30 days** — if the user buys anything from AliExpress within 30 days of clicking your link, you get the commission.

## Step-by-step

### 1. Sign up

Go to **https://portals.aliexpress.com/** and click "Join Now" (or sign in if you have an account).

You'll be asked for:
- Account info (email, password)
- **Promotion channels** — at least one. You can use:
  - A blog or website (even a simple one)
  - A YouTube channel
  - Social media accounts (Instagram, TikTok, etc.)
  - A Telegram/Discord channel
  - A new, empty project site (Alicoins itself counts!)

> **Tip**: if you don't have any channel yet, you can put Alicoins itself as your website. The approval is usually quick.

### 2. Wait for approval

Approval can take **1-3 business days**. You'll get an email.

### 3. Create an app

Once approved:

1. Log in to https://portals.aliexpress.com/
2. Go to **My Account → App Management** (or similar)
3. Click **Create App**
4. Fill in:
   - **App name**: anything, e.g. `alicoins-backend`
   - **App type**: usually "Web" or leave default
   - **Callback URL**: not needed for our use case (leave empty or `https://alicoins.quantum-homelab.win`)
5. Submit

You'll be shown:
- ✅ **App Key** — like `12345678`
- ✅ **App Secret** — like `abcdef1234567890abcdef1234567890`
- ✅ **Tracking ID** — like `default` or a longer string

> ⚠️ **Save these somewhere safe**. The App Secret is shown only once. The Tracking ID is what gets baked into every affiliate link.

### 4. Configure Alicoins

Open your `.env` file and fill in:

```bash
ALIEXPRESS_APP_KEY=paste_your_app_key_here
ALIEXPRESS_APP_SECRET=paste_your_app_secret_here
ALIEXPRESS_TRACKING_ID=paste_your_tracking_id_here
```

Restart the backend:

```bash
docker compose restart backend
```

### 5. Verify

```bash
curl http://localhost:8000/api/v1/health
```

You should see `"has_ae_credentials": true`.

Then try a real product:

```bash
curl -X POST http://localhost:8000/api/v1/products/check \
  -H "Content-Type: application/json" \
  -d '{"url": "https://www.aliexpress.com/item/1005003091506814.html"}'
```

The returned `affiliate_url` should contain your Tracking ID. Click it (or paste in a browser) and confirm you land on AliExpress.

---

## Common issues

### "Invalid signature" errors

The App Key or Secret is wrong. Double-check both, no extra spaces.

### "App not approved"

Wait for approval. Can take up to 3 business days.

### Commission not showing up in the dashboard

The AliExpress dashboard updates with a **24-48 hour delay** (sometimes more). The cookie is set immediately on click, so if you click your own affiliate link and buy something, the commission *will* be attributed — just not visible in the dashboard yet.

### Tracking ID vs App ID

They're different things:
- **App Key/Secret** = authenticates your API calls
- **Tracking ID** = the public identifier baked into affiliate links (so AliExpress knows who to credit when a user clicks)

Both are required.

---

## What NOT to do

The AliExpress Affiliate TOS prohibit:

- ❌ Self-clicking (clicking your own links to inflate stats)
- ❌ Displaying fake discounts or prices
- ❌ Inducing users to buy (we're a comparison tool, not a sales pitch)
- ❌ Spamming the API or scraping aggressively (we have retry + throttling built in)
- ❌ Hiding the affiliate nature of links (we display disclosure in the footer)

Read the full TOS in [AFFILIATE-TOS.md](AFFILIATE-TOS.md).

---

## Useful links

- Affiliate dashboard: https://portals.aliexpress.com/
- Open Platform docs: https://developers.aliexpress.com/en/doc.htm
- Help center: https://help.aliexpress.com/

---

## Multiple AliExpress accounts / multiple Tracking IDs

The current setup supports one Tracking ID (yours). If you ever want to:
- Run Alicoins for multiple affiliate accounts
- A/B test different Tracking IDs

…add a `TRACKING_ID_OVERRIDE` query param to `/products/check` and have the service choose which one to use. For now, single account is the supported model.
