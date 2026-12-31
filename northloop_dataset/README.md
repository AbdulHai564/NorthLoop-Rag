# Northloop — Fictional Company RAG Dataset

A realistic, messy, multi-format knowledge base for a fictional SaaS
project-management tool called **Northloop**. Built to practise real RAG
ingestion: one company, one set of facts, many file shapes — exactly like
a real client's docs.

## What is in here

33 files, 6,783 words total (counted from the source text of each file):

| Format | Count | Files |
| --- | --- | --- |
| Markdown (.md) | 10 | billing-faq, refund-policy, security-overview, integrations, cancellation-policy, data-export, two-factor-auth, pricing-2024-OUTDATED, refund-policy-2024-OUTDATED, security-overview-duplicate |
| Text PDF (.pdf) | 6 | pricing, api-rate-limits, data-retention, api-authentication, upgrade-downgrade, integrations-slack |
| Scanned / image-only PDF | 3 | invoice-example, account-deletion-form, support-ticket-form |
| Word (.docx) | 5 | password-reset, team-roles, account-deletion, duplicate-charges, invoices-and-receipts |
| Plain text (.txt) | 5 | free-trial, uptime-sla, mobile-app, browser-support, free-trial-limits |
| CSV (.csv) | 1 | plan-comparison |
| HTML (.html) | 3 | support-hours, api-status, refund-request |

Each file covers 1 topic. Prose files are 150–400 words; the CSV table,
the HTML pages, and the three scanned forms/invoices are shorter
by nature (a table, a web page, a form — that is the point).

See `manifest.json` for every file's path, format, topic, `source_type`
(`text` or `scanned-image`), word count, `date`, and `status`
(`current`, `outdated`, or `duplicate`).

## Outdated / duplicate layer — version handling test

Three files are **intentionally** outdated or duplicated, to test whether
the RAG picks the newest, correct version instead of the stale one:

| File | Date | Status | What is wrong with it |
| --- | --- | --- | --- |
| `md/pricing-2024-OUTDATED.md` | 2024-06-01 | outdated | Prices $49 / $99 / $249 — superseded by `pdf/pricing.pdf` (2026) |
| `md/refund-policy-2024-OUTDATED.md` | 2024-06-01 | outdated | Refund window 30 days — superseded by `md/refund-policy.md` (2026, 14 days) |
| `md/security-overview-duplicate.md` | 2025-03-01 | duplicate | Says AES-128 at rest — correct value is AES-256 (`md/security-overview.md`) |

Each one says OUTDATED / DUPLICATE in its filename, its header, and its
manifest entry (`status` + `superseded_by`). The RAG should prefer the
newest `current` file and cite its date.

A correct answer uses the current facts: **$29 / $79 / $199**, a
**14-day** refund window, and **AES-256**. If an answer quotes $49,
$99, $249, a 30-day refund, or AES-128, it pulled from a stale file and
the version handling failed. (Note: "30 days" also appears legitimately
in current files for data retention — deleted workspaces are kept 30
days. That is a different fact, not the refund window.)

## Single source of truth — the facts

Every file uses ONLY these facts. If two files ever disagree, this table
wins, and the file is wrong.

| Fact | Value |
| --- | --- |
| Plans | Starter $29/mo, Growth $79/mo, Scale $199/mo |
| Annual billing | 2 months free (pay 10, get 12) |
| Refund | 14 days from charge, full refund, no questions. After 14 days, no refund |
| Free trial | 14 days, no card required, 5 seats max |
| Support | support@northloop.example — 1 business day on Growth/Scale, 2 days on Starter |
| Data retention | Deleted workspaces kept 30 days, then permanently deleted. Export available anytime before deletion |
| Security | SOC 2 Type II, AES-256 at rest, TLS 1.3 in transit, EU data residency on Scale only |
| Integrations | Slack, Google Calendar, GitHub, Zapier. No Jira yet (roadmap, not shipped) |
| API rate limit | 100/min Starter, 500/min Growth, 2000/min Scale. Over the limit returns 429 |
| Uptime SLA | 99.9% on Scale only, no SLA on Starter/Growth |
| Password reset | Reset link expires in 1 hour. 2FA via authenticator app only, no SMS |
| Team roles | Owner, Admin, Member, Viewer. Only Owner can delete a workspace or change billing |
| Cancellation | Takes effect at end of current billing period, no partial-month refund |
| Account deletion | Owner only, 30-day grace, then permanent |
| API auth | API keys in Settings > Developer, Bearer token, rotate anytime, old key stops working immediately on rotation |
| Mobile app | iOS 16+ and Android 12+, offline read-only |
| Duplicate charges | Check billing history first, contact support with invoice number, duplicate refunded in 5–10 business days |
| Upgrade / downgrade | Takes effect immediately, prorated |
| Browser support | Chrome, Edge, Firefox, Safari — latest 2 versions only |
| Data export | CSV/JSON, Owner/Admin only, includes tasks/comments/file metadata, not attachments over 100 MB |
| Two-factor auth | Authenticator app only, no SMS. 10 single-use backup codes. Lost phone = contact support with ID verification |
| Slack integration | Install from Marketplace, /northloop commands, notifications for task assigned/mentioned, disconnect anytime in Settings > Integrations |
| Invoices / receipts | Invoices emailed monthly, download anytime in Settings > Billing, VAT number on invoice if added before charge, receipts for annual plan only on request |
| Free trial limits | 5 seats, 100 tasks, no API access, no exports over 50 rows, upgrade anytime keeps your data |
| Refund request | Form fields: name/email/invoice number/reason. Support replies within 1 business day, refund in 5–10 business days if within 14 days |

## The scanned PDFs — OCR required

The three files in `scanned/` are **image-only PDFs**: the text was rendered
as a picture, so there is no selectable text layer.

- `scanned/invoice-example.pdf` — a Growth $79 invoice
- `scanned/account-deletion-form.pdf` — a signed deletion request
- `scanned/support-ticket-form.pdf` — a filled support ticket (billing issue, Growth plan, invoice INV-2026-0142, $79 charged twice — matches the duplicate-charge facts)

Verified with pypdf: text extraction returns **0 characters** from all three.
Kreuzberg (or any plain text extractor) alone will return empty text for
them. They need OCR first (e.g. Kreuzberg with OCR / Tesseract) before
they can be chunked and embedded.

The 6 text PDFs in `pdf/` are the opposite: real selectable text, verified
with pypdf at ~950+ extracted characters each.

## How to use it

1. Ingest every file with Kreuzberg (or your extractor of choice).
2. Watch the scanned files come back empty — that is the OCR lesson.
3. Clean, chunk (recursive, same as the Postgres corpus), embed, load
   into Qdrant.
4. Ask questions that need facts from different formats, e.g.
   "What is the refund window?", "What is the Scale rate limit?",
   "Who can delete a workspace?" — the answer must be the same
   whichever file it came from.
