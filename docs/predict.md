---
title: Predict with eScriptorium
summary: About prediction features in eScriptorium.
authors:
    - Floriane Chiffoleau, Alix Chagué
date: 2023-04-18
---

# Predict with eScriptorium

Prediction is a central task when using automatic transcription: it refers to the act of using a model to generate (or predict) a layout recognition or a text recognition using an [image](import.md#import-images) and a segmentation or a transcription model.

Prediction tasks fall within several categories:

- segment: detect the layout of the document and generate coordinates or baseline and regions
- recognize: for each detected segment, generate a text
<!-- todo: when it is stable, include alignment -->
<!-- todo: when it is available/stable, include detection of line order -->

They are all started from the "Images" page, inside a document (generally under a URL such as `{base_url}/document/{document-id}/images/`), or from the "Quick Actions" of the document's dashboard to process the whole document at once.

## Obtaining a model

There are multiple ways to obtain a model:

- [training a model](train.md) using the application;
- have another user of the application [share](collaborate.md#share-a-model) a model with you;
- [importing a model](import.md#import-models) in the application;
- finding a published model with the "Find a model" button of the Models page, which searches the [HTRMoPo](https://htrmopo.github.io/) repository of models (you can also publish your own models with "Publish a model").

eScriptorium comes with a "Default Segmentation Model" for lines and regions. Models such as D-FINE (for detecting regions as bounding boxes) and PP-OCR (for recognizing text) are also supported, depending on what the administrator of your server has installed. You can also find models online (in particular in the the [Zenodo community](https://zenodo.org/communities/ocr_models/) dedicated to Kraken models), or have someone send them to you.

## Predict the segmentation

In the "Images" page, select the image(s) you would like to see segmented by ticking the round checkbox in the top-left corner of the image thumbnail. An action bar appears at the top of the page: click on "Segment". To segment a single page, you can also use the menu of its thumbnail (the "..." button) and select "Segment". To segment the whole document, use "Quick Actions" > "Segment Document" on the document's dashboard.

A pop-up box appears, where you configure the segmentation:

- "Model": the segmentation model to use for the prediction.
- "Include": what should be detected.
    - "Lines" generates baselines and the associated polygons.
    - "Regions" generates regions (zones). Combined with a bounding-box model such as D-FINE, it makes it possible to keep intact the baselines and polygons already present on the images.
- "Text Direction": the reading direction of the lines (horizontal left-to-right or right-to-left, vertical left-to-right or right-to-left).
- "Overwrite Existing Segmentation and Transcriptions": in case the document has already been segmented and you apply a new prediction. By ticking the checkbox, you chose to erase the existing segmentation and, if it existed, the transcription already applied to the images.

!!! warning
    Be careful with the "Overwrite" checkbox: if you tick it, the existing segmentation and the transcriptions bound to it will be erased.

    On the other hand, if you leave it unticked, you might end up with several layers of zones or lines identical to each other.

After you finish setting the segmentation, click on "Segment". The task starts and a progress indicator appears on the image thumbnail. When the prediction task is finished, a pop-up message ("Segmentation done!") appears at the bottom of the page.

![image: Prediction of the segmentation.](img/predict/predict_segmentation.gif "Prediction of the segmentation on the whole document")

![image: Prediction of the segmentation of a page.](img/predict/predict_segmentation_page.gif "Prediction of the segmentation on a single page")

### Detect regions with a bounding-box model

Detecting regions with a model like D-FINE is done with the same form: select the model and tick only "Regions". The existing lines are kept.

![image: Prediction of regions with D-FINE.](img/predict/predict_regions_dfine.gif "Prediction of the regions with a bounding-box model")

## Predict the transcription

In the "Images" page, select the image(s) you would like to transcribe, then click on "Transcribe" in the action bar (or use the "Transcribe" entry of a thumbnail's menu, or "Quick Actions" > "Transcribe Document" to process the whole document). A pop-up box appears:

- "Model": the model to apply;
- "Layer Name": the [transcription layer](transcribe.md#transcription-versions) that will receive the result. Pick an existing layer or type a new name.

A reminder invites you to check the accuracy of the segmentation prior to transcribing. Then, clicking on "Transcribe" starts the transcription task, with a progress indicator on the image thumbnails and a pop-up message when it is over.

![image: Prediction of the transcription.](img/predict/predict_transcription.gif "Prediction of the transcription on the whole document")

![image: Prediction of the transcription of a page.](img/predict/predict_transcription_page.gif "Prediction of the transcription on a single page")

## Task reports and task monitoring

### Task reports

<!-- redundant with Task reports in walkthrough_users, might be difficult to maintain -->
You can reach a page displaying reports on tasks execution by clicking on "Tasks" in the sidebar and selecting "My Tasks" (also reachable via `{base_url}/quotas`).

![image: How to go to My Tasks from the sidebar.](img/predict/go_to_task_reports.gif 'How to go to task reports from the "Images" tab')

The "My Tasks" page displays information on:

- the disk, CPU and GPU usage of your account.
- the tasks associated to your account (such as segmentation, transcription, training, etc.), including the dates and times of the start and end of the task, duration, state (finished, canceled, etc.), the CPU and GPU usage, as well as some extra "Details".

![image: Task reports.](img/predict/task_reports.png "Task reports")

![image: Details on a task report.](img/predict/task_report_details.png "Details on a task report")

### Task monitoring

<!-- redundant with Task monitoring in walkthrough_users, might be difficult to maintain -->
You can reach a page displaying information on ongoing tasks by clicking on "Tasks" in the sidebar and selecting "Task Monitoring" (also reachable via `{base_url}/documents/tasks/`).

![image: How to go to Task Monitoring from the sidebar.](img/predict/go_to_task_monitoring.gif 'How to go to task monitoring from the "Images" tab')

The "Task monitoring" page allows you to observe all the tasks that were associated to your profile, with information on the name of the task, the user who started it, statistics about how much was done and in what state, a timeline of it and the possibility to do some action on it. It is also possible to filter the results by document or by the state of the task (All, Queued, Running, Crashed, Finished, Canceled).

![image: Task monitoring.](img/predict/task_monitoring.png "Task monitoring")