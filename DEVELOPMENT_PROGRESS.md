# Development progress (2026-12-10)

## Verified
- [x] FastAPI `/api/health`, `/api/scan`: 9 pytest tests pass
- [x] Next.js production build succeeds, npm audit clean
- [x] Production page returns 200; scan works through the Next.js proxy

## Not verified
- [ ] UI clicked through in a real browser (layout, mobile, error state)
- [ ] Push to GitHub (no repository access in the build session)

## Limits
Keyword rules, not a trained model or LLM. English only. Misses reworded scams
and can flag genuine messages. No rate limiting, auth or storage.

## Next
1. Push, then browser-test the UI.
2. Collect labelled sample messages and measure false positives and misses.
3. Add CI (pytest + next build).
4. Only then: LLM analysis or further modules.
