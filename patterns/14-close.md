# Pattern: Close

## Action
Close

## Category
Control

## Objects
UI group, Application

## Variants
- web: Object model manipulation; Accessibility tree manipulation; Input event simulation
- desktop: Object model manipulation; Accessibility tree manipulation; Input event simulation
- screen: Input event simulation

## Description
The Close pattern enables a bot to terminate a currently active instance of an application or a UI group, such as an application window, a document, a browser tab or a dialog. Closing ends the lifecycle of the instance, which makes Close the counterpart of the Open pattern.

Close differs from Delete in purpose: Delete removes an element, or the content it holds, from the interface, whereas Close ends an instance through the application's own closing behaviour, without the purpose of changing the data it displays. Close also differs from Activate: when a bot invokes a control whose behaviour has its own purpose, such as Submit or Save, and the instance closes as a consequence, the interaction is an Activate; it is a Close when ending the instance is the sole objective, such as the close button, Cancel or the Esc key. Terminating an application's process is not a UI interaction and is outside this pattern.

Application windows and browser tabs are desktop objects, as in the Switch instance pattern; only UI groups rendered inside a web page are closed in the web environment. In the desktop environment, application object models close documents or the application itself through their close and quit operations (e.g. closing a workbook in Excel), a graceful exit distinct from process termination, and can also say how unsaved changes are handled.

## Applicability
- The instance to be closed is currently active and identifiable: a UI group in the DOM, a window, browser tab or UI group in the accessibility tree, or its close control on the screen
- The automation environment supports closing through the object model, accessibility-level operations or simulated keystrokes and mouse input
- The work in the instance is complete or no longer needed, and unsaved changes have been saved or are deliberately discarded
- For input event simulation, the window, tab or UI group to be closed is the active one (see the Switch instance and Focus patterns)

## Operation
- Through the object model, the bot closes the instance through its own closing behaviour, for example the close() method of an HTML dialog element, or Workbook.Close in Excel. Removing a dialog's node from the DOM instead would be a Delete.
- Through the accessibility tree, the bot calls the Close() method of the window's WindowPattern; for a browser tab, or a UI group without a WindowPattern, it invokes the close control through InvokePattern.
- Through input event simulation, the bot first makes the instance active, then sends a closing keystroke (e.g. Alt+F4 for a window, Ctrl+W for a browser tab, Esc for a dialog) or clicks the visually identified close control.

If the application asks for confirmation, such as a prompt about unsaved changes, the bot handles it as a separate interaction (Find, then Activate the chosen button). After the instance is closed, the active context passes to another window.

## Example
In an invoice processing workflow, a bot opens each invoice in a desktop PDF viewer to read its total. After reading the value, it identifies the viewer window through UI Automation tree parsing and closes it with WindowPattern.Close(), so the next invoice opens in a fresh window and no value is read from the previous one by mistake.
