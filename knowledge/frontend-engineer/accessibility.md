# Accessibility

Notes from MDN and the W3C WCAG 2.2 Understanding documents, read 2026-11-30.

## Semantic HTML

From MDN "HTML: A good basis for accessibility":

- "Use semantic HTML, aka 'The right element for the right job', because the browser provides so many built-in accessibility hooks."
- "You should use appropriate sectioning elements to structure your webpages, for example navigation (`<nav>`), footer (`<footer>`), and repeating content units (`<article>`)."
- On buttons: HTML `<button>`s "have built-in keyboard accessibility - users can navigate between buttons using the `Tab` key and activate their selection using `Space`, `Return` or `Enter`."
- On clickable `<div>`s: "using such code is not advised - you immediately lose the native keyboard accessibility you would have had if you'd just used `<button>` elements".

Page skeleton for PixelPulse:

```html
<header>...</header>
<main>
  <h1>PixelPulse</h1>
  <section aria-labelledby="overview-heading">
    <h2 id="overview-heading">Overview</h2>
  </section>
  <section aria-labelledby="analyze-heading">
    <h2 id="analyze-heading">Analyze your own review</h2>
  </section>
</main>
<footer>...</footer>
```

One `<h1>`. Headings go in order (h1, h2, h3) with no skipped levels. Each review card is an `<article>`.

## Labels

MDN example:

```html
<div>
  <label for="name">Fill in your name:</label>
  <input type="text" id="name" name="name" />
</div>
```

- Every input needs a `<label>` whose `for` matches the input `id`. A placeholder is not a label.
- "Make sure your labels make sense out of context, read on their own, as well as in the context of the paragraph they are in." The same goes for link text and button text: "Analyze review", not "Go".

## Images and tables

- `alt`: "should always provide a direct representation of the image and what it conveys visually... brief and concise".
- "Table headers are defined using `<th>` elements - you can also specify if they are headers for rows or columns using the `scope` attribute."
- A `<caption>` gives a screen reader user a quick summary of the table. A data table under each chart is a good text alternative for the chart.

## aria-live for async results

From MDN "ARIA live regions":

- "ARIA live regions provide a way to programmatically expose dynamic content changes in a way that can be announced by assistive technologies."
- Values: `polite` - "The screen reader will speak changes whenever the user is idle." `assertive` - for "time-sensitive/critical notifications"; it "will interrupt any announcement a screen reader is currently making." `off` - changes are announced only when focus is on or inside the element.
- The setup rule: "Establish the live region before updating its content. Start with an empty live region, then allow time for it to be exposed to assistive technologies before updating its content."
- Roles `status`, `alert`, and `log` are live regions by default. MDN's compatibility notes suggest adding a matching `aria-live` as well (`polite` for `status`).
- `aria-atomic`: "whether or not the screen reader should always present the live region as a whole, even if only part of the region changes." Default `false`.

For the "Analyze your own review" box:

```html
<label for="review-input">Your review</label>
<textarea id="review-input" rows="5"></textarea>
<button type="button" id="analyze-btn">Analyze review</button>

<p id="analyze-status" role="status" aria-live="polite"></p>
<div id="analyze-result" aria-live="polite" aria-atomic="true"></div>
```

- Both regions are in the HTML from the start, and empty.
- Status text sequence: "Loading Python. This can take a few seconds the first time." then "Analyzing." then an empty string.
- Use `polite`. Nothing here is urgent. An error message can go in the same status region.
- Put `aria-busy="true"` on the result container while work is in progress, and remove it after. (`aria-busy` is not described on the MDN page we read. It is a standard ARIA attribute.)
- Disable the button while a run is in progress, so a second click cannot start a second run.

## Color contrast

WCAG 2.2 Success Criterion 1.4.3 Contrast (Minimum), Level AA:

"The visual presentation of text and images of text has a contrast ratio of at least 4.5:1, except for the following:"

- "Large Text: Large-scale text and images of large-scale text have a contrast ratio of at least 3:1"
- Incidental text (inactive components, pure decoration) and logotypes have no requirement.

Large-scale means "at least 18 point or 14 point bold". In CSS: "`14pt` and `18pt` are equivalent to approximately `18.5px` and `24px`."

No rounding: "4.499:1 would not meet the 4.5:1 threshold".

Success Criterion 1.4.11 Non-text Contrast (Level AA): user interface components and the parts of graphics needed to understand the content need "a contrast ratio of at least 3:1 against adjacent color(s)". This covers input borders, focus rings, and chart bars.

Success Criterion 1.4.1 Use of Color (Level A): "Color is not used as the only visual means of conveying information, indicating an action, prompting a response, or distinguishing a visual element." Sentiment must be shown with a word or icon as well as a color ("Positive", "Negative").

Check both the light theme and the dark theme.

## prefers-reduced-motion

MDN: the media feature "is used to detect if a user has enabled a setting on their device to minimize the amount of non-essential motion."

- `no-preference`: no preference set.
- `reduce`: the user asked for reduced motion.

```css
@media (prefers-reduced-motion: reduce) {
  * {
    animation: none !important;
    transition: none !important;
  }
}
```

MDN's own example swaps a strong animation for a calmer one inside the same media query. The blanket rule above is our simpler version. Bar-grow animations and smooth scrolling must stop under `reduce`.

## Quick checklist

1. Every control is reachable and usable with the keyboard, and has a visible focus style.
2. Every input has a `<label>`.
3. Async results and errors are announced through a live region that existed before the update.
4. Text contrast is 4.5:1 or better (3:1 for large text). Chart shapes and control borders are 3:1 or better.
5. No information is carried by color alone.
6. Motion is off under `prefers-reduced-motion: reduce`.
7. `<html lang="en">` and a real `<title>`.

## Sources

- https://developer.mozilla.org/en-US/docs/Learn_web_development/Core/Accessibility/HTML
- https://developer.mozilla.org/en-US/docs/Web/Accessibility/ARIA/Guides/Live_regions
- https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/At-rules/@media/prefers-reduced-motion
- https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html
- https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html
- https://www.w3.org/WAI/WCAG22/Understanding/use-of-color.html
