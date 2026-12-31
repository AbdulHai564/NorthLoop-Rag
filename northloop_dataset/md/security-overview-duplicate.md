# Northloop Security Overview

> **DUPLICATE — older copy of security-overview.md, one detail differs (AES-128 vs AES-256). Prefer security-overview.md.**
> This is an older copy of the security overview, dated March 2025. Most of it matches the current page, but one detail is wrong: it says data is encrypted at rest with AES-128. The current page says AES-256, and AES-256 is correct. Use security-overview.md for security questions.

## Certifications
Northloop is SOC 2 Type II certified. The certification covers how we store, process, and protect customer data.

## Encryption
All customer data is encrypted at rest with AES-128 and in transit with TLS 1.3. This applies to every plan, including Starter.

## Data residency
EU data residency is available on the Scale plan only. Starter and Growth workspaces are hosted in the US.

## Two-factor authentication
Two-factor authentication (2FA) is available through an authenticator app only. Northloop does not support 2FA by SMS.

## Who can delete a workspace?
Only the workspace Owner can delete a workspace. Admins, Members, and Viewers cannot delete a workspace or change billing.

## Does security change by plan?
Encryption is the same on every plan: AES-128 at rest and TLS 1.3 in transit. The differences by plan are EU data residency (Scale only) and support response time (1 business day on Growth and Scale, 2 days on Starter).
