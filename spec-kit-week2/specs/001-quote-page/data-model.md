# Quote data model

`Quote.id` is its zero-based index in the fixed, built-in list. `Quote.text`
and `Quote.author` are displayed as text. `Favorite.quoteId` is a valid,
unique `Quote.id` for this browser. The storage key `favoriteQuotes` contains
an array of these integers.
