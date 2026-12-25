---
name: pangolinfo-amazon-research
description: Use this skill when Amazon data needs live verification instead of database estimates. Trigger when Sorftime returns "未查询到对应产品" for an ASIN, when price/rating/review counts may be stale, when fresh paginated reviews are needed beyond a database snapshot, when a current bestseller/new-release or category list is needed, or when a US/JP FBA vs merchant-fulfilled profit check is requested. Complements Sorftime, Sif, 西柚 and 卖家精灵 in this workspace: those cover estimated sales, traffic keywords, ABA and category reports; Pangolinfo covers live product detail, reviews, search, rankings and profit calculation.
---

# Pangolinfo Amazon Research

## Operating rules

Use Pangolinfo MCP as the live-evidence source whenever it is available and the task needs current listing facts. Do not replace Sorftime/Sif/西柚/卖家精灵 conclusions with Pangolinfo data: estimated sales, traffic structure and keyword history still come from those providers.

Before calling business tools, verify the connection once with the free `pangolinfo_capabilities` call and check the live tool schemas (`tools/list`). Catalog, parameters and points can change; do not hard-code assumptions from this file when the live schema disagrees.

If the request lacks an ASIN, marketplace/domain, keyword or category, ask for the missing identifier. Default marketplace to US only when the user does not specify one, and state that assumption in the answer.

For tool parameters, points and site values, read `references/pangolinfo-mcp-api.md`.

## When to use this skill

- Sorftime `product_detail` returns "未查询到对应产品", or an ASIN is new/sparse in the Sorftime database.
- Price, rating, review count, bullets, variants or BSR look stale and must be checked against the live listing.
- Review pain-point mining needs fresh reviews beyond a fixed snapshot (paginated, optionally keyword-filtered).
- A current Best Sellers / New Releases list or category product list is needed right now.
- A quick US/JP profit check (FBA vs merchant-fulfilled fees, profit and margin) is wanted before sourcing.

Do not use this skill for estimated monthly sales, traffic-keyword structure, ABA trends or ad analysis — route those to Sorftime, Sif, 西柚 or 卖家精灵 as this workspace already does.

## Core workflows

### 1. Live ASIN verification

1. Call `get_amazon_product` with the ASIN and marketplace/domain from the live schema.
2. Report title, current price, rating/review count, BSR, bullets and variant summary as returned, with the marketplace and check time.
3. Cross-check against any Sorftime result: label each value as live (Pangolinfo) or database (Sorftime) and flag disagreements instead of merging them silently.
4. If the tool reports `ASIN_UNAVAILABLE` (retriable=no), stop: check the ASIN and marketplace, and note the ASIN may exist on another marketplace. Do not automatically resubmit the same ASIN + marketplace.

### 2. Live review pain-point mining

1. Call `get_amazon_reviews` with `asin`, `site` (default `amz_us`) and `pageCount` sized to the decision (start with 1–2 pages; each page costs points).
2. Use `filterByKeyword` only when the user asks about a specific complaint/feature theme.
3. Summarize recurring praise and complaints with star/date/Verified Purchase context; separate confirmed patterns (repeated across reviews) from one-off opinions.
4. State how many pages/reviews were actually fetched and the total review count returned, so thin samples are visible.

### 3. Fresh category / ranking scan

1. For a ranking list, call `list_bestsellers` or `list_new_releases` with the live list URL.
2. For a category, resolve the node with `search_categories` when the node_id is unknown, then call `list_category_products` with the category URL.
3. Present rank, ASIN, title, price and rating as returned. Do not invent sales estimates for these lists — point to Sorftime/卖家精灵 for estimated sales if the decision needs them.

### 4. Profit check (US/JP)

1. Call `calculate_amazon_profit` with `asin` and `country` (`US` or `JP`); pass price/dimension/weight overrides only when the user supplied them.
2. Allow at least 210 seconds in the MCP client. A successful call costs a fixed 5 points.
3. Report FBA vs merchant-fulfilled fees, profit and margin from `data.summary`, and name any assumptions (backend product data used for omitted fields).

## Required output format

For every Pangolinfo-based answer, include:

1. **Conclusion**: the direct answer and confidence level.
2. **Live evidence**: the Pangolinfo fields actually returned (with marketplace and fetch scope: pages, list or category).
3. **Cross-source differences**: where live values disagree with Sorftime/Sif/西柚/卖家精灵 database values, and which source each value came from.
4. **Gaps**: missing fields, unfetched pages, or tools not called, and which conclusion each gap affects.
5. **Next verification step**: the cheapest next check that would raise confidence.

## Guardrails

- Every business tool costs points (see the reference). State the expected cost before large pulls (many review pages, `filter_niches`, profit calculation) and fetch the minimum pages needed for the decision.
- After a timeout or connection loss — especially `calculate_amazon_profit` — do not blindly resubmit. Check call/credit records first; completion and billing are unknown until checked.
- Do not expose or repeat MCP API keys. The committed `.mcp.json` entry uses the placeholder `YOUR_API_KEY`; each user configures their own key from www.pangolinfo.com.
- Do not present live listing facts as estimates, and do not present the other providers' estimates as live facts. Keep the two kinds of evidence labeled.
- If `pangolinfo_capabilities` or a tool call fails, say what is missing and continue with the other configured providers instead of fabricating Pangolinfo results.
