<!-- expect: query-syntax -->
# Two query scopes on one box

```mermaid
flowchart LR
  sources["Sources"]
  base["base"]
  result["Result"]
  sources --> base
  base --> result
```

## Query: Same box twice

#### Query options
- Schema: #tables
- Into: result
- Sources: sources

#### Scopes
- first_step: base
- second_step: base

```sql
WITH first_step AS (
  SELECT a.id FROM A a
), second_step AS (
  SELECT f.id FROM first_step f
)
SELECT s.id FROM second_step s
```

## Tables

```mermaid
erDiagram
  A {
    int id PK
  }
```
