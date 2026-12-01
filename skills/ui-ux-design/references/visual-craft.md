# Visual craft and evaluation

Read when creating a new interface or design system, when an interface looks generic or unpolished, or before signing off visual work.

## Identity before components

Derive the visual direction from the product, its audience and any existing brand: tone (calm, technical, playful), density (data-heavy or spacious) and one distinctive element (a typeface pairing, an accent color, a shape language or an illustration style). Write it in one sentence and apply it consistently. If a design system exists, extend it instead of inventing a parallel one.

## Avoid the generic AI look

These signal an interface assembled without decisions:
- identical rounded cards in a uniform grid for unlike content;
- purple-to-blue gradients, glassmorphism and glow used as decoration;
- every heading the same weight, and centered text everywhere;
- emoji or generic icons standing in for meaning;
- filler copy ("Unlock the power of…") and placeholder statistics;
- shadows and borders on everything, so nothing stands out.

Replace each with a decision tied to the content: vary layout by content type, use one accent color for the primary action and states, and write specific labels.

## Typography

- Use a type scale with a fixed ratio (for example 1.2 or 1.25) and limit it to 4–6 sizes across the product.
- Distinguish hierarchy with weight and size before color. Keep body text regular weight, with comfortable line length and height.
- Use tabular numerals for tables and figures that are compared. Align numbers right.

## Composition and spacing

- Use a spacing scale (for example multiples of 4 or 8) and a grid. Related items sit closer than unrelated ones (proximity carries the grouping).
- Use one focal point per view. Place the primary action where the eye ends the main task.
- Use whitespace to separate groups instead of lines and boxes.

## Design systems

Define tokens (color roles, type scale, spacing, radius, elevation, motion) before components. Components cover all states and variants, and document when to use each. Use semantic color roles (surface, text, primary, danger, success), not raw hues, so dark mode and themes work.

## Interaction and microinteractions

- Every action gets immediate feedback: pressed state, progress for anything over about 300 ms, and a result message.
- Microinteractions confirm cause and effect (an item moving to its new place, a field validating on blur). They never delay the task.
- Destructive actions use confirmation or undo. Prefer undo.

## States

| State | Must show |
|---|---|
| Loading | A skeleton or progress near the content; layout does not jump |
| Empty | Why it is empty and the next action |
| Error | What happened, in plain words, how to recover, and input kept |
| Partial / offline | What is missing and what still works |
| No permission | Who can grant access |

## Visual evaluation of the implementation

Render the real implementation and check, at narrow and wide widths and in light and dark themes when supported:
1. Squint test: is the primary action and the main content obvious?
2. Alignment and spacing follow the scale; no stray values.
3. Text: no overflow, truncation without tooltip, or orphaned single words in headings.
4. Every state from the table renders correctly with realistic long and short data.
5. Keyboard path and focus are visible; contrast meets the targets.
6. Compare with the intended direction sentence; remove anything that does not serve it.

Report what was checked, how (screenshot, preview, device) and what could not be checked.
