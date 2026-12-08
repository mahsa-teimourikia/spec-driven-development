def extract(document):
    # The runtime records the operation, never the source document.
    return {"document_type": document["document_type"], "ambiguous": document["ambiguous"]}
