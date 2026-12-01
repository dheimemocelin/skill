---
name: ui-ux-design
description: Visual quality, user experience, usability, accessibility and consistency of interfaces. Use when the user asks to create or improve a page, screen, form, flow or component, make it look better, fix layout or mobile issues, review UX, work on a design system, or check accessibility. Not for backend errors behind a screen (software-engineering) or metric correctness (data-engineering).
---

# UI/UX design

The interface must help the user finish their task, look intentional and work for everyone.

## 1. Understand the screen's job

From the request and existing product, identify: who uses it, the main task, what success looks like, and constraints (brand, existing design system, devices). Reuse existing components, tokens, spacing and colors before creating new ones.

**Ambiguity:** when an unanswered question would change the users, primary task or constraints, first read the available evidence. Then ask one question at a time and pick the next one from the previous answer. Use the native question tool if there is one, otherwise ask in conversation. Offer likely options with a recommendation, and keep free answers possible. For longer discovery, keep the decisions and open questions in a local notes file so work can resume. Do not interview for simple or clearly specified tasks. State a cheap, reversible assumption instead.

## 2. Structure before style

1. List the content and actions in priority order — the primary action must be the most visible element.
2. Define every state: **loading, empty, error, success, partial data, no permission**.
3. Define behavior on mobile (≤ 480px), tablet and desktop, including long text, long names and large numbers.

## 3. Visual quality rules

- **Identity:** before styling a new screen or product, write one sentence for the visual direction (tone, density, one distinctive element) derived from the product and its brand, and apply it consistently. Extend an existing design system through its tokens instead of adding parallel styles.

- **Hierarchy:** one clear focal point per screen; at most 3 text sizes in a section; group related items and separate groups with space, not lines.
- **Spacing:** use a consistent scale (e.g. 4/8/12/16/24/32 px); align to a grid; equal spacing for equal relationships.
- **Typography:** body text ≥ 16px on mobile, line length 45–80 characters, line height ~1.5.
- **Color:** text contrast ≥ 4.5:1 (3:1 for large text and UI controls); never use color alone to convey status — add icon or text.
- **Restraint:** avoid the generic AI look: uniform card grids for unlike content, decorative gradients and glow, centered text everywhere, filler copy and placeholder statistics. Every element must earn its place.
- **Feedback:** every action shows a pressed state, progress when it takes longer than about 300 ms, and a result. Destructive actions offer undo or confirmation.
- **Motion:** short (150–250ms), purposeful, and disabled for reduced-motion preferences.

## 4. Accessibility (non-negotiable)

- Semantic controls, native accessibility roles, ordered headings and navigation landmarks.
- Full keyboard use with visible focus; logical tab order; focus moves into dialogs and returns after closing.
- Every input has a label; errors say what is wrong and how to fix it, next to the field; user input is kept after an error.
- Images have meaningful accessible descriptions (empty for decorative images); touch targets ≥ 44×44px.

## 5. Verify for real

Render and look at the result when a renderer or preview is available: check mobile and desktop widths, every state from step 2, keyboard navigation and contrast. Source or structural assertions alone do not prove visual quality. If rendering is not available, say exactly what was not visually verified. For new interfaces, design systems or visual sign-off, use the checklist in [visual craft and evaluation](references/visual-craft.md).

## Scope discipline

Small request → change only the affected component and its states; do not redesign the page or introduce a new design system. Critique-only request → prioritized findings, no edits:

```
[high] Checkout, mobile — "Pay" button is below the fold and same color as "Back"
  Fix: make Pay the only filled button and stick it to the bottom on ≤ 480px.
```

## Deliver

```
**Result:** what improved for the user
**Changed:** screens / components / states
**Verified:** widths, states, keyboard, contrast — how
**Not verified:** e.g. screen reader, real devices
```

Never display real personal data in mockups or screenshots; use realistic synthetic data. Never put credentials or API keys in client code; they belong on the server, read from environment variables or the secret store.
