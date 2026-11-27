# Pattern: Activate

## Action
Activate

## Category
Control

## Objects
UI element

## Variants
- web: Object model manipulation; Accessibility tree manipulation; Input event simulation
- desktop: Object model manipulation; Accessibility tree manipulation; Input event simulation
- screen: Input event simulation

## Description
The Activate pattern enables a bot to trigger a UI element's primary action, such as clicking a button, selecting a menu item, following a link or confirming an operation. Rather than modifying content, it operationalises control execution within the user interface; many workflows progress through such user-triggered controls.

## Applicability
- The target element is an actionable control (e.g. a button, hyperlink, menu item or checkbox)
- The element is successfully identified
- The automation environment allows interaction through exposed interface structures or input simulation

## Operation
After locating the target element, the bot invokes its activation behaviour. Through the object model, it triggers DOM events (e.g. click() or dispatched mouse events) by script. Through the accessibility tree, it invokes control patterns such as InvokePattern.Invoke(), without relying on visual rendering. When neither is available, it simulates mouse clicks or keyboard events at the element's screen location.

## Example
A bot processes purchase orders in an ERP system. After locating the "Approve" button through the UI Automation tree, it invokes InvokePattern.Invoke(), and the application advances to the next processing state.
