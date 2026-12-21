# System Architecture

## 1. Architecture Scope

The project is a modular, local, function-oriented Python pipeline. It uses the
filesystem as an artifact boundary and does not implement a database or remote
service.

## 2. System Context Diagram

```mermaid
flowchart LR
    Operator[Developer or operator] --> Main[Product Intelligence Collector]
    Main --> API[DummyJSON Products API]
    API --> Main
    Main --> FS[JSON and CSV artifact directories]
    FS --> Analyst[Data analyst - conceptual]
    Main --> Log[collector.log]
```

The analyst is a conceptual downstream consumer. Version 1 does not implement a
dashboard or application for that actor.

## 3. System Architecture Diagram

```mermaid
flowchart TB
    Main[src/main.py]
    Api[src/api_client.py]
    Logger[src/logger_config.py]
    Storage[src/storage.py]
    Loader[src/data_loader.py]
    Validator[src/data_validator.py]
    Cleaner[src/data_cleaner.py]
    Quality[src/data_quality.py]
    Exporter[src/data_exporter.py]

    Main --> Api
    Main --> Logger
    Main --> Storage
    Main --> Loader
    Main --> Validator
    Main --> Cleaner
    Main --> Quality
    Main --> Exporter

    Storage --> Raw[data/raw]
    Storage --> Accepted[data/validated]
    Storage --> Cleaned[data/processed]
    Storage --> Report[data/reports]
    Exporter --> CSV[data/exports]
```

## 4. End-to-End Pipeline Flowchart

```mermaid
flowchart TD
    Start[Initialize logger] --> Session[Create requests.Session]
    Session --> Page[Fetch first page]
    Page --> Request{Request successful?}
    Request -->|No, retryable| Retry[Retry with server or local delay]
    Retry --> Request
    Request -->|No, terminal| Fail[Log exception and stop]
    Request -->|Yes| Parse[Parse JSON object]
    Parse --> Pages{More pages?}
    Pages -->|Yes| Page
    Pages -->|No| Complete{Retrieved count equals total?}
    Complete -->|No| Fail
    Complete -->|Yes| Raw[Save raw snapshot]
    Raw --> Load[Load and inspect snapshot]
    Load --> Validate[Validate snapshot and records]
    Validate -->|Fatal structure error| Fail
    Validate --> Split{Critical record errors?}
    Split -->|Yes| Accepted[Accepted records]
    Split -->|Yes| Rejected[Rejected records in report]
    Accepted --> Checkpoint[Save accepted checkpoint]
    Checkpoint --> Reload[Load accepted checkpoint]
    Reload --> Clean[Clean deep copies]
    Clean --> Cleaned[Save cleaned dataset]
    Cleaned --> ReloadCleaned[Load cleaned dataset]
    ReloadCleaned --> Quality[Run seven quality checks]
    Quality --> Report[Save unified quality report]
    Report --> Export[Export Products and Reviews CSV]
    Export --> Done[Log successful completion]
```

The pipeline does not save a separate rejected-record artifact.

## 5. Activity Diagram

```mermaid
flowchart TD
    A[Initialize logger] --> B[Create HTTP session]
    B --> C[Collect paginated pages]
    C --> D{Collection succeeded?}
    D -->|Yes| E[Save raw snapshot]
    D -->|No| Z[Log handled request failure]
    E --> F[Load raw snapshot]
    F --> G[Validate records]
    G --> H{Snapshot valid?}
    H -->|Yes| I[Save accepted checkpoint]
    I --> J[Clean accepted products]
    J --> K[Save cleaned dataset]
    K --> L[Assess quality]
    L --> M[Save unified report]
    M --> N[Export two CSV files]
    H -->|No| Z
```

## 6. Sequence Diagram

```mermaid
sequenceDiagram
    participant Main as src.main
    participant API as api_client
    participant Storage as storage
    participant Loader as data_loader
    participant Validator as data_validator
    participant Cleaner as data_cleaner
    participant Quality as data_quality
    participant Exporter as data_exporter

    Main->>API: fetch_pages
    API-->>Main: products
    Main->>Storage: save_raw_data
    Main->>Loader: load_raw_snapshot
    Main->>Validator: validate_snapshot
    Validator-->>Main: accepted/rejected/accepted_record_numbers
    Main->>Storage: save_accepted_records
    Main->>Loader: load_accepted_checkpoint
    Main->>Cleaner: clean_products
    Main->>Storage: save_cleaned_data
    Main->>Loader: load_cleaned_dataset
    Main->>Quality: assess_data_quality
    Main->>Storage: save_quality_report
    Main->>Exporter: export_analysis_data
```

## 7. Use Case Diagram

```mermaid
flowchart LR
    Operator((Developer or operator))
    Analyst((Data analyst - conceptual))
    API((DummyJSON API))

    Operator --> UC1[Collect data]
    Operator --> UC2[Run validation]
    Operator --> UC3[Run cleaning]
    Operator --> UC4[Run quality assessment]
    Operator --> UC5[Export CSV]
    UC1 --> API
    UC5 --> Analyst
```

Mermaid has no standard UML use-case node type; this labelled flowchart is used
to show actor/use-case relationships without implying a graphical application.

## 8. Logical Data Model

This is a logical JSON/CSV model, not a physical database.

```mermaid
erDiagram
    PRODUCT ||--o{ REVIEW : has
    PRODUCT ||--|| DIMENSIONS : has
    PRODUCT ||--|| META : has
    PRODUCT ||--o{ TAG : has
    PRODUCT ||--o{ IMAGE : has

    PRODUCT {
      int id
      string title
      string category
      number price
      string brand
      string sku
    }
    DIMENSIONS {
      number width
      number height
      number depth
    }
    META {
      string createdAt
      string updatedAt
      string barcode
      string qrCode
    }
    REVIEW {
      int product_id
      int review_index
      int rating
      string comment
      string date
      string reviewerEmail
    }
    TAG {
      string value
    }
    IMAGE {
      string url
    }
```

The product identifier is the logical parent ID. Reviews are exported with
`product_id`, and `review_index` identifies the review's one-based position within
the source product array.

## 9. File Communication Diagram

```mermaid
flowchart LR
    API[DummyJSON API] -->|JSON| Main[src/main.py]
    Main -->|list[dict]| StorageRaw[storage.save_raw_data]
    StorageRaw --> Raw[data/raw/*.json]
    Raw --> LoaderRaw[data_loader.load_raw_snapshot]
    LoaderRaw --> Validator[validate_snapshot]
    Validator --> StorageAccepted[save_accepted_records]
    StorageAccepted --> Accepted[data/validated/*.json]
    Accepted --> LoaderAccepted[load_accepted_checkpoint]
    LoaderAccepted --> Cleaner[clean_products]
    Cleaner --> StorageCleaned[save_cleaned_data]
    StorageCleaned --> Cleaned[data/processed/*.json]
    Cleaned --> LoaderCleaned[load_cleaned_dataset]
    LoaderCleaned --> Quality[data_quality.assess_data_quality]
    LoaderCleaned --> Exporter[data_exporter.export_analysis_data]
    Quality --> Report[save_quality_report]
    Report --> Reports[data/reports/*.json]
    Exporter --> Exports[data/exports/*.csv]
```

## 10. Module Dependency Diagram

```mermaid
flowchart TD
    main[src.main] --> api[src.api_client]
    main --> loader[src.data_loader]
    main --> validator[src.data_validator]
    main --> cleaner[src.data_cleaner]
    main --> quality[src.data_quality]
    main --> exporter[src.data_exporter]
    main --> storage[src.storage]
    main --> logger[src.logger_config]
    api --> requests[requests]
    storage --> json[json]
    exporter --> csv[csv]
    exporter --> json
```

## 11. Class Diagram Applicability

The project uses procedural functions and dictionaries, not application classes.
No class diagram is applicable. The closest truthful representation is the
module dependency and logical data-model diagrams above.
