# The day-1 contract

Everything every stage shares (decision 0003): `contracts.py` (shared types and validating CSV loaders), `mps.csv` (the MP list), and `topics.csv` (the fixed topic list).

`mps.csv` is built by `uv run python scripts/build_mps.py` from Wikipedia's lists of MPs elected in the [2004](https://en.wikipedia.org/wiki/List_of_MPs_elected_in_the_2004_Ghanaian_parliamentary_election), [2008](https://en.wikipedia.org/wiki/List_of_MPs_elected_in_the_2008_Ghanaian_parliamentary_election), [2012](https://en.wikipedia.org/wiki/List_of_MPs_elected_in_the_2012_Ghanaian_parliamentary_election), [2016](https://en.wikipedia.org/wiki/List_of_MPs_elected_in_the_2016_Ghanaian_parliamentary_election), [2020](https://en.wikipedia.org/wiki/List_of_MPs_elected_in_the_2020_Ghanaian_general_election) and [2024](https://en.wikipedia.org/wiki/List_of_MPs_elected_in_the_2024_Ghanaian_general_election) elections (CC BY-SA 4.0, by Wikipedia contributors).

It holds the 4th to 9th Parliaments (2005 onward), one row per MP per Parliament, and one `mp_id` per person across Parliaments: same name and same seat, or same name and party with only one candidate. The three 9th Parliament by-elections (Akwatia, Tamale Central, Ayawaso East) are added by hand from the 2024 page. By-elections in earlier Parliaments are not included yet.

`places.csv` maps constituency, district and district-capital names to constituencies, for `app/find_mp.py`. It is built by `uv run python scripts/build_places.py` from Wikipedia's [List of parliamentary constituencies of Ghana](https://en.wikipedia.org/wiki/List_of_parliamentary_constituencies_of_Ghana) (CC BY-SA 4.0, by Wikipedia contributors). Ten seats are spelled differently there; they are renamed to the MP list's spelling (`SAME_SEAT` in the script).

`old_constituencies.csv` lists 51 seats renamed or split since 2004 (old name → current seats), each with its source (Wikipedia MP lists and constituency pages, Daily Graphic). `scripts/build_places.py` adds them to `places.csv` as `old_name` rows, so "Ejisu-Juaben" finds Ejisu and Juaben.
