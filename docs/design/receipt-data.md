# Receipt data from Hungarian shop receipts (feasibility note)

**Status:** Assessed 2026-12-12, not planned; listed as a [future-work item in the roadmap](../planning/roadmap.md#future-work-options-beyond-the-committed-scope) at the author's request. A further-development option for the thesis's "Továbbfejlesztési lehetőségek" section and for Szakdolgozat II.; nothing here is built or committed.

**Question (author, 2026-12-12):** if FinSync scans the code on a Hungarian shop receipt, does it get usable data, is it legal, and is it worth building before the thesis?

## Short answer

- **Old online cash registers (most receipts today):** the decree on online cash registers ([48/2013. (XI. 15.) NGM rendelet][ngm48]) has no QR-code or barcode requirement for the printed receipt; the receipt carries the AP number and the NAV check code as printed text. A barcode a shop prints on its own (returns, loyalty) is not standardised. Scanning these receipts gives nothing reliable; line items would need OCR of the printed text.
- **New e-cash registers (e-pénztárgép, since 1 July 2025):** the e-receipt decree ([8/2025. (III. 31.) NGM rendelet][ngm8]) requires a QR code on the customer display and at the end of every paper copy. It holds the AP number, the receipt's sequence number, the issuer's tax-number core, date and time, a purchase summary and the data needed to download the receipt from NAV's central receipt store (*Nyugtatár*). The full e-receipt in the store has the **line items** (name, quantity, unit price, line price, product code, VAT). The exact QR layout is set by NAV's developer documentation, not by the decree.
- **Legal:** reading the code on your own receipt is not restricted. Downloading the receipt from the Nyugtatár is reserved for buyer apps (*vevői alkalmazás*) that hold a NAV permit, so FinSync could not fetch line items from the QR without becoming a permitted buyer app. Importing a file the user exports from NAV's own eNyugta app is a lawful route.
- **Recommendation:** out of scope before M3 (Jan 15) and the feature freeze (Dec 18). Worth naming in the thesis as future work, because line items are exactly what the categorizer lacks for mixed-assortment supermarkets.

## Findings

### 1. Two kinds of register, two kinds of receipt

| | Online cash register (online pénztárgép) | E-cash register (e-pénztárgép) |
| --- | --- | --- |
| Rule | [48/2013. NGM rendelet][ngm48] | [8/2025. NGM rendelet][ngm8] |
| Receipt to buyer | Paper | E-receipt in the buyer app, paper copy on request |
| Code on the receipt | No QR or barcode required; AP number and NAV check code printed as text | QR code (ISO/IEC 18004) on the display and on every paper copy (8/2025, 2. melléklet B) V. 2–3, B) II. 9. j)) |
| Line items reachable by the buyer | Only what is printed | Yes, in the Nyugtatár through a buyer app ([NAV eNyugta manual][navmanual], 7.2) |
| Timeline | New registers can be commissioned until 31 Dec 2026 (48/2013, 78/I. §); use allowed until 30 June 2028 ([Adóvilág][adovilag], [Accace][accace]) | Voluntary since 1 July 2025; compulsory for receipt issuers from 1 July 2028 ([Adóvilág][adovilag]) |

So until mid-2028 most receipts a household collects are old-style paper receipts with nothing standard to scan. The share of e-receipts grows only as shops replace their registers.

The September 2026 "nyugtaadat-szolgáltatás" ([Adózóna][adozona], [Accace][accace]) is a different thing: businesses that issue paper-book or computer receipts report daily totals per VAT rate to NAV. Buyers get nothing from it.

### 2. What the e-receipt QR code holds

From 8/2025. NGM rendelet, 2. melléklet:

- **B) V. 2:** the QR code shows the receipt's AP number, sequence number, tax-number core, date and time, purchase summary, and the data needed to download and read the receipt.
- **B) V. 3 and B) II. 9. j):** the code is printed at the end of every paper copy and allows lookup in the Nyugtatár.
- **21. § (1):** the minimum content and format are set by NAV's developer documentation (*Fejlesztői Dokumentáció*).
- **A) 5–7:** the receipt is encrypted with a key from the buyer app, or with a key pair the register generates when the buyer gives none; the register must also support an IT solution that prevents profiling of buyers (3. melléklet B) II. 2).

Without the download step the QR alone gives roughly what an online-register receipt already shows: shop, time, total. That is enough to match a receipt to a bank transaction (same amount, close in time), not enough to split the basket into categories.

### 3. Access to the line items

- The Nyugtatár keeps e-receipts for ten years and makes them available to the buyer (8/2025, 46. §).
- Buyers reach them through a buyer app. NAV's free **eNyugta** app (Android and iOS) scans the register's QR code, shows the line items and exports receipts to **Excel, HTML, encrypted XML** or an XML of lookup keys only ([NAV eNyugta manual][navmanual], 5.3.7, 7.1, 7.2). Receipts are stored only on the phone (5.2). The manual describes no API.
- Other companies may build buyer apps, but only with a NAV permit; a reseller's guide gives a fee of HUF 500,000 ([Pénztárgépem][penztargepem], not checked against the Art. text). The decree requires every buyer app to offer export "so receipts can go to another system".

### 4. Legality and privacy

- **Reading your own receipt** (photo, OCR or the QR code) is not restricted by any rule found. The receipt is the buyer's own document.
- **Fetching from the Nyugtatár** directly is for permitted buyer apps only; FinSync must not reproduce that protocol without a permit.
- **GDPR:** the shop on a receipt is usually a business, not a data subject. But once stored in FinSync, line items are the member's personal data and say much more about a household than a card total (medicine, alcohol, tobacco). It falls under the same lawful basis as the existing transaction data in the family-pilot privacy notice draft (kept outside the repository), which would need a new paragraph: what is stored, who in the group sees line items (perhaps only the uploader by default), and that line items are never sent to the LLM without the same consent as card texts ([ADR 0013](../architecture/decisions/0013-llm-in-the-live-flow.md)).
- If the user requested an invoice, the e-receipt also holds the buyer's name and address; an import should drop them.

## Options, effort and value

| Option | What FinSync gets | Effort (estimate) | Value |
| --- | --- | --- | --- |
| A. Scan the QR on e-receipt copies, no download | Shop, time, total, receipt ID; match to the bank transaction | Small once the QR layout is known (needs NAV developer documentation); few receipts carry it before 2028 | Low: the bank notification already gives amount and time |
| B. Import the eNyugta app's Excel or XML export | Line items of e-receipts, then category lines per receipt | Medium: a new import format, line-to-category step, matching to the card transaction, privacy notice and group-visibility decision | High for mixed supermarkets, but limited by e-receipt spread |
| C. OCR of paper receipt photos | Line items of any receipt, with errors | Large: OCR quality on thermal paper, per-chain layouts, a new evaluation set | High in theory, a thesis of its own |
| D. Become a permitted buyer app | Everything, automatically | Very large plus a permit and fee | Not realistic for a thesis |

## Recommendation

Do not build any of it before M3 (Jan 15, 2027); the feature freeze is Dec 18 and the evaluation and manuscript come first. In the thesis, name **option B** as the most promising further development: it is lawful, uses an export NAV's own app already offers, and gives the categorizer the basket information whose absence caused all five wrongly settled test items (mixed-assortment supermarkets, see [categorization design](categorization.md)). Its reach grows as e-cash registers become compulsory in July 2028. Mention options A and C as weaker alternatives and D as out of reach.

Open points before anyone builds option B: a real eNyugta export to learn the format (with the [bank-notification privacy](../../.claude/skills/bank-notification-privacy/SKILL.md) rules applied to receipts too), and the public availability of NAV's developer documentation.

## Sources

Checked on 2026-12-12.

- [48/2013. (XI. 15.) NGM rendelet][ngm48] (online cash registers), Nemzeti Jogszabálytár. The receipt annex was not read line by line; no QR provision was found in the text.
- [8/2025. (III. 31.) NGM rendelet][ngm8] (e-cash registers and e-receipts), Nemzeti Jogszabálytár.
- [NAV eNyugta Vevői Applikáció, Felhasználói kézikönyv][navmanual], version 1.0, July 2025.
- [Az e-nyugta-rendszer bemutatása][adovilag], Adóvilág, 2025-08-04.
- [Nyugtaadat-szolgáltatás 2026][accace], Accace.
- [Indul a nyugtaadat-szolgáltatás][adozona], Adózóna.
- [Hol lesz a blokkom? (e-nyugta és vevői alkalmazás)][penztargepem], Pénztárgépem (reseller; fee figure only).

[ngm48]: https://njt.jog.gov.hu/jogszabaly/2013-48-20-2X
[ngm8]: https://njt.jog.gov.hu/jogszabaly/2025-8-20-2X.5
[navmanual]: https://nav.gov.hu/pfile/file?path=%2Fado%2Fenyugta%2Fvevoknek%2Fvevoi-applikacio---felhasznaloi-kezikonyv
[adovilag]: https://adovilag.hu/2025/08/04/az-e-nyugta-rendszer-bemutatasa/
[accace]: https://www.accace.hu/nyugtaadat-szolgaltatas/
[adozona]: https://adozona.hu/2026_os_adovaltozasok/NAV_nyugtaadatszolgaltatas_Penztargep_Porta_YRFELS
[penztargepem]: https://www.penztargepem.hu/e-nyugta-vevoi-alkalmazas
