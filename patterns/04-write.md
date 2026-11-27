# Pattern: Write

## Action
Write

## Category
Modification

## Objects
UI element

## Variants
- web: Object model manipulation; Accessibility tree manipulation; Input event simulation
- desktop: Object model manipulation; Accessibility tree manipulation; Input event simulation
- screen: Input event simulation

## Description
The Write pattern enables a bot to input or update data in a UI element, including its properties or attributes, such as entering text into a field or a value into a cell. It addresses data entry, one of the most frequent requirements in RPA, regardless of how the target application exposes its interface.

## Applicability
- A writable UI element exists
- The element is successfully identified and focused for input
- At least one input method is feasible

## Operation
After locating the target element, the bot assigns the value directly through object model or accessibility tree manipulation when the structure is accessible, or simulates keystrokes when it is not. When input is completed, the bot removes the focus from the element to register the updated input.

## Example
A bot enters product data into an ERP system. It extracts the product name from a procurement file, locates the product name field in the ERP system, and assigns the value through the UI Automation ValuePattern.SetValue("G.Skill Trident Z5 64GB DDR5").
