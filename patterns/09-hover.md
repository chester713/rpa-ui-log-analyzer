# Pattern: Hover

## Action
Hover

## Category
Control

## Objects
UI element

## Variants
- web: Object model manipulation; Input event simulation
- desktop: Input event simulation
- screen: Input event simulation

## Description
The Hover pattern enables a bot to initiate hover-based UI behaviour by positioning the pointer over a target element without executing its primary function. Such interactions produce transient responses, such as tooltips, pop-ups, previews or dynamic menus, revealing information that is not otherwise exposed. Unlike Activate, hovering does not change the state of the application.

Accessibility patterns can identify elements and observe the changes a hover causes, but do not execute the hover itself, and application object models provide no hover operation, as they do not represent the pointer. Input event simulation is therefore the only method in the desktop and screen environments.

## Applicability
- The required data or controls are not present in the static interface and cannot be reached through direct interactions such as click or input
- The target element provides hover-enabled behaviour
- The bot can interact with the elements the hover reveals

## Operation
After locating the target element, the bot performs the hover, by dispatching a mouseover event through the DOM or by simulating pointer movement, and waits for the corresponding UI change.

## Example
In a dashboard, order categories are drawn as squares sized by volume, and the exact number of orders appears only in a tooltip when the pointer rests on a square. The bot hovers over each square to read it.
