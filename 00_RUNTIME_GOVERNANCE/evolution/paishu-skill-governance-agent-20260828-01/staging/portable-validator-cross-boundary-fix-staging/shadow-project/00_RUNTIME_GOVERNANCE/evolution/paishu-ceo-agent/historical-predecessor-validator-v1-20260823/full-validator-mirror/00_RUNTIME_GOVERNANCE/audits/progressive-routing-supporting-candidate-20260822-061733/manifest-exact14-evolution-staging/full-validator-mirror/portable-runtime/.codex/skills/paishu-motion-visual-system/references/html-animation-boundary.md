# HTML Animation Boundary

HTML is the strongest carrier for true dynamic visual effects. Treat animation
as information design, not decoration.

## Good Uses

- Entrance reveals that establish reading order.
- Scroll-linked section progress where the scroll itself is the navigation.
- Hover or focus states that clarify controls.
- Timeline, process, or comparison motion that reduces cognitive load.
- Light ambient movement only when it supports the subject and has a static
  fallback.

## Implementation Choices

- CSS transitions and keyframes: default for simple opacity, transform, and
  state changes.
- WAAPI: use for deterministic script-controlled sequences without a large
  dependency.
- Motion One or GSAP: use only when the project already allows dependencies or
  the effect complexity justifies them.
- Lottie: use only when the source animation file is available and licensed.
- Canvas or Three.js: use for full-bleed kinetic scenes, simulations, or 3D.

## QA Requirements

- Respect `prefers-reduced-motion`.
- Avoid layout shift during animation.
- Keep text readable at every state.
- Do not animate color or opacity in a way that hides essential content.
- Validate asset loading in the target environment, not only in a local browser.
