# Pattern: Switch instance

## Action
Switch instance

## Category
Control

## Objects
UI group, Application, System

## Variants
- desktop: Accessibility tree manipulation; Input event simulation

## Unsupported Environments
- web: switching between applications, windows or browser tabs is an operation of the desktop, as a browser and its tabs are desktop objects; containers within one web page share one context
- screen: what is rendered on the screen is pixels and forms no separate instances to switch between

## Description
The Switch instance pattern enables a bot to change the active system, application or UI group, such as moving from a spreadsheet to a browser window, so that it can continue interacting with objects that reside in another instance. Since objects are scoped to their instance, a bot that works across applications must switch explicitly; with structured methods the operating system usually does this implicitly, so the pattern is particularly required with input event simulation.

Switching takes place only in the desktop environment: browsers and their tabs are themselves desktop objects. Application object models are not applicable, as they can activate only their own application's windows, and methods using them address their target instance directly.

## Applicability
- The bot operates on more than one instance
- The bot can access all the instances required
- Not applicable to interactions within the same instance, such as moving between containers of one web page or regions of one screen

## Operation
The bot switches the active instance to the target, identified by its window, browser handle or tab reference, through accessibility-level operations or simulated input (e.g. Alt+Tab). It may then verify that the target is active before proceeding.

## Example
A bot transfers customer data from an Excel workbook to a web-based CRM system. After reading the data from the spreadsheet, it presses Alt+Tab (simulated input) to switch to the browser, confirms that the browser is active and the URL is correct, and locates the input field.
