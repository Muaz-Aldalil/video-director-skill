# 01 — Commercial & Performance Advertising Strategy

> Load this playbook when scripting, briefing, or reviewing paid video ads, launch commercials, Reels/TikTok promos, or conversion-focused video campaigns.

---

## 1. The Performance Creative Brief (Not a Loose Brand Brief)

Classic agency briefs center on one vague tagline. Performance commercial briefs center on a **falsifiable creative hypothesis** because paid creative is an iterative testing system (across large Meta spend benchmarks, only ~5% of ad creatives become scalable winners — disciplined hypothesis diversity beats guessing).

Every brief MUST lock these 6 fields before scripting:
1. **Single Primary KPI:** Choose ONE (`3-Second Thumbstop Rate`, `Hold Rate / ThruPlay`, `Outbound CTR`, `Signup/Lead CPA`, or `Purchase ROAS`).
2. **Exact Schwartz Awareness Level (Pick ONE — "Everyone" is invalid):**
   - **Unaware:** Doesn't know they have a problem → Lead with a surprising pattern interrupt, story, or relatable daily friction.
   - **Problem-Aware:** Feels the pain, doesn't know solutions → Lead with sharp pain agitation (`PAS`) and visible frustration.
   - **Solution-Aware:** Knows category exists, comparing approaches → Lead with **Us vs. Them** differentiation or mechanism reveal.
   - **Product-Aware:** Knows your product, hesitating → Lead with **proof**, objection handling, live demo, or risk reversal.
   - **Most-Aware:** Ready to buy → Lead immediately with the **offer, deadline, or launch reveal**.
3. **Core Messaging Angle:** One pain, desire, or enemy per video. Never cram 5 value propositions into a 15-second Reel.
4. **Message-Match Chain (`Hook → Body → CTA → Landing Page`):** The promise made in seconds `0.0–3.0` MUST be resolved visually in the body and echoed verbatim on the CTA & destination page.
5. **Verified Proof Assets Only:** Only real numbers, real UI screens, real customer quotes supplied by the Owner or live website.
6. **Compliance & Claim Substantiation:** Flag medical, financial, income, or before/after claims for Owner approval before rendering.

---

## 2. The 6 Battle-Tested Commercial Video Structures

### A. PAS — Problem · Agitate · Solve *(Best for 15–30s Paid Reels/TikTok)*
- `0.0–2.5s` **Hook (Problem):** Name or visually show the exact painful moment.
- `2.5–6.0s` **Agitate:** Quantify wasted time/money/stress (show the messy "old way").
- `6.0–12.0s` **Solve (Product Hero):** Crisp transformation/demo of your product fixing it in 1–2 steps.
- `12.0–15.0s` **Proof + CTA:** Concrete outcome + single unmistakable call to action.

### B. AIDA — Attention · Interest · Desire · Action *(Best for 20–45s Brand/DTC Commercials)*
- `0–3s` **Attention:** High-contrast visual shock, bold kinetic slam, or unexpected statement.
- `3–10s` **Interest:** Show the unique mechanism ("how it actually works").
- `10–20s` **Desire:** Lifestyle/workflow payoff, crisp product close-ups, real outcomes.
- `20–25s` **Action:** Brand lockup + offer/URL + urgency (only if real).

### C. Native UGC / Creator-Style Ad *(Best for Cold Meta & TikTok Acquisition)*
- Feels native to the feed (not an over-produced TV commercial).
- `0–2.5s` Talking-head or POV hand-held visual hook + bold native-style caption (`"I wasted 6 months until I tried..."`).
- `2.5–12s` Fast jump-cuts (silences stripped via `ffmpeg-skill`), interspersed with crisp 2–3s product UI/B-roll cutaways (`motion-broll`).
- `12–20s` Direct demonstration of the "aha moment" + casual recommendation CTA.

### D. Before → After → Bridge *(Best for Visual Products, SaaS & Services)*
- `0–3s` **Before:** Split-screen or red-tinted chaos state (slow, cluttered, manual).
- `3–7s` **After:** Clean, fast, calm result state (the dream outcome shown immediately).
- `7–13s` **Bridge:** Reveal the product as the exact bridge connecting Before to After.
- `13–15s` **CTA:** Brand lockup + action.

### E. Product Launch / Hype Hero Film *(Best for 12–20s Launch Stings & Showreels)*
- Beat-locked (`120–132 BPM`) visual showcase: Spark Open → Brand Slam → Kinetic Value Triplet → Signature 3D/Particle Visual → Live UI Micro-Moment → End Card (`explainer-high-energy` or `remotion-best-practices`).

### F. Us vs. Them / Comparison Split *(Best for Solution-Aware Retargeting)*
- Dual vertical split (`Top = Old Way` vs. `Bottom = Your Product` on 9:16; Left vs. Right on 16:9).
- Animate a live side-by-side race (timer counting up on old way while your product hits `Done ✓` in 2 seconds).

---

## 3. Scroll-Stop Hook Engineering (Seconds 0.0–3.0)

In vertical social feeds, viewers decide in **< 1.5 seconds** whether to swipe. Every commercial or Reel needs a **3-Channel Synchronized Hook** (Visual + On-Screen Text + Audio):

| Hook Archetype | Visual Execution (0.0–1.5s) | On-Screen Text Pattern | Audio Cue |
| :--- | :--- | :--- | :--- |
| **1. Proof-First** | Show the finished result / jaw-dropping UI transformation at `t=0.0s` | `"Built in 90 seconds."` / `"تم التصميم في ٩٠ ثانية"` | Low impact boom + sub drop |
| **2. Pattern Interrupt** | High-velocity kinetic shape flood, whip-pan, or unexpected color inversion | `"Stop using spreadsheets for..."` | Filtered riser → sharp hit |
| **3. Direct Callout** | Clean bold typography directly naming the ICP inside safe center | `"Agency owners:"` / `"لأصحاب المتاجر الإلكترونية:"` | Crisp pop / click |
| **4. Split Contrast** | Red/desaturated "old way" vs. crisp brand-colored "new way" | `"Before vs. After"` | Whoosh wipe |
| **5. Curiosity Gap** | Blurred/masked reveal or zoomed-in mystery UI about to complete | `"The 1 setting cutting ad spend in half"` | Subtle riser |
| **6. Text-Behind-Subject** | SAM 2 (`object-separation`) puts giant kinetic headline *behind* speaker/product | 2–3 huge display words | Punchy beat hit |

### Hook Quality Scoring Rubric (Score ≥ 4/5 Before Rendering)
- [ ] **Frame 0 Readable on Mute?** If muted in a feed, does the viewer instantly grasp the topic at `t=0.5s`?
- [ ] **≤ 7 Words on Hook Screen?** Short, punchy display copy — never a full paragraph.
- [ ] **Motion Already Happening at `t=0.0s`?** Never start on a static blank frame or slow 1.5s fade-in from black.
- [ ] **Inside Platform Safe Zone?** Zero overlap with top camera bar or bottom captions.
- [ ] **100% Honest?** Zero fabricated metrics, fake star ratings, fake countdowns, or unverified claims.

---

## 4. CTA & Conversion Discipline

- **One Action Only:** Never ask viewers to "like, comment, follow, visit our site, AND download the app." Pick ONE primary CTA.
- **Hold the End Card 2.0–2.5s:** Viewers need ≥ 2 full seconds to read a brand name + URL/offer without squinting.
- **No Unsupplied Offers:** Never invent `"Free"`, `"50% OFF"`, or `"Limited Time"` unless explicitly stated in the Owner's brief or live website. If no offer is given, end cleanly on **Brand Name + Tagline + URL**.
