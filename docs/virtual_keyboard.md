---
title: eScriptorium's Virtual Keyboard
summary: About the virtual keyboard in eScriptorium.
authors:
    - Alix Chagué, Floriane Chiffoleau
date: 2023-02-13
---

# eScriptorium's virtual keyboard

The virtual keyboard allows you to set a series of special characters to be easily accessible. This section details how to set and use this feature.

## Toggle the keyboard

Toggling the virtual keyboard can be done in the "Transcription" panel or in the "Text" panel. Click on the "keyboard" button in the header of the panel and place the cursor in a line. As soon as you click a line, the virtual keyboard will appear.

![image: Illustration of toggling the keyboard.](img/keyboard/toggle.gif "Toggling the keyboard from the Transcription and the Text panels.")

## Create a virtual keyboard

It is possible to create your own virtual keyboard through the eScriptorium application by clicking "Manage keyboards", available when the virtual keyboard is toggled. Then click on "Create a new keyboard", then "Edit" (a keyboard can also be generated from images with "Generate Keyboard from Images"). In the edit panel, you can set the size of the keyboard (number of rows or columns) and configure each key by clicking on it. You can pick a glyph and then optionally assign a key binding to the key. Key binding allows you to set key board shortcuts.  

It is possible to export the resulting keyboard configuration into a JSON file which you can share with other users or simply store on your machine to import in another documents.  

To set the new virtual keyboard as your default virtual keyboard, click on "Use" in the keyboard manager window.  

![image: Illustration of creating a keyboard.](img/keyboard/create.gif "Creating a keyboard")

!!! Note
    Virtual keyboard configurations are tied to a document and a user. You need to share your configuration with another user if you want them to have it as well. Similarly, you will need to import or create the virtual keyboard configuration in each of your document.  

## Keyboard shortcuts

The "Shortcut settings" button of the keyboards manager opens a dialog where you can define the shortcuts used to type the keys of the virtual keyboard from your physical keyboard. Each key of a keyboard can also be given its own shortcut (a single character) when you edit it, as shown on the keys of the "demo" keyboard ("Press A", "Press C"...).

## Import a virtual keyboard configuration

Because setting up a whole virtual keyboard can be a long process, or if you want to add non-UTF-8 characters, you can import a virtual keyboard configuration eScriptorium. From the Keyboards manager, simply click on "Import a Keyboard". You can import a JSON file from your local file system, or import a keyboard configuration from a URL.  

![image: Illustration of importing a keyboard configuration.](img/keyboard/import.gif "Import a keyboard configuration")

## Customize a virtual keyboard

You can use the structure of the JSON export from the demo keyboard as a guideline to manually encode your own keyboard, or you can use tools such as [Virtual-Kabbage](https://github.com/alix-tz/virtual-kabbage) to create yours from a CSV file.  

!!! Tip "Whole words on the virtual keyboard"
    For often-encountered words or series of letters, you can set a key to render several characters at once. You will need to set this inside the JSON file directly.

    ![image: example of a virtual keyboard containing words.](img/keyboard/word_keyboard.png "You can set short words on the virtual keyboard.")
