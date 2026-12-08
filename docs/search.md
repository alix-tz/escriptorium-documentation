---
title: Search in eScriptorium
summary: About the search feature in eScriptorium.
authors:
    - Alix Chagué
date: 2023-04-19
---

# Search in eScriptorium

## Activate search

By default, search is deactivated on eScriptorium. This is because the feature relies on [ElasticSearch](https://www.elastic.co/fr/elasticsearch/), which may not be compatible with every set up. It is up to the administrator of the server to decide whether or not to activate search on the application.

If you run eScriptorium on your own machine and want to activate the search feature, you can take a look at the corresponding [developer documentation](https://gitlab.com/scripta/escriptorium/-/wikis/Environment-variables#search-with-elasticsearch-).

When search is activated, a "Search" entry appears in the sidebar. Clicking on it opens a small menu with two entries:

- "Search": to look for text in your transcriptions (described below);
- "Find and Replace": to look for a word or an expression and replace it (see [Find and replace](#find-and-replace)).

Inside a document, the "Search Document" button of the right-hand sidebar opens a search form restricted to that document.

![image: The Search entry of the sidebar and its menu](img/search/search_homepage.png "The Search entry of the sidebar gives access to the search page and to Find and Replace.")

## Search scope

A search query can be performed in all the projects at once, in only one project, or, from a document's dashboard, in that document only. On the search page, the drop-down menu on the left of the query field lets you choose the project.

![image: Choosing the scope of a search](img/search/search_document_tlevels.gif "On the search page, you can select the project in which the query will be performed.")

Inside a document, "Search Document" narrows the query down to the current document. You can surround one or more terms with quotation marks to deactivate fuzziness.

![image: The Search Document panel of a document](img/search/search_document.png "The search panel of a document.")

The results of the query will be displayed as a list of text extracts along with the corresponding line of text.  

![image: Screenshot of the search result page](img/search/search_results.png "The results of the query are displayed along with the corresponding image snippet.")

## Using search

To use the search feature, type your query in the query field of the search page and click on "Search". The page displays the results as a table:

- the first column shows the text contained in the matched line (the exact match is highlighted), as well as some context: the document, the transcription version, the document part and the line number. In some case, this column also shows the content of the previous line;
- the image corresponding to the line that matched the query;
- a button to go to the document part that contained the line matching the query.

![image: Starting a query from eScriptorium homepage, using the search bar](img/search/query_from_search_bar.gif "The results show the text of the line, the image of the line, the section of the text that matched the query and the corresponding document and transcription version. You can go to the corresponding document from the result page.")

It is possible to filter the results by projects using the drop down menu at the top of the page. You can also modify the query by changing the text in the query field. To apply the filter or update the query string, simply click on the "search" button.

## Fuzzy matches

Results will contain exact matches, fuzzy matches or contextual matches.  

Fuzzy matches include different cases, but also textual variations ("testaments" is a match to the "testament" query). Currently, it is not possible to tune how strict the fuzzy matching should be.  

Contextual matches are lines whose context (previous or next line) contain the query.  

!!! Tips
    Using `"` allows you to search for an exact expression. `Royal canin` will return all the lines matching "royal" or "canin", whereas `"Royal canin"` will return the lines matching the expression.

## Find and replace

The "Find and Replace" page (`{base_url}/find-replace/`) lets you look for a word or an expression in your transcriptions and replace it with another text. Choose the project, the matching mode ("Word by word" or other modes), fill the "Text to find" and "Text to replace" fields and click on "Find".

!!! Warning
    Replacing text modifies your transcriptions. Check the list of matches before applying a replacement, and keep in mind that modifications are saved in the [history](transcribe.md#transcription-history) of the transcription.

## Indexation delays

A transcription is not immediately available to search since it needs to be indexed by ElasticSearch. For this reason, you shouldn't expect the query to return anything if you have just uploaded your transcription or applied a transcription model.
