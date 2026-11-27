# Pattern: Observe

## Action
Observe

## Category
Extraction

## Objects
UI element

## Variants
- web: Object model parsing; Accessibility tree parsing; Visual recognition
- desktop: Object model parsing; Accessibility tree parsing; Visual recognition
- screen: Visual recognition

## Description
The Observe pattern enables a bot to continuously monitor a target object for specific events or changes of state over time. Unlike the Read pattern, which extracts a value once, Observe monitors the target through repeated checks or event-driven mechanisms, so that subsequent actions proceed only after the required state transition occurs.

## Applicability
- The target object is successfully identified
- The automation environment allows reading data through the object model, the accessibility framework or screen-scraping services
- For visual recognition, the target is unobstructed and rendered visibly on the screen
- Continuous monitoring or event-driven observation is feasible without interfering with other UI interactions

## Operation
Once the target is identified, typically through the Find or Read patterns, the bot monitors it for changes: proactively, by querying its attribute, property or state at a defined interval (polling), or passively, through an event listener responding to a specific UI change.

## Example
A bot monitors the status of orders in an online ordering system and sends an email notification when the status becomes "Shipped". It uses object model parsing of the page's DOM to poll the "Order status" element every 24 hours.
