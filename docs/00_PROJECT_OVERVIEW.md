# 00 — Project Overview

## What this is
A final-year project that takes a senior's fabric-measurement automation
system and extends it into a customer-facing AR fitting platform. The
senior's project measured fabric/body using MediaPipe pose detection with
Flask + a basic web UI, achieving ~80% pose detection accuracy and ±2cm
measurement deviation, but had no AR, no deep learning, no cloud database,
and was warehouse/operator-focused rather than customer-focused.

## Problem statement
Garment retailers need a way for customers to see how a garment will fit
them *before* buying, without requiring special hardware (depth cameras,
scanners) or app installs. This project builds that using only a standard
webcam and free/open-source software.

## Goals (what "done" looks like)
- 3D body pose reconstruction from a single 2D camera (no senior project had this)
- Working AR garment try-on in-browser (2D overlay minimum, 3D stretch goal)
- A fabric-type classifier trained via transfer learning, CPU-inference
- A size recommendation engine combining rule-based + ML approaches
- Persistent user profiles with measurement history (cloud DB)
- A measured, honestly-reported accuracy benchmark comparable to the
  senior's ±2cm / 80% figures — not an invented number

## Hard constraints
- **No paid APIs or SaaS** beyond free tiers (MongoDB Atlas free tier, etc.)
- **No extra hardware** — must run on a standard laptop webcam
- **CPU-only** for all ML inference (no GPU assumption)
- Timeline: ~4 months (see `03_PHASES.md` for the month-by-month breakdown)

## Explicitly out of scope (do not build these — prevents scope creep)
- Real cloth physics simulation (draping, gravity, wind) — note as future work
- Native mobile app — web-based AR only
- Payment / checkout flow
- Multi-camera or depth-sensor support
- Real-time collaborative fitting (multiple users in one session)

## Relationship to the senior's project
Full limitation-by-limitation comparison lives in `03_PHASES.md` §"Contribution
Table". Read that before starting Phase 1 so every module you build has a
clear, stated reason for existing (i.e., which senior-project gap it closes).

## Source of truth
This `/docs` folder is the single source of truth for scope and structure.
If code and docs disagree, docs win — update the doc first, then the code,
never the other way around silently.
