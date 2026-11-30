# The day-1 contract

Everything every stage shares (decision 0003): `contracts.py` (shared types and validating CSV loaders), `mps.csv` (the MP list), and `topics.csv` (the fixed topic list).

`mps.csv` is built by `uv run python scripts/build_mps.py` from Wikipedia's [List of MPs elected in the 2024 Ghanaian general election](https://en.wikipedia.org/wiki/List_of_MPs_elected_in_the_2024_Ghanaian_general_election) (CC BY-SA 4.0, by Wikipedia contributors). It holds the 9th Parliament only; earlier Parliaments are added in issue #17.
