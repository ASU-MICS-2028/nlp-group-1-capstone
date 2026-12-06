# The day-1 contract

Everything every stage shares (decision 0003): `contracts.py` (shared types and validating CSV loaders), `mps.csv` (the MP list), and `topics.csv` (the fixed topic list).

`mps.csv` is built by `uv run python scripts/build_mps.py` from Wikipedia's lists of MPs elected in the [2004](https://en.wikipedia.org/wiki/List_of_MPs_elected_in_the_2004_Ghanaian_parliamentary_election), [2008](https://en.wikipedia.org/wiki/List_of_MPs_elected_in_the_2008_Ghanaian_parliamentary_election), [2012](https://en.wikipedia.org/wiki/List_of_MPs_elected_in_the_2012_Ghanaian_parliamentary_election), [2016](https://en.wikipedia.org/wiki/List_of_MPs_elected_in_the_2016_Ghanaian_parliamentary_election), [2020](https://en.wikipedia.org/wiki/List_of_MPs_elected_in_the_2020_Ghanaian_general_election) and [2024](https://en.wikipedia.org/wiki/List_of_MPs_elected_in_the_2024_Ghanaian_general_election) elections (CC BY-SA 4.0, by Wikipedia contributors).

It holds the 4th to 9th Parliaments (2005 onward), one row per MP per Parliament, and one `mp_id` per person across Parliaments: same name and same seat, or same name and party with only one candidate. The three 9th Parliament by-elections (Akwatia, Tamale Central, Ayawaso East) are added by hand from the 2024 page. By-elections in earlier Parliaments are not included yet.

`places.csv` maps constituency, district and district-capital names to constituencies, for `app/find_mp.py`. It is built by `uv run python scripts/build_places.py` from Wikipedia's [List of parliamentary constituencies of Ghana](https://en.wikipedia.org/wiki/List_of_parliamentary_constituencies_of_Ghana) (CC BY-SA 4.0, by Wikipedia contributors). Ten seats are spelled differently there; they are renamed to the MP list's spelling (`SAME_SEAT` in the script).

`old_constituencies.csv` lists 51 seats renamed or split since 2004 (old name → current seats), each with its source (Wikipedia MP lists and constituency pages, Daily Graphic). `scripts/build_places.py` adds them to `places.csv` as `old_name` rows, so "Ejisu-Juaben" finds Ejisu and Juaben.

`towns.csv` maps 10,973 towns and neighbourhoods to constituencies, for places `places.csv` does not name ("Haatso", "Legon"). It is built by `uv run python scripts/build_towns.py` from the [GeoNames](https://www.geonames.org/) Ghana dump (CC BY 4.0, GeoNames.org): each populated place's district gives its seats. A name found in more than one district is kept only if one copy is at least 10 times bigger by population.

`district_splits.csv` lists 121 districts carved out of older ones in 2008, 2012, 2018 and 2019 (parent, child, year, source; every row cites the Wikipedia page that states it). GeoNames still files many towns under the old parent, so a parent stands for its whole old area: Legon gives the 15 seats of the old Accra Metropolitan area rather than the 4 seats of today's.
