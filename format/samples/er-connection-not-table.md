<!-- expect: relation-syntax -->
# Column connection to a group that is not a table

```mermaid
flowchart LR
  shop["Shop"]
  click shop "#data"
```

## Data

```mermaid
erDiagram
  subgraph orders [Orders]
    ORDER {
      int id PK
      int customer_id FK
    }
  end
  CUSTOMER {
    int id PK
  }
```

## Relations
- ORDER.customer_id placed@}o--|| orders.id : placed by
