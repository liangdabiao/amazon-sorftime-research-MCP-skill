## Description:

1688-xuanpin-sourcing orchestrates Amazon-sourced product selection and 1688 factory sourcing for cross-border sellers: it pulls market research (keyword trends, ASIN pools, top-product reviews) from the SellerSprite MCP (v2), scores keywords on four dimensions (traffic level, blue-ocean degree, ABA top-3 click monopoly, relevance), computes profitability (gross margin, break-even ACoS, CPC ceiling) locally, then orchestrates locally installed 1688 skill-family CLIs for product sourcing (text/image search), supplier discovery, batch purchase inquiries, and a design-brief generator for product artwork.

This skill is ready for commercial/non-commercial use.

## Publisher:

Self-published (see repository distribution channel)

### License/Terms of Use:

MIT-0

## Use Case:

Cross-border Amazon sellers use this skill to validate a product idea end to end: research the keyword and market on SellerSprite, judge keyword dimensions, calculate unit economics before contacting factories, find candidate products and factories on 1688, send batch inquiries for quotes (write operation, requires user confirmation), and prepare a design brief for artwork generation. Ordering, payment, and direct factory contact remain human decisions.

## 🔴 Skill Dependencies (must be installed as sibling skills):

| Required dependency | Used by | Source |
|--------------------|---------|--------|
| 1688-product-find | `sourcing` (1688 text/image product search) | https://wry-manatee-359.convex.site/api/v1/download?slug=1688-product-find |
| 1688-source-suppliers | `sourcing` (1688 supplier/factory search) | https://wry-manatee-359.convex.site/api/v1/download?slug=1688-source-suppliers |
| 1688-sourcing-inquiry | `inquiry` (1688 batch purchase inquiry, write op) | https://wry-manatee-359.convex.site/api/v1/download?slug=1688-sourcing-inquiry |

Dependencies must be installed under the same skills directory (siblings); `cli.py check` verifies readiness (`data.core_ready`). Setup guide: [references/install-guide.md](references/install-guide.md).

## Known Risks and Mitigations:

Risk: SellerSprite MCP calls are metered and billed per tool call; unbounded queries can consume quota quickly.

Mitigation: Every output carries a billing line (units charged / remaining); reference docs state per-command quota costs; use --asin-limit/--review-limit to cap query sizes.

Risk: The 1688 access keys (this skill's siblings) and SellerSprite secret authorize real account actions and data access; leaking them exposes the accounts.

Mitigation: Keys are stored locally (skill workspace / .1688-AK store); never paste keys into chat, screenshots, or command transcripts; rotate any key that has appeared in transcripts.

Risk: `inquiry` and `full_pipeline --send-inquiry` create real purchase inquiries on the 1688 platform (write operations).

Mitigation: The Agent must restate inquiry parameters and obtain explicit user confirmation before sending; `full_pipeline` prepares inquiry parameters by default and only sends with --send-inquiry.

Risk: Fabricated supplier qualifications (e.g., CPC certificates) could lead to unsafe children's products.

Mitigation: Hard rule — fields not returned by 1688 are rendered as "需询问" (ask the factory); the sourcing command emits a mandatory ask-list instead of guessing.

## Reference(s):

- [README](README.md)
- [Skill instructions](SKILL.md)
- [Install guide (dependencies & keys)](references/install-guide.md)
- [Market research guide](references/capabilities/market_research.md)
- [Keyword analysis guide](references/capabilities/keyword_analysis.md)
- [Profit calculation guide](references/capabilities/profit_calc.md)
- [Sourcing guide](references/capabilities/sourcing.md)
- [Inquiry guide](references/capabilities/inquiry.md)
- [Design brief guide](references/capabilities/design_brief.md)
- [Error handling](references/common/error-handling.md)
- [SellerSprite MCP v2 endpoint](https://mcp.sellersprite.com/v2/mcp) (secret-key header auth; v1 sunset 2026-12-08)

## Skill Output:

**Output Type(s):** [text, markdown, JSON, guidance]

**Output Format:** [JSON command results {"success", "markdown", "data"} with human-facing Markdown reports; the markdown field is displayed verbatim before any agent analysis]

**Output Parameters:** [1D]

**Other Properties Related to Output:** [SellerSprite billing note is appended to every MCP-backed command output and must be relayed to the user.]

## Skill Version(s):

1.0.0

## Ethical Considerations:

Users should evaluate whether this skill is appropriate for their environment, review any generated or modified files before relying on them, ensure product compliance (e.g., children's product certification via factory-verified documents, not assumed data), and apply their organization's safety, security, and compliance requirements before deployment.
