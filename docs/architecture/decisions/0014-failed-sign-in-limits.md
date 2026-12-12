# 0014. Failed sign-in limits: per login and address, no lockout from one address

- Status: Accepted (proposed and built 2026-12-04; option C chosen by the author on 2026-12-09)
- Date: 2026-12-04

## Context

Web sign-in takes an e-mail address or member id and a password ([ADR 0010](0010-web-sign-in.md)). Until now nothing limited how many passwords one could try. [ADR 0012](0012-no-multi-factor-authentication.md) named a failed sign-in limit as the proportionate answer instead of multi-factor authentication, and the supervisor asked for it before a public live demo ([supervisor, 2026-12-01](../../planning/supervisor-feedback.md#2026-12-01--reply-to-the-m2-closing-package)).

Forces:

- **Guessing must be slow.** Passwords are at least 10 characters and stored with scrypt, but without a limit a script can still try one password after another.
- **A stranger must not lock out a member.** The live demo will be public and its demo logins will be shared with visitors; a classic account lockout ("5 failures lock the account") would let anyone make the demo unusable with five requests.
- **One process, no shared cache.** The API runs as one process ([ADR 0007](0007-how-external-clients-reach-the-api.md)); there is no Redis or similar store.
- **The answer must not reveal members.** A refused sign-in must look the same for a known and an unknown login ([ADR 0010](0010-web-sign-in.md)).

Options considered:

| Option | For | Against |
| --- | --- | --- |
| A. Lock the account after 5 failures | Simple, common | Anyone can lock out a known login (the demo accounts) from one machine |
| B. Limit per client address only | Simple; no lockout | Many addresses (a botnet, rotating proxies) can guess one account freely |
| **C. Three sliding windows: login and address, address, login** | One machine is stopped quickly; spraying many logins from one address is stopped; guessing one login from many addresses is capped; a lockout needs many addresses | Three counters instead of one; in memory, lost on restart |
| D. Increasing delays (sleep before answering) | No hard refusal | Holds a worker per attempt; easy to exhaust the server; the user does not see why it is slow |

## Decision

Option C, in [`finsync/core/sign_in_limits.py`](../../../finsync/core/sign_in_limits.py):

1. Failed sign-ins (unknown login, member without a password, wrong password) are counted in three sliding 15-minute windows: per login **and** client address (5), per client address (20), per login (30). E-mail logins are counted in any case, like the sign-in itself.
2. When any count is reached, `POST /v1/session` answers `429` with `Retry-After` (seconds until the oldest counted failure leaves the window) and the error `Too many failed sign-in attempts. Try again later.`, **before** the password is checked: a refused attempt costs no scrypt work and says nothing about the password or whether the member exists. The web app shows a Hungarian message.
3. A successful sign-in clears the count of its own login and address only.
4. The counts are in memory, bounded to 50 000 keys. The client address is the one Uvicorn reports: with the default settings it takes `X-Forwarded-For` only from a proxy on `127.0.0.1`, which is where the HTTPS tunnel of ADR 0007 connects from. A deployment behind another proxy sets `FORWARDED_ALLOW_IPS` to that proxy's address.
5. Only the web sign-in is limited. API tokens are 32 random bytes and cannot be guessed; other routes need a token or a session.

## Consequences

- One machine gets 5 tries per login per 15 minutes; the thesis can name the attack each window answers.
- To lock out a login for everyone an attacker needs 30 failures in 15 minutes, which is far beyond one person and, from one address, impossible because the address limit (20) comes first. The member can still sign in from their own address unless their own address has 5 failures for that login.
- A restart clears the counts. With one process this is accepted; more processes would need a shared store (a database table or Redis), the same limit as the LLM runner of [ADR 0013](0013-llm-in-the-live-flow.md).
- Users behind one address (a dormitory, a mobile carrier's NAT) share the address limit of 20 failures; for a household app this is acceptable.
- Tested in `tests/test_sign_in_limits.py` (windows, normalisation, the three limits, reset on success, no password check when refused, the same `429` for a known and an unknown login) and in the web sign-in test.
- Not built: step-up re-authentication for issuing tokens and changing roles (ADR 0012's other proportionate step) and a notification to the member about failed attempts.
