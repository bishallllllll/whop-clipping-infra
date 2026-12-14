# IceTingle YouTube API — re-auth runbook (PERSISTENT)

Standing order from Bishal, 2026-11-28: **if the IceTingle YouTube API token ever dies, re-auth it WITHOUT asking him.** Use the browser method below. Do not ask him to click anything himself. Only stop and tell him if the browser hits a sign-in challenge needing his phone tap / code.

## What is what
- Channel: IceTingle ASMR, `UCOkQFMktUNjdjUIxjHPyjww`
- Google account: Jade Henry, `your-email@example.com` — signed in in the cloud browser default profile (verified by the Nov 28 warmup: IceTingle active channel). The BROWSER session stays alive even when the API token dies. That is the whole trick.
- Uploader: `~/workspace/whop-clipping/yt_upload.py --channel icetingle`
- OAuth helper: `~/workspace/whop-clipping/oauth_connect.py`
- Token store: `~/workspace/whop-clipping/yt-oauth.json` (0600)
- Probe: `~/workspace/whop-clipping/icetingle_token_probe.py` (read-only, uploads nothing)

## 1. Probe (health check)
```
python3 ~/workspace/whop-clipping/icetingle_token_probe.py
```
- `PROBE RESULT: TOKEN_LIVE, identity matches` → healthy, stop.
- `PROBE RESULT: REFRESH_FAILED http 400 ... invalid_grant` → dead, go to step 2.
- Any other failure → report it, do not guess.

Note: the `.bak-20261030-reauth` and `.bak-20261031-reauth` token copies hold the SAME refresh token as the live file (verified Nov 28). There is no backup token to restore. A dead token always means a fresh consent.

## 2. Generate the consent URL
```
cd ~/workspace/whop-clipping
python3 oauth_connect.py --url --channel-id UCOkQFMktUNjdjUIxjHPyjww --name "IceTingle ASMR"
```
Scopes in the URL: `youtube.upload`, `youtube.readonly`, `youtube.force-ssl` (force-ssl is required — without it, later metadata updates 403). `access_type=offline`, `prompt=consent`.

## 3. Approve in the browser (browser task)
Start a `browser.browse` task (cloud browser — it shares the default profile where Jade Henry is signed in), `account_hint: your-email@example.com`, sites `accounts.google.com`, task:
- Open the exact consent URL from step 2.
- Sign in as Jade Henry if asked; if another Google account is offered, switch to `your-email@example.com`. NEVER use another account.
- Approve the YouTube scopes for the IceTingle ASMR channel.
- Google redirects to `http://localhost:8080/?code=...` — that page WILL fail to load ("unable to connect"). That is expected, not an error.
- The task's deliverable is the exact `code=` value from the address bar, character for character.
- If Google asks for a verification code or phone tap during sign-in: STOP the re-auth and report exactly what it asked to Bishal. Do not loop or retry.

## 4. Exchange the code
```
python3 oauth_connect.py --exchange --channel-id UCOkQFMktUNjdjUIxjHPyjww --name "IceTingle ASMR" --code <code>
```
This stores the new refresh token in `yt-oauth.json` keyed by channel ID.

## 5. Verify before ANY upload
```
python3 ~/workspace/whop-clipping/icetingle_token_probe.py
```
Must print `TOKEN_LIVE, identity matches` with id `UCOkQFMktUNjdjUIxjHPyjww`. Only then is the API path live for batch 3.

## Hard rules (never break these)
- YouTube NEVER goes through Buffer. Buffer is Instagram + Facebook only. A dead token never justifies a Buffer fallback.
- Never re-upload / re-post the closed batch-2 legs: mangosteen, apricot, starfruit (closed by Bishal Nov 28).
- Never ask Bishal for the consent click, the code, or a password. The browser task does the click; the code comes back through the task.
- A weekly cron (`icetingle-youtube-token-watch`) runs this probe and, on `invalid_grant`, runs steps 2–5 on its own. If that cron hits a sign-in challenge, it reports to Bishal instead of looping.

## History
- Token died server-side between Oct 31 and Nov 7, 2026 (probe Nov 7: invalid_grant). Re-verified dead Nov 28 (same error, read-only probe).
- Nov 28: Bishal ordered the Buffer→API switch and this persistent auto re-auth. Browser re-auth COMPLETED Nov 28 ~11:11 IST (Jade Henry consent, phone tap Yes + 26, code exchanged, probe TOKEN_LIVE, identity matches) — API path live for batch 3. Weekly token-watch cron (Saturdays ~09:27 IST) now guards it. Still owed: disconnect YouTube inside Buffer + delete the 3 errored queue entries.
