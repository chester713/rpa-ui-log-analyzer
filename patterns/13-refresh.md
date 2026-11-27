# Pattern: Refresh

## Action
Refresh

## Category
Control

## Objects
UI group, Application

## Variants
- web: Object model manipulation; Accessibility tree manipulation; Input event simulation
- desktop: Object model manipulation; Accessibility tree manipulation; Input event simulation
- screen: Input event simulation

## Description
The Refresh pattern enables a bot to reload the content of a UI group or application, such as a page or view, to reflect the latest data. Data shown on an interface may become outdated through asynchronous updates or background processing, so the bot re-synchronises the interface before acting on it. In a desktop application, the object model supports Refresh where the application reloads its content from the source (e.g. refreshing external data connections in Excel); recalculation is not a Refresh, as it recomputes rather than reloads content.

## Applicability
- The displayed state may not reflect the latest state of the underlying system or data source
- An up-to-date state is required before subsequent interaction or decision-making
- The interface provides a refresh, reload or update mechanism

## Operation
The bot refreshes the container of the target: through the object model (e.g. location.reload() in a web page), through accessibility-level control patterns that support refreshing, or through simulated mouse clicks or keystrokes on the refresh control.

## Example
A bot monitors the status of customer orders in a web-based system and periodically reloads the page with location.reload(), so that it reads the latest information.
