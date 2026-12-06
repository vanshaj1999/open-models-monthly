# Exported spreadsheet rows are garbled

We export our lead list with the CSV export in this package and open the file
in a spreadsheet. Simple names like "Ada Lovelace" look right.

A name with a comma moves the rest of that contact into the wrong columns. A
note written over two lines shifts every later row down. A note containing a
quoted phrase arrives with backslashes around it.

We expected each contact on one row, with the original text in every column.
