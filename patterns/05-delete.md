# Pattern: Delete

## Action
Delete

## Category
Modification

## Objects
UI element, UI group

## Variants
- web: Object model manipulation; Accessibility tree manipulation; Input event simulation
- desktop: Object model manipulation; Accessibility tree manipulation; Input event simulation
- screen: Input event simulation

## Description
The Delete pattern enables a bot to remove data from a UI element, or the UI element itself, from the interface. Unlike the Write pattern, whose purpose is to put data into an element, Delete takes something away: the element (or a UI group, such as a worksheet) or the data it holds, such as the text in a text field. Replacing the content with new data is a Write.

Deleting an element applies only where the interface exposes a structure from which elements can be removed; in the screen environment elements can be identified but not structurally deleted. Deleting content can also be achieved through input event simulation, by sending delete keystrokes to a focused element.

## Applicability
- The target is identifiable in the object model or accessibility tree, or visually on the screen
- The automation environment supports the removal through object model access, accessibility-level operations or simulated keystrokes
- To delete content, the element is editable, such as a text field that is not read-only
- To delete an element itself, the context exposes a structure: not the screen environment

## Operation
- To delete an element, the bot removes it from the DOM (temporarily, at the client side) or the UI hierarchy, so that subsequent actions operate on a clean and predictable interface.
- To delete content, the bot clears the value of the element through object model manipulation, or sets it to empty through accessibility tree manipulation. With input event simulation, the bot first sets the focus on the element, selects the text to be deleted where necessary, and sends delete keystrokes (Delete, Backspace); when the deletion is completed, it removes the focus to register the change.

## Example
In a document management system, a bot removes sensitive personal data. After identifying the target text field through UI Automation tree parsing, it clears the text with ValuePattern.SetValue("").
