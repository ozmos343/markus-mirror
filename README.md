# markus mirror — vercel port

a static chat page plus one python serverless function, transliterated from
`~/workspace/markus-web/app.py` (the hugging face gradio app). same gemini
mirror engine, same system spec (`MARKUS_SYSTEM_SPEC.md` v3.2), same model
order and generation config. the gradio ui is gone; the page is plain
html/css/js with no build step.

## files
- `index.html` — the chat page (message list, input, the 12 calibration
  probes as one-tap buttons, example prompts)
- `api/respond.py` — POST {"history": [{"role", "text"}], "prompt"} ->
  {"text"} or {"error"}. stdlib only (urllib).
- `MARKUS_SYSTEM_SPEC.md` — the system prompt, loaded at runtime (also
  copied to `api/` next to the function; an embedded verbatim copy in
  `respond.py` is the fallback if the file is not bundled)
- `api/MARKUS_SYSTEM_SPEC.md` — same file, next to the function

## environment variables
- `GEMINI_API_KEY` (production, required) — the gemini api key. without it
  the chat answers "the mirror is offline". set it in the vercel dashboard
  (project settings → environment variables) and redeploy.
- `GEMINI_MODEL` (optional) — defaults to `gemini-4-hydrogen`; falls back
  to `GEMINI_FALLBACK_MODEL` if that is set.
- `GEMINI_FALLBACK_MODEL` (optional, no default) — second model tried
  when the first fails. the old literal fallback
  (`gemini-3.5-flash-lite`) was removed dec 8, 2026: flash-lite is a
  retired model family and no longer resolves, so it only added a
  guaranteed-failed attempt. set this to a live model name to restore
  the fallback.

## deploy
from this directory:

    vercel deploy --prod --yes --scope ${VERCEL_SCOPE:-ozmos}

`VERCEL_SCOPE` — the vercel scope in the deploy line above
(default `ozmos`).

then point `markus.casuconsulto.click` at the project (porkbun CNAME to the
per-domain `vercel-dns-017.com` target from `vercel domains verify`).

## notes
- the hugging face space (`ozmos/markus`) stays up until this is live.
  the hub card currently links there; switch it to markus.casuconsulto.click
  after the deploy.
- the key is never logged, returned, or written to any file. error strings
  carry http status codes only, never request urls.
- streaming was dropped: the gradio app streamed tokens; this port does one
  request and one response per message.
- probes run cold (no chat history), matching the gradio app's run_probe.

---

## license

wtfpl v2 — see `LICENSE`.
