# Outstanding: production readiness

## Human, browser based
- [ ] GitHub: review and merge `feat/security-hardening` in both repos
- [ ] GitHub: confirm Actions workflow permissions are least privilege
- [ ] Hosting panel: confirm FTPS credentials, rotate if ever shared
- [ ] Hosting panel: set portal environment values, including `WORLD_URL`
- [ ] LNbits web UI: create or confirm wallet for this app
- [ ] LNbits web UI: copy base URL and invoice/read key into `.env` locally
- [ ] LNbits web UI: set webhook URL and matching webhook secret
- [ ] Browser: walk reader path end to end, portal to world to unlock
- [ ] Browser: confirm `/docs` is hidden in production

## Node and app
- [x] Production secrets generated locally, `.env` permissions `600`
- [x] Simulator canonical case fixed, 12 tests passing
- [ ] Fill `LNBITS_BASE_URL` and `LNBITS_API_KEY` in `.env`, never in chat
- [ ] Decide Nostr bot: fill relays and key, or leave disabled deliberately
- [ ] Confirm bind address and reverse proxy or tunnel for web app link
- [ ] Restart service, check logs, confirm mock invoice mode is off

## Deploy and content
- [ ] Commit security, simulator, and this file; push branch
- [ ] Deploy PHYB site over FTPS, verify live pages
- [ ] Build EPUB from scattered markdown, check metadata and cover
- [ ] Check portal links resolve to live world URL

## Verification
- [ ] `python -m py_compile` changed files before pytest
- [ ] Full test suite green
- [ ] Real small invoice paid, webhook received, unlock granted
- [ ] Wrong webhook secret rejected
