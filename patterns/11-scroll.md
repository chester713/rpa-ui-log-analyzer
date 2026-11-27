# Pattern: Scroll

## Action
Scroll

## Category
Control

## Objects
UI group

## Variants
- web: Object model manipulation; Accessibility tree manipulation; Input event simulation
- desktop: Object model manipulation; Accessibility tree manipulation; Input event simulation
- screen: Input event simulation

## Description
The Scroll pattern enables a bot to adjust the viewport of a scrollable container, such as a web page, document or list, to reveal hidden content, so that elements outside the visible region can be interacted with. Scrolling matters most for visual recognition, which only detects what is visible; object model methods can usually reach elements without scrolling, but scrolling is still needed where visibility is required or the interface loads content as it scrolls into view (lazy loading, dynamic rendering, table controls that load rows on scrolling).

## Applicability
- The target element is not currently visible and cannot be interacted with
- The target is located in a scrollable container

## Operation
The bot identifies the scrollable container and the direction to scroll, and scrolls through the object model, accessibility-level control of the container, or simulated input (mouse wheel, keystrokes). After each scroll, it checks whether the target has become visible, and repeats until it is or a stopping condition is met.

## Example
A bot must click a "Submit" button at the bottom of a long web page. As the button is not initially visible, it sends repeated PageDown keystrokes until the button appears in the viewport, then clicks it.
