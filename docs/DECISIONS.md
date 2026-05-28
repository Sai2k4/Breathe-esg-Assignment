# DECISIONS.md

## 1. I used CSV upload instead of direct integrations

The assignment mentioned SAP, utility portals, and travel platforms. Each of these can expose data in different ways.

For the prototype, I chose CSV upload because:
- it is realistic during early enterprise onboarding
- analysts can inspect the files manually
- it avoids spending all 4 days on authentication and API setup
- it still demonstrates the hard part: normalization and review

In production, this can be extended to SAP OData, utility APIs, and Concur/Navan APIs.

## 2. SAP subset chosen

I handled SAP fuel/procurement-like flat file exports.

The sample includes:
- German-style column headers
- plant code
- material code
- quantity
- unit
- inconsistent date formats

Example columns:
- Belegdatum
- Werks
- Material
- Kurztext
- Menge
- ME

Why:
SAP exports can be unfriendly and may contain German headers depending on configuration. This makes the sample more realistic than a toy CSV.

Ignored:
- IDoc parsing
- BAPI integration
- SAP authentication
- full procurement hierarchy
- plant lookup enrichment

## 3. Utility subset chosen

I handled portal CSV electricity exports.

The sample includes:
- account number
- meter id
- site
- billing start
- billing end
- usage
- unit
- tariff

Why:
Facilities teams often download electricity data from utility portals. Billing periods also may not align perfectly with calendar months, so billing_start and billing_end are stored.

Ignored:
- PDF bill parsing
- tariff cost calculation
- demand charges
- meter interval data

## 4. Travel subset chosen

I handled corporate travel export CSV.

The sample includes:
- employee id
- trip id
- travel type
- origin
- destination
- distance
- nights
- amount
- currency

Why:
Travel platforms expose flights, hotels, and ground transport as different categories. Different categories need different emission factors.

Ignored:
- airport distance calculation when distance is missing
- direct Concur/Navan OAuth
- multi-leg trips
- currency conversion

## 5. Review workflow

I used this flow:

PENDING / FLAGGED -> APPROVED / REJECTED -> LOCKED

Why:
Analysts need to inspect suspicious rows before audit. Once locked, records should not change.

## 6. Questions I would ask the PM

1. Which emission factor methodology should we use?
2. Should emission factors be country-specific?
3. Should approval require one analyst or two analysts?
4. Should locked records be reversible by admins?
5. Do clients upload files manually or should ingestion be scheduled?
6. Which SAP integration is most common for the client?
7. Are utility bills usually CSV, PDF, or API-based?
8. Which travel platform does the client use?