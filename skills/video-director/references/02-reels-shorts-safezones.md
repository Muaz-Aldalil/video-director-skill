# 02 — Reels, TikTok, Shorts & Multi-Aspect Safe Zones

> Load this playbook for EVERY vertical (`9:16`), feed (`4:5`), square (`1:1`), or multi-platform commercial export so platform UI overlays never hide headlines, logos, subtitles, or CTAs.

---

## 1. Exact Pixel Safe-Zone Coordinates

All coordinates are measured from top-left `(0, 0)` on standard production canvases (`video_director.py specs` emits these exact values plus an SVG QA overlay):

| Platform / Target | Canvas (`W × H`) | Aspect | Keep Clear Margins (`Top / Bottom / Left / Right`) | Safe Content Box (`x`, `y`, `width × height`) | FPS & Max Length |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Instagram Reels** | `1080 × 1920` | `9:16` | `T: 220 / B: 420 / L: 60 / R: 150` | `x: 60..930`, `y: 220..1500` (`870 × 1280`) | `30` or `60` fps · ads ≤ 90s (sweet spot 15–30s) |
| **TikTok** | `1080 × 1920` | `9:16` | `T: 200 / B: 460 / L: 60 / R: 160` | `x: 60..920`, `y: 200..1460` (`860 × 1260`) | `30` or `60` fps · sweet spot 12–30s |
| **YouTube Shorts** | `1080 × 1920` | `9:16` | `T: 200 / B: 380 / L: 60 / R: 160` | `x: 60..920`, `y: 200..1540` (`860 × 1340`) | `30` or `60` fps · ≤ 60s (or 3 min) |
| **Universal 9:16 Master** *(publish everywhere safely)* | `1080 × 1920` | `9:16` | **`T: 250 / B: 480 / L: 60 / R: 160`** | **`x: 60..920`, `y: 250..1440` (`860 × 1190`)** | `30` fps · safest cross-post target |
| **Meta Feed Vertical** *(max mobile feed real estate)* | `1080 × 1350` | `4:5` | `T: 90 / B: 110 / L: 72 / R: 72` | `x: 72..1008`, `y: 90..1240` (`936 × 1150`) | `30` fps · best CTR for Facebook/IG Feed |
| **Square Carousel / LinkedIn** | `1080 × 1080` | `1:1` | `T: 80 / B: 100 / L: 80 / R: 80` | `x: 80..1000`, `y: 80..980` (`920 × 900`) | `30` fps |
| **YouTube / Web Hero** | `1920 × 1080` | `16:9` | `T: 72 / B: 120 / L: 96 / R: 96` | `x: 96..1824`, `y: 72..960` (`1728 × 888`) | `30` or `60` fps |

### What Lives in the 9:16 Danger Zones (Why Text Fails There)
- **Top `0–250px`:** Phone status bar, camera icon, "Following / For You" tabs, Search icon, Sponsored pill.
- **Right `920–1080px` (bottom half):** Profile avatar, Like, Comment, Bookmark, Share, Audio disc stack.
- **Bottom `1440–1920px`:** Username, expanding caption lines, Audio ticker, "Shop Now / Learn More" paid-ad CTA banner, navigation bar.
- **Rule:** Backgrounds, video footage, and subtle decorative elements SHOULD bleed full-bleed (`1080 × 1920`), while **ALL text, logos, captions, UI cards, prices, and CTAs MUST stay strictly inside the Safe Box**.

---

## 2. Retention Pacing & Beat Cadence (Surviving the Swipe)

Short-form algorithms optimize for **3-Second Hold Rate**, **Average Percentage Viewed (APV)**, and **Rewatches/Loops**.

- **The 1.5–2.5 Second Visual Reset Rule:** Never hold a static frame longer than `2.5s` in a Reel/TikTok/Short. Every `1.5–2.5s` introduce ONE deliberate state change:
  - Camera punch-in (`scale 1.0 → 1.08` on emphasis word)
  - Object-carried scene transition (wipe, flood, zoom-through)
  - Kinetic B-roll cutaway or floating UI card pop (`motion-broll`)
  - Typography layout flip or highlighted stat reveal
- **Optimal Commercial Lengths by Goal:**
  - **Hype Teaser / Retargeting Sting:** `12–15s` (8 bars @ 128 BPM)
  - **Performance Reel / TikTok Ad:** `15–30s` (hook 0–3s, proof/demo 3–24s, CTA 24–28s)
  - **SaaS Explainer / Walkthrough:** `45–60s` (`16:9` hero or `9:16` vertical demo)
- **Seamless Loop Engineering (Free Rewatch Boost):**
  - End the final spoken line or kinetic phrase mid-thought so it resolves grammatically into `t=0.0s`:
    - *End (`t=14.0s`):* `"...and that's the exact reason why—"` → *Loop (`t=0.0s`):* `"—90% of landing pages lose half their traffic."`
  - Visually match the final frame's hero object/color to frame `0` (zero fade-to-black gap at the loop seam).

---

## 3. Word-Level Kinetic Captions (Mute-First Readability)

Up to 60–75% of mobile ad impressions start muted. Captions are **not an afterthought** — they are a primary visual layer.

- **Chunk Size:** **2 to 4 words per line** (max 1–2 lines on screen). Never dump subtitle paragraphs.
- **Vertical Placement on 9:16:** Center-lower safe zone **`y ≈ 1160px – 1360px`** (clear of speaker's mouth/eyes AND safely above the `1440px` bottom UI danger zone).
- **Font Size & Contrast:** Minimum **`52–68px`** bold sans-serif (or Arabic `Cairo Bold` / `IBM Plex Sans Arabic Bold`) on `1080 × 1920`, with either:
  - Dark translucent pill (`rgba(10, 10, 14, 0.78)`, `padding: 10px 22px`, `border-radius: 14px`), OR
  - Crisp text stroke (`4–6px` ink outline) + tight drop shadow (`0 4px 16px rgba(0,0,0,0.65)`).
- **Active-Word Emphasis:** Highlight the currently spoken word with brand accent color or a subtle spring pop (`scale 1.0 → 1.12`, damping `14`). Use `remotion-captions` (`@remotion/captions` `createTikTokStyleCaptions`) for exact millisecond sync.

---

## 4. Responsive Multi-Aspect Layout Rules (One Composition → 4 Ratios)

When exporting the same commercial to `9:16`, `4:5`, `1:1`, and `16:9`:
- **Never stretch or blindly center-crop text.** Drive layout off `useVideoConfig()` (`width`, `height`, `isPortrait = height > width`).
- **Portrait (`9:16` / `4:5`):** Stack elements vertically (`Headline Top → Hero Product/UI Center → Caption/CTA Lower-Safe`).
- **Landscape (`16:9`):** Use asymmetric split (`45% Copy/Headline Left [or Right in RTL] | 55% Hero UI/Product Opposite Side`).
- **Square (`1:1`):** Compact hero center with tighter margins (`80px`) and 2-line max headlines.

---

## 5. Platform Delivery Technical Specs (Hard Export Defaults)

| Parameter | Production Standard | Why |
| :--- | :--- | :--- |
| **Container** | `.mp4` (`-movflags +faststart`) | Progressive web/mobile playback |
| **Video Codec** | H.264 (`libx264`, High profile, Level 4.1–4.2) | Universal Meta/TikTok/IG/YouTube/iOS/Android decode |
| **Pixel Format** | **`yuv420p`** *(mandatory)* | `yuv444p` renders black screens on iPhone/Safari/IG |
| **Color Space** | Rec.709 SDR (`bt709`) | Prevents washed-out color shifts after platform re-encoding |
| **Bitrate** | `8–12 Mbps` (1080p30) / `12–16 Mbps` (1080p60) or CRF `18–20` | Sharp kinetic typography without compression artifacts |
| **Audio** | AAC-LC, `48 kHz`, Stereo, `192 kbps` | Platform ingest standard |
| **Loudness** | **`-16 LUFS` integrated (±1.5 LU)**, **True Peak `≤ -4 dBFS`** | Crisp mobile speaker volume without AAC limiter distortion |
