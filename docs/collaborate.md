---
title: Collaborate within eScriptorium
summary: About features related to collaboration in eScriptorium.
authors:
    - Hugo Scheithauer, Alix Chagué
date: 2023-02-24
---

# Collaborate within eScriptorium

eScriptorium allows collaboration between users of the same instance with features such as teams and sharing.

## Teams

Users can be grouped inside a team. The main purpose of teams is to facilitate [sharing documents or projects](#share-a-project-or-a-document). Teams are also helpful to identify a group of people working on the same project or coming from the same institution. Users can be part of several teams at a time.  

Teams are managed from the "Teams" page of the sidebar (`{base_url}/profile/teams/`). Team management includes:  

- Creating a team: type a name in the "Name" field and click on "Create",
- Leaving a team,  
- Inviting members to a team and removing them,  
- Transferring ownership to another member.

To invite someone, open the team from the "My Teams" list, type an email address or the username of an existing user in the "Invite" field (suggestions are offered while you type) and click on "Send invitation".

![image: Creating a team and inviting a user](img/collaborate/escriptorium_collaborate_create_team.gif "Creating a team and inviting a user to it")

Only the owner of a team is allowed to add or remove members or to transfer ownership. The owner of a team cannot leave it without first transferring the ownership to another user.

!!! Note "No deleting, no renaming"
    It is currently impossible to delete a team or to rename a team.

!!! Note "One owner per team"
    There can only be one owner at a time.

## Invite a user

In eScriptorium, some users can have the right to invite new users. The invitation rights are not activated for everyone.

You can find more information about inviting new users in the [user-related features walkthrough](users.md#invite) section.

## Share a project or a document

You can share projects and documents with others users of the same eScriptorium instance.

### Share a project

You can share a project you own by clicking on the "Share" button (the arrow icon next to "Create new Document"), located in the project dashboard at `{base_url}/project/{project_slug}/documents/`. **Only the owner of a project can share it.** It will then open a pop-up box where you have two elements:

1. A "Username" field in which you can enter a username existing on your eScriptorium instance. Suggestions are displayed while you type.
2. A succession of tick boxes associated to the usernames of the members of your teams. **Tick the box of each user you want to share the project with.**

Then you can click on the "Share" button, a green pop-up message will then be displayed stating that the project was shared successfully.

![image: Sharing a project from a project page](img/collaborate/escriptorium_collaborate_share_project.gif "Sharing a project")

!!! Note
    If you enter an incorrect username, the application will still consider that sharing was successful and will then displayed the green pop-up message. One way to make sure the project is actually shared to the user you want is to click again on "Share this project" and check that they appear in the list of Users, with the box checked.

### Share a document

Go to the document you own and that you want to share, and click on "Groups & Users" in the right-hand sidebar. The panel lists the groups and users that can access the document. Click on "Add Group or User": in the dialog, either select a group in "Add Group" or start typing a username in "Add User" (suggestions are displayed), pick the user and click on "Submit".

![image: Sharing a document from its "Groups & Users" panel](img/collaborate/escriptorium_collaborate_share_document.gif "Sharing a document")

### Stop sharing a project or a document

You can stop sharing a project in the same pop-up box as for sharing; a document is unshared from its "Groups & Users" panel. You only need to uncheck tick boxes associated to usernames.

## Share models  

### Share a model

eScriptorium allows you to share your models with the other users of your eScriptorium instance.

To do so, go to the "Models" page, accessible via the sidebar, or via `{base_url}/models/`.

Click on the "Share" button of the model's row (the arrow icon). It will open a new URL, `{base_url}/models/{your model's number}/rights/`, where you can choose to share a model to users from the teams you belong to, or to a whole team.

Choose a user ("Choose a user", with suggestions) or a team ("Choose a group") from either one of the two dropdown menus, and click on the "+" button. A message confirms that the right was added.

All users or teams you shared the model with are also listed here. Users will have the `User` type, and teams the `Group` type. You also have the name of the user or the team, and the full name or identifier.

!!! Note
    You can only share a model that you own.

![image: Sharing a model from the "Models" page, with a team](img/collaborate/escriptorium_collaborate_share_model.gif "Sharing a model with a user")

### Stop sharing a model

You can stop sharing a model to a specific user or team by clicking on the red trash button at the end of its row.
