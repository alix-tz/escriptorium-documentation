---
title: Transcribe with eScriptorium
summary: About transcription features in eScriptorium.
authors:
    - Floriane Chiffoleau, Alix Chagué
date: 2023-03-09
---

# Manual transcription in eScriptorium

!!! Note
    For more information on automatic transcription, see the [prediction](predict.md#predict-the-segmentation) section.

Transcription is a step that comes after [manually](segment.md) or [automatically segmenting](predict.md#predict-the-segmentation) the image. Make sure to review these pages first if necessary.

Manual transcription is usually necessary to produce training materials or when reviewing the result of an automatic transcription. The following section introduces the two panels dedicated to creating or modifying the transcription, as well as some related features.

## Where to find the transcription features

To work on the transcription manually, you need to be in the edition page of a document part (`{base_url}/document/{document-id}/part/{part-id}/edit/`), which is available:

- by clicking on "Edit last updated Element" in your document dashboard (it will send you to the last edited page of the document),
- or by clicking on the "Edit" button of a page thumbnail, in the Images page

Two panels allow you to manually modify the transcription. Both are chosen from the "Change Panel" menu (or added with "Add Panel"):

- the "Transcription" panel,
- and the "Text / Line Ordering" panel (called "Text" panel below).

![image: Screenshot of the "Change Panel" menu listing the editor panels](img/transcribe/transcription_text_panels.png "The Change Panel menu gives access to the panels used for manually editing the transcription")

!!! Tip
    If your transcription project requires using special characters, you can set and use a [virtual keyboard](virtual_keyboard.md).

## Editing with the "Transcription" panel

The "Transcription" panel displays the text in a way that imitates the layout of the document.  

![image: The Transcription panel](img/transcribe/transcription_panel.png "The Transcription panel")  

To start transcribing, click on the line you want to edit (it will be highlighted in the image). A line modal opens, showing the image of the line and an input field where you can type the corresponding text. The modal can be enlarged, which is handy for long lines or for small scripts.  

Pressing ++enter++ or ++arrow-down++ will record the text and move to the next line. You can also use ++arrow-up++ to go back to the previous line.

![image: Illustration of the transcription edit in the Transcription panel.](img/transcribe/by_hand.gif "Illustration of the transcription edit in the Transcription panel")

You can also modify an existing transcription. The technique is the same as for the manual transcription: you click on the line, modify what is necessary and then press ++enter++. Each modification will be saved in a [history](#transcription-history) listing the user or model responsible for each of them.

![image: Correction of the transcription in the Transcription panel.](img/transcribe/correction.gif "Correction of the transcription in the Transcription panel")

## Editing with the "Text" panel

This panel displays the transcription as a plain succession of text lines, according to the line order visible in the [segmentation](segment.md) panel. Hovering over a line in the "Text" panel will highlight it on the image if the "segmentation" panel is toggled.

![image: The Text panel](img/transcribe/text_panel.png "The Text panel")

Transcribing with the text panel is similar to typing in a simple text editor: pressing ++enter++ will make you switch to the next line and you can use ++arrow-up++ and ++arrow-down++ to navigate between the lines.

Clicking outside of the "Text panel" will automatically save your editions: a "Saving" icon will appear above the panel, indicating that it is recording your changes.

![image: Illustration of the transcription edit in the Text panel.](img/transcribe/by_hand_2.gif "Illustration of the transcription edit in the Text panel")

You can also modify an existing transcription. The technique is the same as for the manual transcription: you click on the line, modify what is necessary and then press ++enter++.

![image: Correction of the transcription in the Text panel.](img/transcribe/correction_2.gif "Correction of the transcription in the Text panel")

## Fonts for the transcription

The font used to display the transcription in the editor can be customized, which is useful for scripts or characters that the default font does not render well. A font can be chosen at three levels, from the most specific to the most general:

- for a document, in the "Transcription Font" field of the "Edit Document" dialog (document dashboard, "⋮" menu, then "Edit");
- for a project, in the project's edit form;
- for yourself, in the font field of your [profile settings](users.md#review-and-edit-your-profile).

Leave the field on "Default" to inherit the font from the next level (project, user or the built-in font).

Fonts are uploaded by the administrator of the instance in the back-end (under "Fonts" in the Django admin: give the font a name, upload a `ttf`, `otf`, `woff` or `woff2` file and, if needed, adjust its size and line metrics). In the example below, the font Junicode, designed for medieval texts, was added by an administrator and a user selects it for their document: the transcription is then displayed with it in the editor.

![image: Choosing a custom font for a document](img/transcribe/choose_font.gif "Selecting the font Junicode in the 'Edit Document' dialog changes the font of the transcription in the editor")

## Sorting lines

Line ordering is automatically calculated during [segmentation](segment.md).  

When [controlling lines order](segment.md)<!-- todo: add a more precise link to controlling line ordering -->, you may notice that some lines are mixed up. It is possible to manually change the order inside the "Text" panel, by clicking on the "Toggle sorting mode" button, at the top of the panel.  

In Sorting mode, you can select one or several lines at a time before using drag and drop to place them in the rightful place.

![image: Modification of the line order in the segmentation.](img/transcribe/line_order.gif "Modification of the line order in the segmentation")

## Transcription versions

### Manage transcriptions

A document can be associated simultaneously to several versions of transcription. Each version has its own name.  

- There is always a default version, called "manual",
- Predicting a transcription with a model will create a new transcription version named after the model (ex: kraken:demo_model),
- Importing a transcription from an XML file will create a new transcription version named after the name set during [import](import.md) or the default import name, "Zip Import".

!!! Note
    Currently, you cannot manually create a new transcription version.

!!! Warning
    Contrary to transcription, there can only be one version of segmentation in a document (see [here](segment.md)).

To display the list of available transcription versions (also called layers), use the layer drop-down menu in the header of the "Transcription" or "Text" panel and choose the version you want to see.

![image: Versions of transcription.](img/transcribe/transcription_version.gif "Versions of transcription")

To delete a transcription version, click on the "Manage Transcriptions" button at the top-right corner of the page. Hover over the version in the list and click on its trash button, then confirm: it will delete the chosen version **irrevocably for ALL the images of the document**.

!!! Danger
    Even when a text recognition model is applied to one of the document's page, the new version will be created at document level. This means that, even if the display is at document-part level, the creation or **deletion** of a transcription version will impact all the images of the document.

![image: Deletion of transcription.](img/transcribe/delete_version.gif "Deletion of transcription")

### Copy a transcription layer

The "Copy layer" button, next to the layer drop-down menu of the "Text" panel, copies the displayed transcription layer into another layer **for the current page only**. In the "Copy transcription layer" dialog, pick an existing layer or type the name of a new one in "Copy to", then click on "Copy". A message tells how many lines were copied. This is useful to keep a safe copy of an automatic transcription before correcting it by hand, or to build a "ground truth" layer from a model's prediction.

![image: Copying a transcription layer](img/transcribe/copy_layer.gif "Copying a transcription layer under a new name, for the current page")

## Transcription history

!!! Note
    This is only available in the "Transcription" panel.

It is possible to keep track of the changes made on a transcription line by line. To do so, you can click on one line from the transcription and select "Toggle history" with which you can see the changes made.

The "Toggle History" option is only visible when a line was modified more than once. You can only see the history of the modifications applied to one [transcription version](#transcription-versions) at a time.

The parts in red indicate the deleted characters, those in green indicate the added characters. A red character followed by a green character usually means that the former character was replaced with the latter.

![image: History of the transcription.](img/transcribe/toggle_history.gif "History of the transcription")

### Compare transcriptions

!!! Note
    This is only available in the "Transcription" panel.

It is possible to compare several versions of a transcription.  

- First, choose the base version you want, i.e. the one version others will be compared to. To do so, select it as the displayed version in the Transcription panel.  
- Then, select any line in the "Transcription" panel: the line modal opens. Click on "Transcription comparison" and pick the version to compare with in the drop-down menu to see the difference.  

The parts in red indicate the deleted characters, those in green indicate the added characters. A red character followed by a green character usually means that the former character was replaced with the latter.

![image: Comparison of transcriptions.](img/transcribe/transcription_comparison.gif "Comparison of transcriptions")
