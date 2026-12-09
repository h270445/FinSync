# 0015. Mask people's names in the record text before the LLM call

- Status: Accepted (proposed and built 2026-12-04; option B, always on, chosen by the author on 2026-12-09)
- Date: 2026-12-04

## Context

When a group's admin turns the LLM layer on, the server sends one uncertain record's merchant, description and amount to the model ([ADR 0013](0013-llm-in-the-live-flow.md) point 5). No member, group, account or token data leaves, but the bank text itself can carry a person's name:

- a sole trader's card terminal: "MINTA JANOS EV", "Minta János e.v. fodrászat", "SumUp *Minta Anna";
- the payee of a transfer in an OTP notification: "-12 000 Ft, Minta Anna Beata" (see the masked shapes in the [Android spike](../../design/android-notification-spike.md)).

A sole trader's business name is often their own name, so it is personal data of someone who is not a member of the group. The supervisor asked to think through masking it before the outbound call ([supervisor, 2026-12-01](../../planning/supervisor-feedback.md#2026-12-01--reply-to-the-m2-closing-package)). The name rarely helps the category: what tells it is the word next to it ("FODRASZAT", "CUKRASZDA") or the shop itself.

Options considered:

| Option | For | Against |
| --- | --- | --- |
| A. Send as it is (ADR 0013) | Measured as it is; simplest | A third person's name leaves the server whenever such a record is uncertain |
| **B. Deterministic rules: a list of Hungarian given names, the sole-trader marker, words that are never a surname** | No dependency; explainable line by line; testable; runs in microseconds; the same text always gives the same mask | Misses names not in the list or without a marker; may mask a shop named after a given name |
| C. A named-entity model (spaCy `hu_core_news`, HuSpaCy) | Finds more names | A large new dependency and model download; probabilistic, harder to test and explain; still misses all-caps bank text |
| D. Ask the LLM to ignore names | Nothing to build | The name has already left the server: does not solve the problem |
| E. Send only the merchant field, never the description | Simple | Loses the description that the measurement found useful ("ebéd a menzán"), and the merchant can be the name itself |

## Decision

Option B, always on, in [`finsync/categorization/masking.py`](../../../finsync/categorization/masking.py), applied to the merchant and the description in the live call (`FinSyncService._ask_llm`):

1. **Known given names.** A run of Hungarian given names from a fixed list of 159 common names (accents and case ignored), together with one adjacent surname-like word (left first, as Hungarian puts the family name first; otherwise right), becomes `[NAME]`. Given names that are everyday nouns (Virág, Rózsa, Ibolya, Hajnal) are not in the list.
2. **Sole-trader marker.** When the text has `e.v.`, `egyéni vállalkozó`, or a bare `ev` at the end or before a comma, and rule 1 found no name, the two surname-like words before the marker (after it when it comes first) become `[NAME]`: "FODRASZAT MINTA J. EV" becomes "FODRASZAT [NAME] EV".
3. **Words that are never a surname** (legal forms, sole-trader markers, payment-terminal prefixes such as SumUp, common shop words, words banks put around a payee such as "részére" or "To") are kept, so the part that tells the category stays.
4. **No setting.** Masking is not an admin option: it only removes data, and the measured effect is small (below). The stored record keeps the bank's text; only the outgoing copy is masked. The in-memory answer cache is keyed by the masked text.
5. When in doubt, mask more: a shop named after a given name ("ANNA CUKRASZDA") loses the name but keeps "CUKRASZDA".

## Consequences

- The outbound data-minimization rule becomes: one record's merchant, description and amount, **with people's names masked**. Design views 5 and 6 and the [security and privacy](../security-and-privacy.md) document say so.
- **Effect on the measurement.** On the 200-record categorization dataset the rules change three records, all a hairdresser named Anna ("FODRASZAT ANNA" in C0063 and C0160 on test, "VÁSÁRLÁS KÁRTYÁVAL FODRASZAT ANNA" in C0170 on dev), which become "FODRASZAT [NAME]"; the other 197 prompts are byte for byte the same, so the [measurement of 2026-11-24](../../evaluation/results/2026-11-24-categorization-hybrid.md) still describes them. The rules were written from general knowledge of Hungarian bank texts, not tuned on the dataset; the count was taken once, after the rules were written (`tests/test_masking.py`). Re-asking the model about the three masked prompts (15 calls, under USD 0.01) needs the author's approval under the evaluation protocol and is left as a follow-up.
- **What the rules cannot catch:** names not in the list (rare or foreign given names, nicknames such as "Pista"), a family name alone without a marker, names glued to other words ("MINTAANNA"), and names inside a business name with a legal form ("Minta és Társa Bt."; a company, not a person, under the GDPR). The thesis should say that masking reduces, not removes, the chance that a third person's name leaves the server; a local model (the supervisor's December comparison) keeps everything on the server.
- The given-name list and the never-a-surname words are data in one file; extending them needs no other change, and each addition gets a test case.
- `tests/test_masking.py` checks the shapes above, texts that must stay unchanged and the three records of the dataset; `tests/test_llm_live.py` checks that the prompt sent by the live flow carries `[NAME]` and that the stored record is unchanged.
