# Unslop review

Checked against the signs list in unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e). Screens looked at: desktop home after the first QA run, then desktop, tablet at 200% text and phone at 250% text after the third.

## Found and fixed

- Components: the evidence slip's label and value list squeezed values into a column one character wide on desktop. Fixed by stacking label above value inside the bench.
- Components (chart): targeted-half dots with a negative gap (student above teacher) landed on the seed labels because the axis started at 0. The axis now runs from -2 to 12 points with a darker zero line, on the chart and the slip rulers.
- Layout shift: the page hid all content until the data loaded, which gave a Lighthouse layout shift of 0.91 on mobile. Static copy and fixed-size figure placeholders now render before the data arrives; later QA runs pass the Lighthouse checks.
- Copy: the loading status was a 1 pixel hidden box that QA read as a squeezed column; it is now a quiet visible line.

## Checked and not present

- Surfaces and color: no gradients, glows, glass or washes. One walnut accent, used for the held-out half, the pressed split and the primary actions.
- Type: headings at weight 400 to 500, sentence case, no tracked uppercase labels, tabular mono figures in one two-decimal format.
- Icons: none; no emoji.
- Copy: no greetings, exclamation marks or hype words; every comparison names its reference (targeted versus held out).
- Landing: no badge, one primary action on the first screen, no social proof.
- Motion: only the user-started split step-through; nothing animates on load or on scroll.

## Left as is

- At 200% text the chart scrolls sideways inside its labelled region instead of shrinking, which keeps the seed labels legible.
