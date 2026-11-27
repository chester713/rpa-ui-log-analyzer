# Pattern: Focus

## Action
Focus

## Category
Control

## Objects
UI element

## Variants
- web: Object model manipulation; Accessibility tree manipulation; Input event simulation
- desktop: Object model manipulation; Accessibility tree manipulation; Input event simulation
- screen: Input event simulation

## Description
The Focus pattern enables a bot to set the input focus on a UI element, such as a text field, usually to prepare it for subsequent data entry or deletion. Unlike Activate, which triggers an element's behaviour and may change the application state, Focus assigns input focus without invoking any behaviour. Focus is mainly required before input through simulated keystrokes, as object model and accessibility methods act on the element directly. In an application object model, focus is set through the object's select or set-focus operation (e.g. selecting a cell in Excel); although some object models name it "Activate", it is a Focus, as it invokes no behaviour.

## Applicability
- The bot needs the designated element focused to enable subsequent data entry or deletion
- The element is not focused automatically

## Operation
The bot identifies the target element and assigns input focus to it: through the object model (e.g. element.focus() in a web page, Range.Select in Excel), through the accessibility tree (e.g. SetFocus), or through simulated input (a mouse click or Tab keystrokes).

## Example
A bot enters a customer name into a text field of a web form. As the field is not focused automatically, the bot first sets the focus on it through the DOM.
