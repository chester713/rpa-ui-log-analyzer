# Pattern: Read

## Action
Read

## Category
Extraction

## Objects
UI element

## Variants
- web: Object model parsing; Accessibility tree parsing; Visual recognition
- desktop: Object model parsing; Accessibility tree parsing; Visual recognition
- screen: Visual recognition

## Description
The Read pattern enables a bot to extract the value of a property or attribute from a target object. It operationalises data extraction within the user interface by allowing bots to retrieve information from specific UI elements, such as the content of a cell or the text of a field.

## Applicability
- The target object is successfully identified
- The automation environment allows reading data through the object model, the accessibility framework or screen-scraping services
- For visual recognition, the target is unobstructed and rendered visibly on the screen

## Operation
After locating the target object, the bot uses an appropriate method to extract the desired property. When several objects are designated, it can store their properties in a tabular or array variable. The extracted data is kept in a temporary variable or saved to a persistent file.

## Example
A bot processes customer orders from a legacy CRM desktop application. It first uses visual recognition to locate the text "Customer ID" on screen as the anchor for the actual ID, then calls OCR as a service to extract the value, which it saves in a temporary string variable.
