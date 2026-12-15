---
title: Terminology
summary: A list of vocabulary for the HTR and eScriptorium.
authors:
    - Alix Chagué
date: 2023-10-02
---

# Terminology

## Projects, documents and document-parts

In eScriptorium, the data is organized inside **projects** which contain **documents**, which in turn contain **document-parts**.

- A *document-part* is simply an image (a digitization) of a document: it can be the photography of a double page, a single page, or even cropped portion of such images. Sometimes it is called an "Element".  
- A *document* is a collection of such images, similar to how you would organize a directory containing images on your file system.
- *Projects* can be understood as one more level to gather documents (themselves groups of images), but they can be envisioned as workspaces for a group of users working for the same project. For example, [tags](tags.md) are managed at project level, available for all the documents inside the given project.

## Edition panels

The edition panels refer to the panels available in the edition page. This page is accessed via the following URL: `{base_url}/document/{doc_id}/part/{part_id}/edit/` (where `base_url` is the URL of the server where the application is deployed, `doc_id` the id of your document, and `part_id` the id of the document part being edited).

There are multiples ways to access the edition page, for example:

- from the document dashboard, by clicking on `Edit last updated Element`,
- from a document's Images page, by clicking on the "Edit" button on one of the thumbnails.

The page shows the image panel on the left and a second panel next to it. The second panel can be changed with the "Change Panel" button at the top of the panel (or a new one can be added with "Add Panel" at the top-right corner of the page).

![image: a screenshot of the Edit page with the menu listing the available panels](img/transcribe/transcription_text_panels.png "The 'Change Panel' menu lists the panels: Segmentation, Transcription, Text / Line Ordering, Image Annotation, Overview")

There are 5 panels:

1. **Segmentation**, used for:
    - the [segmentation features](segment.md)
    - viewing the order of the lines

2. **Transcription**, used for:
    - [some of the transcription features](transcribe.md#editing-with-the-transcription-panel)

3. **Text / Line Ordering**, used for:
    - [other transcription features](transcribe.md#editing-with-the-text-panel)
    - adding [textual annotations](annotate.md#text-annotations)
    - changing the [order of the lines](segment.md#reordering-lines)

4. **Image Annotation**, used for:
    - drawing [annotations](annotate.md#draw-an-annotation-on-an-image) on the image

5. **Overview**, used for:
    - checking the state of the document part at a glance (see [the overview panel](segment.md#overview-panel))

!!! Tip
    You can have several panels open at once. It is not advised to have too many of them active at the same time, though, because it limits the readability of the documents and you may unintentionally call some shortcuts.

!!! Note
    The panel layout changed with eScriptorium 26.04: the former "Metadata" and "Source Image" panels were replaced by the image panel and the "Image Annotation" and "Overview" panels. Documents of older versions of this documentation refer to five numbered panels toggled with ++control+1++ to ++control+5++.

<!--
## Do you speak training?

todo 

-->