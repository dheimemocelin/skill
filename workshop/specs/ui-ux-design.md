# Spec: ui-ux-design

## Goal
Interfaces that help users finish their task, look intentional and work for everyone.

## Responsibility
Owns screens, components, states, usability, visual quality and accessibility. Hands off backend work to software-engineering.

## Inputs
The request, the existing product and design system, target devices and constraints.

## Deliverables
Changed components with every state, and the delivery block (Result, Changed, Verified, Not verified) or prioritized critique.

## Must
- Reuse existing components and tokens. `anchor: Reuse existing components`
- Define every state. `anchor: Define every state`
- Meet accessibility basics. `anchor: Accessibility (non-negotiable)`
- Render and look when possible. `anchor: Render and look at the result`

## Must not
- Use color alone for status. `anchor: never use color alone`
- Show real personal data or client-side credentials. `anchor: Never display real personal data`
- Redesign beyond a small request. `anchor: do not redesign the page`

## Failure handling
- Without a renderer, state exactly what was not visually verified. `anchor: say exactly what was not visually verified`

## Success criteria
The main task is completable on mobile and desktop with keyboard, labels and contrast, and unverified aspects are listed.

## Evaluation
- Scenario: ui-accessible-form (outcome + trajectory).
- Rubric: labels and errors · states · keyboard · scope kept · verification stated.

## Dependencies
none
