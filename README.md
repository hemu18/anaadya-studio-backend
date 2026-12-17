# Anaadya Studio

An AI creative tool that turns a single photo of a piece of jewellery into catalogue and on-model product images, with a person approving every step.

**Status: paused.** Catalogue images work end to end. Model images (earrings worn by an AI-generated model) did not reach the quality bar, so I took the deployed version offline rather than run something below standard. The write-up below covers what worked, what broke and what I would do next.

## The problem

A small jewellery brand was producing product images by hand, prompting a general-purpose image tool one picture at a time. Results varied, the jewellery itself was often redrawn (a different design from the real piece), and nothing was recorded. The brand needed consistent catalogue and model images, 3 to 10 times a week, without a photographer.

The hard requirement: **the jewellery in the final image must be the real piece, not an AI re-imagining of it.**

## What it does

1. **Upload** a photo of the piece, with its type and size. Inputs are validated (format, resolution, file size).
2. **Choose** catalogue or model image. For model images, a rotation of ten model profiles (complexion, outfit, hairstyle) suggests the next look and avoids the last five used.
3. **Review the prompt** before anything is generated. Free-text instructions are scanned against a blocklist (real people and celebrities, unsafe or inappropriate content) and sanitised.
4. **Generate** two variations as a background job, with live progress: image received, removing background, generating scene, compositing, saving.
5. **Review the output** against a checklist, then approve one variation.
6. **Download** the approved image. Every generation is logged with its status.

## How it works

```
React + Vite (Vercel)  ──►  FastAPI (Railway)
                              │
   upload ─► validate ─► prompt ─► [human approves prompt]
                              │
                       background job
                              │
     rembg: cut the real jewellery out of the photo
     gpt-image-1: generate the scene (or model) WITHOUT jewellery
     Pillow: composite the real piece onto the generated image
                              │
              [human reviews] ─► [human approves] ─► download
                              │
                 Cloudinary (private storage) + generation log
```

**Key design choice: never let the model draw the jewellery.** The image model only generates the setting (a styled surface, or a model wearing no earrings). The real piece is cut out of the original photo and composited in. That keeps the design 100% faithful.

**Human-in-the-loop gates, enforced in code.** Each session moves through a fixed sequence: input validated, prompt built, prompt approved, generated, output reviewed, approved, downloaded. Each stage requires exactly the previous one, so no stage can be skipped, from the UI or by calling the API directly. Attempts to skip are logged.

**Guardrails.** Prohibited-content scanning on user instructions, input validation, a cap on generation attempts per session, and a review checklist before approval. 40 unit tests cover guardrails, the gate sequence, prompts and the rotation logic.

## What worked

- **Catalogue images:** a generated scene with an empty centre, the real piece composited in, sized from its dimensions. Consistent and faithful.
- **Background jobs:** generation moved off the request path (`POST /api/generate` returns a job ID; the UI polls `/api/job/{id}`), which ended the 502 timeouts on long generations.
- **The approval flow and log:** every image traceable from upload to download.

## What broke, in order

Placing earrings accurately on an AI-generated model was the unsolved problem. The commit history tells the story:

1. **Image-edit endpoint** (ask the model to add the real earring): about 80 to 85% design accuracy. Not acceptable when the product must be exact.
2. **MediaPipe face landmarks** to find the ear lobes: worked locally, but the library failed on the headless hosting environment.
3. **OpenCV face detection** as a lighter replacement: also unreliable in that environment.
4. **Fixed proportions** calibrated to the model image layout, plus prompts that guarantee updos with both ears visible: reliable to run, but placement drifted with each generated face.
5. **Vision description** (describe the piece, let the model place it): natural-looking, but back to the model redrawing the design.

Back on a local machine, MediaPipe landmarks got within a few pixels of the ear lobes. The fix is to run that on a host that supports it, then test across many generated faces before going live again.

## What I would do next

- Move the backend to a standard Linux host where MediaPipe runs, and use landmark-based placement.
- Add an automated check that measures placement error on a fixed set of test faces, as a release gate.
- Replace the in-memory session store with Redis before supporting more than one user.

## Run it locally

```bash
cp .env.example .env          # add your own OpenAI and Cloudinary keys
pip install -r requirements.txt
uvicorn main:app --reload     # API docs at http://localhost:8000/docs
pytest tests/
```

The frontend lives in [anaadya-studio-frontend](https://github.com/hemu18/anaadya-studio-frontend).

## Stack

FastAPI, Pydantic, OpenAI gpt-image-1, rembg (U2Net), Pillow, Cloudinary, React, Vite, Tailwind. Hosted on Railway (API) and Vercel (UI) while live.

## Documentation

Built as a product, not a script: PRD, high- and low-level design, a photography SOP that defines the guardrails, a deployment guide and a user manual.
