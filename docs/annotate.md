---
title: Annotation in eScriptorium
summary: About the annotation features in eScriptorium.
authors:
    - Alix Chagué, Floriane Chiffoleau
date: 2023-09-01
---

# Annotation in eScriptorium

!!! Note
    This section details the "Annotation" components, not the "Segmentation" features, which are two different things.

Annotation can be performed at two levels:  

- at image level
- at text level

The different categories that you want to use for annotation are activated and managed from the "Manage Ontology" dialog of the edition page (the button at the top-right corner of the page, next to the "information" button). The dialog has one tab per kind of type or category: "Region Types", "Line Types", "Part Types", "Text Annotations" and "Image Annotations". The "Image Annotations" and "Text Annotations" tabs (and the "Components" they can use) are the ones used for annotation.  

- Annotation components
- Image Annotations
- Text Annotations

![image: screenshot of the section of Ontology dedicated to image and text annotations](img/annotate/ontology.png "The Image Annotations tab of the Ontology dialog lists the categories available for image annotation.")

## Ontology overview

The "Ontology" card of a document's dashboard summarizes how each type is used in the document, and its "View overview" link opens the **Ontology Overview** page (`{base_url}/document/{doc_id}/ontology-overview/`). The page has one tab for regions, lines, text annotations, image annotations and characters. Each tab lists the types with the number of times they are used in the document; selecting a type shows which document parts contain it. It is a quick way to check that a typology was applied consistently, or to find the parts that contain a given annotation.

![image: The Ontology Overview page](img/annotate/ontology_overview.png "The Ontology Overview page lists the types used in the document and how many times they are used.")

## Annotation components

!!! Warning
    This section needs to be completed.

## Image annotations

### Create a new category

To create an new category for image annotation, open the "Manage Ontology" dialog, select the "Image Annotations" tab, click on "Add New" and fill the new line with the following information:  

- Name of the category
- Button text (3 letters max), formerly called "Abbreviation"
- Type
- Select the marker type (rectangle or polygon) depending on the type of shape you want to draw
- Leave the default color or change it
- Switch on "Comments" if you want to able users to comment on the annotations

![image: illustration of the process to create a new category for image annotation](img/annotate/create_image_annotation.gif "Create a new category named 'Fingerprints' for image annotation, in the Ontology dialog")

Once a new category is created, the value of "Button text" will be used to create a button in the "Image Annotation" panel of the edition page. Click on "Save" to apply the changes.  

!!! Note "On the importance of the value of the Abbreviation field"
    The value entered in the Button text field is very important because if you change this value later, it will equate to [deleting the existing category](#delete-a-category-for-image-annotation) and creating a new one. On the contrary, you can change the value of all the other fields without losing the existing annotations of that category.  

### Draw an annotation on an image

To draw an annotation on an image, go to the edition page and choose the "Image Annotation" panel in the "Change Panel" menu. Click on the button corresponding to the desired category, then draw the shape on the image. If commenting is allowed, a dialog box will appear with a text field.  

As mentioned above, there is two types of markers (rectangle or polygon) and the method to draw them is different:

- To draw a rectangle, put the mouse on the top left corner of the part to annotate. Click on the mouse while sliding to the bottom right corner and then stop clicking. The rectangle will be created when you release the click button.
- To draw a polygon, click on the mouse from one point around the part to annotate to another not far from it. Then, release the mouse and go to another point, click on the mouse and continue until the polygon is drawn. Once at the last point of the polygon, double click on the mouse to release. The polygon will be created.

![image: illustration of the process to draw an image annotation (rectangle) over a fingerprint](img/annotate/use_image_annotation.gif "Draw an annotation (rectangle) over a fingerprint, in the Image Annotation panel, after activating the 'FP' button")

![image: illustration of the process to draw an image annotation (polygon) over a fingerprint](img/annotate/use_image_annotation_polygon.gif "Draw an annotation (polygon) over a fingerprint, in the Image Annotation panel, after activating the 'FP' button")

### Remove an annotation from the image

To remove an annotation from the image, click on it and press the trash-can icon. It is also possible to press ++delete++ after selecting the annotation.

![image: illustration of the process to remove an annotation from an image](img/annotate/remove_image_annotation.gif "Remove an annotation by pressing the trash-can button or the delete key")

### Delete a category for image annotation

!!! Note
    If you delete an annotation category from a document's ontology, all the annotations corresponding to that category will be removed as well.

To delete an existing category for image annotation, open the "Manage Ontology" dialog, select the "Image Annotations" tab, click on the "X" button at the end of the description of the category, then click on "Save".  

![image: illustration of the process to delete an existing category for image annotation](img/annotate/delete_image_annotation.gif "Deleting an existing category for image annotation is done from the Ontology dialog")

## Text annotations

Text annotation is very similar to Image annotation: you can create, remove, modify them from the "Text Annotations" tab of the "Manage Ontology" dialog.  

To apply a text annotation, choose the "Text / Line Ordering" panel from the "Change Panel" menu of the edition page. Click on the button corresponding to the category of annotation you want to add and then select a portion of text. Click on "OK" to save the annotation.  

![image: illustration of how to apply a text annotation](img/annotate/use_text_annotation.gif "In this case, we apply an already existing text annotation to the text by activating the annotation category and selecting the corresponding text")

Removing a text annotation is similar to removing an image annotation: click on the annotation and click on the trash-can icon.

![image: illustration of how to remove a text annotation](img/annotate/remove_text_annotation.gif "To remove a text annotation, select it and click on the trash-can")

## Exporting text and image annotations

!!! Warning  
    This section needs to be completed.

<!-- We need feedback from users and the SCRIPTA team to complete this section -->