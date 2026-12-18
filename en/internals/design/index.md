# Visual system and Fluent motion

## Design goals

The built-in `docs` preset keeps md2html's blue identity and code styling while using Fluent interaction principles: acrylic surfaces, subtle borders, soft elevation, clear focus rings, and short continuous easing.

## Surfaces and color

Light mode uses translucent white surfaces; dark mode uses deep blue-gray acrylic. The top bar and sidebar blur content behind them, while the reading canvas stays more opaque for legibility.

## Gradient hover states

Buttons, navigation links, action chips, and cards animate a gradient background position instead of jumping to a new flat color. Hover states never translate upward. State feedback comes from gradient, border, shadow, and slight saturation changes.

## Easing

```css
--fluent-ease: cubic-bezier(.1, .9, .2, 1);
--fluent-fast: 140ms;
--fluent-normal: 200ms;
```

Color and border transitions use the fast duration. Gradient position and layout transitions use the normal duration. Flyouts fade and scale from 98.5% to 100%; the page canvas enters from 99.5% while fading in.

## Focus and motion settings

Keyboard focus uses a 2px primary-color outline. The browser motion setting sets `data-site-motion="off"` and disables all site transitions, animations, and smooth scrolling. `prefers-reduced-motion` provides an independent system-level reduction.

