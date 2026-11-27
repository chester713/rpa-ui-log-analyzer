# Pattern: Open

## Action
Open

## Category
Control

## Objects
UI group, Application

## Variants
- web: Object model manipulation; Accessibility tree manipulation; Input event simulation
- desktop: Object model manipulation; Accessibility tree manipulation; Input event simulation
- screen: Input event simulation

## Description
The Open pattern enables a bot to create a new instance of an application or a UI group, such as a document window or a browser tab, to make a file, application or web page accessible. Unlike the Activate pattern, which triggers the behaviour of an already available element, Open establishes the context for subsequent interactions; Close is its counterpart. Launching an application executable directly from its directory is a system-level operation, outside UI interaction.

In a web page, the objects that open a resource are typically hyperlinks or buttons that navigate to a new URL in a new window or tab. In a desktop application, they include file icons or shortcuts that open documents or launch application instances. On the screen, they are images of such links, buttons, icons and shortcuts, acted on through simulated input.

## Applicability
- A new execution context is needed to make a target resource (a file, application or web page) accessible for subsequent interactions
- The resource can be opened through interaction with the interface
- Not applicable when the context already exists and only needs to be activated or switched to, or when an application is launched through a system-level operation

## Operation
The bot establishes a new instance for the target resource: launching an application instance, opening a browser window or tab, or loading a resource into its application, through script-based interaction (e.g. a DOM method), structured automation interfaces (e.g. InvokePattern.Invoke()) or simulated input. The resource then becomes accessible within the new context.

## Example
A bot needs a web-based dashboard. It uses window.open("https://dashboard.exampleURL.com", "_blank") to create a new browser window at the URL.
