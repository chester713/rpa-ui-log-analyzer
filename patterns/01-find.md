# Pattern: Find

## Action
Find

## Category
Extraction

## Objects
UI element, UI group, Application

## Variants
- web: Object model parsing; Accessibility tree parsing; Visual recognition
- desktop: Object model parsing; Accessibility tree parsing; Visual recognition
- screen: Visual recognition

## Description
The Find pattern enables a bot to determine the existence or location of a target object, such as a UI element, a UI group or an application, establishing a reference to it. Within AOMC, Find uses the identification methods available in the context in which the object resides.

Most automation tasks act on specific objects within an application, such as buttons, text fields and images, or on UI groups such as a window or a dialog. Find is a prerequisite for the patterns that act on a target object: it separates the identification of the object from subsequent actions, such as Write and Activate.

The pattern has one variant per context; within a variant, the methods are listed in order of preference. In the web environment, object model parsing queries the DOM of the web page. In the desktop environment, it queries the object model that an application exposes, such as the workbook, worksheet and range objects of a spreadsheet application, and therefore applies only where an application exposes one; such an object model represents the application's content rather than its interface, so it can find a cell but not the buttons of a dialog. In the screen environment, only the pixels of the interface reach the bot, so visual recognition is the only applicable method. Applications are found only in the desktop environment, as the browser that displays a web page is itself a desktop application.

## Applicability
- The bot can execute JavaScript or other scripts (e.g. IE COM), invoke accessibility patterns to traverse the UI hierarchy (e.g. the UI Automation framework), and perform image recognition (an external service or a built-in function)
- When the target object is part of a web page, the page is fully loaded, so that all objects meeting the criteria can be captured

## Operation
The bot accesses the object model, the accessibility tree or the image rendered on screen, based on user-defined criteria, and identifies the objects that match them. It can be configured to identify the first matching instance, all matching instances or a specific number of them. If no object matches, an error-handling mechanism is triggered.

## Example
A bot automates data entry in a desktop accounting application. Before interacting with the "Submit" button, the bot applies selector criteria within the UI Automation hierarchy to locate the button by its accessible name and control type. The resolved reference is used by a subsequent pattern to activate the button.
