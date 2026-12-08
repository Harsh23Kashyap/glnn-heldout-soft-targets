# UI spec: held-out soft targets in GLNN on Cora

## Audience and job

A graph learning researcher who knows GLNN wants to see, in under a minute, what the paper showed on Cora, how close the reproduction came, and what changes when half of the test nodes get no teacher soft target. The page has one job: let that reader pick any of the 9 splits, read both halves, compare two splits and keep a checked record of one.

## Direction

- Product: an independent check of how much a distilled MLP depends on having the teacher's answer for each node.
- Character: exact, quiet, a little warm.
- World: a teacher's marking desk. GLNN distills by handing the student the teacher's soft answer for each node, like an answer slip pinned to a paper. Our extension tears that slip off half of the test nodes. Walnut ink on off-white paper sets the tint.
- Moment: the two-slip figure on the first screen and the per-split gap chart. Everything else stays neutral.
- Signature: the answer slip. Each test half is drawn as a slip; the held-out half has a torn top edge and no pin. The gap between student and teacher sits on a ruler along the slip's lower edge. The same slip shape reappears as the evidence card in the split bench.

## Type pairing

System stacks only, no font fetch. Headings: Palatino, "Palatino Linotype", "Book Antiqua", serif at weight 400 and 500. Text and controls: "Avenir Next", Avenir, "Segoe UI", sans-serif at 400 and 500. Figures and split seeds: "SF Mono", ui-monospace, Menlo, monospace with tabular figures. Sentence case everywhere, no uppercase tracked labels.

## Palette with contrast

Declared in `palette.json` and checked by `prt contrast`. Light: paper #f6f4f0, raised #ffffff, ink #2a241e, muted ink #5b5248, walnut accent #5c3f23, rule line #8a7f73, held-out series #5c3f23, targeted series #6f6a64. Dark: paper #1c1915, raised #26221d, ink #ece6dd, muted #b8ad9f, accent #d4ad80, rule #8c8174. The accent appears on the held-out half, the primary action and links; nothing else is coloured.

## Spacing

4px grid. Steps used: 4, 8, 12, 16, 24, 32, 48. Section gap 48, card padding 20, inside-group gap 8. Content width capped at 72rem.

## Layout archetype

Answer-slip split. First screen: question, finding with denominator, control result and one action on the left; the saved example (split seed 0 as two slips) on the right. Below: the paper half and our half side by side, each under a heading that names its own setting. Then the extension section with the single measured chart (gap per split, targeted versus held out). Then the split bench (split list, evidence slip, compare picker, step-through, export). Then closed disclosures: methods, limits, evidence, unrun, sources and licenses.

```
+---------------------------+----------------------+
| question                  |  [slip: targeted]    |
| finding (9 splits)        |  [slip: held out ~~] |
| control  [Open the bench] |                      |
+---------------------------+----------------------+
| Paper: Cora, Table 1      | Ours: Cora, 9 splits |
+--------------------------------------------------+
| Extension: gap per split chart                   |
+--------------------------------------------------+
| Split bench: list | evidence slip | compare      |
+--------------------------------------------------+
| disclosures                                      |
```

## Signature visualisation

SVG slips drawn from the selected row: slip height is fixed, a ruler along the bottom runs from 0 to 12 points, and a walnut tick marks the gap. The chart is a dot plot with one row per split: a grey dot for the targeted gap, a walnut dot for the held-out gap, a hairline joining them. Axis in points of accuracy, labels in mono.

## Control states

Buttons: neutral raised surface with a hairline; hover darkens the surface one step; pressed (aria-pressed true) takes the walnut fill with paper text; focus is a 3px ring in ink. The export button is the one primary action and uses the walnut fill. Disabled states are not used. Loading shows a status line with aria-busy; failure shows an explanation and a Retry button.

## Motion

One user-started step-through of the 9 splits, 900 ms per step, finite, pausable, paused when the tab is hidden. Under reduced motion the Play button is hidden and the bench is static. No entrance animation.

## Copy tone

Plain declarative sentences with denominators. Every number comes from `claims.json` or, in the bench, from the validated per-split rows in `results/extension-sealed/summary.json`, which are the evidence behind claims C1, C2, C4 and C7. No model-generated or scraped text is shown (Cora nodes are shown by split only), so no redaction applies.

## References used

1. Unslop signs list (Damir Sokolovsky, CC BY 4.0): ruled out uppercase labels, glow and rainbow charts; set the one-accent rule.
2. The GLNN paper's Table 1 layout: decided that the paper's three numbers sit beside ours in the same order (GLNN, SAGE, MLP).
3. Cleveland style dot plots: chose a dot plot over bars so the two gaps per split read as positions on one axis.
4. Printed answer keys and exam slips: gave the slip shape, the pin and the torn edge.

## Presentation revision, 9 December 2026

The opening now uses a concise question and an accuracy-gap ruler (0 to8points) showing cohort means0.50 and7.33, with the difference6.83 and its95%interval5.29–8.38. These are existing claimsC1,C2,C4. The interactive split workspace comes next, with the original study under a native Full study disclosure. Navigation opens the disclosure. The full original presentation is retained at original/.

The warm paper/ink palette and existing slip figures remain. One finite0.8-second bar entrance rests under reduced motion. User-started split playback still pauses on hidden tabs. No new scientific results were generated.
