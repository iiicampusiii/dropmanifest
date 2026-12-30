# Architecture

```mermaid
flowchart TD
    A[Items with id, text and priority] --> B[Validate input and ids]
    B --> C[Order by priority then input order]
    C --> D{Fits remaining budget}
    D -- yes --> E[Admit whole item]
    D -- no --> F[Record elision with reason]
    E --> G{More items}
    F --> G
    G -- yes --> D
    G -- no --> H{Marker requested}
    H -- yes --> I{Marker fits budget}
    H -- no --> K[No marker]
    I -- yes --> J[Append marker]
    I -- no --> K
    J --> L[Payload and manifest]
    K --> L
    L --> M[Exit code: 0 complete, 3 allowed, 4 strict]
```

The machine-readable source is `ARCHITECTURE.mmd`; rendered output is `architecture.svg`.

The payload is assembled from a parallel list of accepted texts, so a marker entry
can never be resolved against a missing item. The manifest is derived from the same
decision that produced the payload, so the two cannot drift.