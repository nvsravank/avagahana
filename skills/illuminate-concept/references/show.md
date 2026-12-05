# Move the reader's page

`python3 "<plugin root>/relay-server/show.py" "<Topic>/<Name>.md" --maps-dir "<maps folder>" [options]`
moves every open page to that place while you explain it:

- `--node <id>` point at a node; `--focus <id>` drill into a box first; `--page <id>`
  open the node's page (its note, arrows, perspectives and linked diagrams).
- `--part <heading anchor>` one of the file's further diagrams (`## Orders service` is
  `orders-service`); `--view <name>` a perspective; `--env <name>` a deployment;
  `--layout mindmap|org|list|boxes|layers|hubs|flow|balanced|lifelines`.
- `--seq <anchor> --step N` play a sequence or a scenario at step N (see the references);
  `--colour-by changes` open a map with change marks in its Changes colouring.
- `--before <file>` compare with an earlier version of the map (`references/compare.md`).

It prints `STATUS=shown` (done), `STATUS=none URL=...` (no page is open: give the user
the link and open it), `STATUS=not_running` (run step 4 first) or `STATUS=failed
ERROR=...` (a bad map path, node id or option).
