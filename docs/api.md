---
title: eScriptorium's API
summary: About the API of eScriptorium.
authors:
    - Alix Chagué
date: 2023-04-21
---

# eScriptorium's API

!!! Note
    An API (for Application Programming Interface) is an interface that allows a program to interact with the application without using human actions on the graphic interface.

eScriptorium has an RESTful API endpoint accessible at `{base_url}/api/`.  

> For example : `escriptorium.example/api`.

You can use the escriptorium-connector Python library to interact with the application's API. You can find more information about it here: [https://pypi.org/project/escriptorium-connector/](https://pypi.org/project/escriptorium-connector/)

## Interactive documentation

The API documents itself: when you are logged in, two interactive references generated from the API schema are available:

- Swagger UI at `{base_url}/api/swagger/`, which lets you try the endpoints from your browser,
- ReDoc at `{base_url}/api/redoc/`, a readable reference of every endpoint and its parameters,

and the raw schema is served at `{base_url}/api/schema/`. Authentication works with your session or with the API key that you can generate in your [profile settings](users.md#review-and-edit-your-profile).
