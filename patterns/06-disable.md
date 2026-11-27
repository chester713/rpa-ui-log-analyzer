# Pattern: Disable

## Action
Disable

## Category
Modification

## Objects
UI element, UI group

## Variants
- web: Object model manipulation; Accessibility tree manipulation; Input event simulation
- desktop: Object model manipulation; Accessibility tree manipulation; Input event simulation
- screen: Input event simulation

## Description
The Disable pattern enables a bot to modify a UI element's availability or visibility without altering its data content or removing it from the UI hierarchy. Typical uses are suppressing pop-ups, overlays, modal dialogues or dynamically displayed components that block interaction with underlying elements, where removing them is undesirable because they may be needed later.

## Applicability
- A UI element interferes with the intended interaction or blocks access to other required elements
- Structural removal is unavailable or undesirable, and making the element non-interfering is sufficient
- The element can be suppressed, deactivated or dismissed through the available interface

## Operation
Once the target is identified, the bot puts it into a non-interfering state without removing it. In a web page, it may change the element's style (e.g. visibility: hidden). In a desktop application, it may invoke the interface's own controls through accessibility-level operations, such as InvokePattern.Invoke() on a dialog's button. On the screen, it visually identifies the interfering element, locates its dismiss control and sends a simulated mouse click.

## Example
A website shows an overlay that blocks all interaction until a promotion is acknowledged. The bot identifies the overlay in the DOM and suppresses it with overlay.style.visibility = "hidden".
