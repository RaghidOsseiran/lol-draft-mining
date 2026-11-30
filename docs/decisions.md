# Cleaning process
Aftar raw data was generated, here is what i had done/verifed:
- Inspecting (notebooks, so no changes):
    - Checking shapes, types, and counting missing values per column.
    A lot of the missing columns are from missing bans, unregistered wins, but most critically unregistered picks, so games to invalidate;
    - Count the values of the series (Patch, Tournament, etc...);
    - Verify that GameId is unique (worrying if not).
- Treat missing values
    - Drop obvious rows with missing wins, picks. For the rest count then check;
    - Checking per column, and from which tournament they are from (yes there tournaments who are "less important");