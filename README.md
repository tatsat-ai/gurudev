This project about the creation of a Gurudev style chat bot that answers
questions not with halucinations and conjecture, but scriptural references,
translations, and purports. This has initially focused on the
Bhagavad-gita-As-It-Is by Srila Prabhupada, but seeks to encompass his
other major books as well as those of Srila Narayana Maharaj.

The need for this is the fact that conventional RAG parsing results
in out of context errors when the system is asked to quote passages or
asked detailed questions about documents in the RAG knowledgebase.
The solution is to provide a traditional RDBMS for verbatim verse,
translation, and purport retrieval, while simultaneously using a vector
database to provide the necessary basis for replies that
are consistent with the purports of the gurus.

The process boils down to a few steps:
 - a custom python script to parse each book to a JSON file
 - a second script fixes ascii charset issues
 - the fixed JSON data gets loaded into SQLite with FTS indexing
 - the fixed JSON data is also loaded into ChromaDB for vector indexing
 - a query classifier uses grep patterns to identify and direct
   keyword, exact match searches to retrieve passages from SQLite,
   or semantic/inferred references from the ChromaDB vector database.

Right now a simple flask/app wrapper for the gurudev chat script,
a webserver, and an index.html page provide the front end.
