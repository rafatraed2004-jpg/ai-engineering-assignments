# Verify the quote page

From this project folder, run `python -m http.server 3103` and visit
http://127.0.0.1:3103. Note the quote and its author, choose **New quote**,
favorite it, then refresh. The favorite must still be visible. Remove it and
refresh again. The favorite should be gone.

Run `node test-app.cjs` for the simulated DOM and storage checks.
