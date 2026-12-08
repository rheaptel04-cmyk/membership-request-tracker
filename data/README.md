# data/

The application's SQLite database lives here: `data/tracker.db`.

The file is created automatically the first time the backend starts or the seed command runs.
It is ignored by Git (see `.gitignore`), so every person who clones the project gets their own
fresh fictional database. Only the backend opens this file.
