-- Books table
CREATE TABLE IF NOT EXISTS Books (
    book_id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    author TEXT,
    publication_year INTEGER,
    isbn TEXT,
    genre TEXT
);

-- Divisions table
CREATE TABLE IF NOT EXISTS Divisions (
    division_id INTEGER PRIMARY KEY AUTOINCREMENT,
    book_id INTEGER,
    division_number INTEGER NOT NULL,
    title TEXT,
    division_type TEXT DEFAULT 'content',
	-- values: 'content', 'front_matter', 'back_matter'
    FOREIGN KEY (book_id) REFERENCES Books(book_id) ON DELETE CASCADE
);

-- Chapters table
CREATE TABLE IF NOT EXISTS Chapters (
    chapter_id INTEGER PRIMARY KEY AUTOINCREMENT,
    book_id INTEGER,
    division_id INTEGER,
    chapter_number INTEGER NOT NULL,
    title TEXT,
    description TEXT,
    FOREIGN KEY (book_id) REFERENCES Books(book_id) ON DELETE CASCADE,
    FOREIGN KEY (division_id) REFERENCES Divisions(division_id) ON DELETE CASCADE
);

-- Verses table (for books with purports)
CREATE TABLE IF NOT EXISTS Verses (
    verse_id INTEGER PRIMARY KEY AUTOINCREMENT,
    book_id INTEGER,
    chapter_id INTEGER,
    verse_number TEXT NOT NULL,
    devanagari_text TEXT,
    iast_text TEXT,
    word_meanings TEXT,
    translation TEXT,
    purport TEXT,
    FOREIGN KEY (book_id) REFERENCES Books(book_id) ON DELETE CASCADE,
    FOREIGN KEY (chapter_id) REFERENCES Chapters(chapter_id) ON DELETE CASCADE
);
CREATE INDEX idx_verses_book_chapter ON Verses(book_id, chapter_id);

-- Passages table (for narrative style books)
CREATE TABLE IF NOT EXISTS Passages (
    passage_id INTEGER PRIMARY KEY AUTOINCREMENT,
    book_id INTEGER,
    division_id INTEGER,
    chapter_id INTEGER,
    passage_number INTEGER,
    speaker TEXT,
    text TEXT,
    FOREIGN KEY (book_id) REFERENCES Books(book_id) ON DELETE CASCADE,
    FOREIGN KEY (division_id) REFERENCES Divisions(division_id) ON DELETE CASCADE,
    FOREIGN KEY (chapter_id) REFERENCES Chapters(chapter_id) ON DELETE CASCADE
);
CREATE INDEX idx_passages_book_chapter ON Passages(book_id, chapter_id);
CREATE INDEX idx_passages_division ON Passages(division_id);

-- Metadata table
CREATE TABLE IF NOT EXISTS Metadata (
    metadata_id INTEGER PRIMARY KEY AUTOINCREMENT,
    book_id INTEGER,
    key_name TEXT,
    key_value TEXT,
    FOREIGN KEY (book_id) REFERENCES Books(book_id) ON DELETE CASCADE
);

-- Relationships table
CREATE TABLE IF NOT EXISTS Relationships (
    relationship_id INTEGER PRIMARY KEY AUTOINCREMENT,
    book_id INTEGER,
    related_book_id INTEGER,
    relationship_type TEXT,
    description TEXT,
    FOREIGN KEY (book_id) REFERENCES Books(book_id) ON DELETE CASCADE,
    FOREIGN KEY (related_book_id) REFERENCES Books(book_id) ON DELETE CASCADE
);

CREATE VIRTUAL TABLE verses_fts USING fts5(
    iast_text,
    translation,
    purport,
    content='verses',
    content_rowid='verse_id'
);

CREATE VIRTUAL TABLE passages_fts USING fts5(
    text,
    content='passages',
    content_rowid='passage_id'
);