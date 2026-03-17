PRAGMA foreign_keys = ON;

BEGIN;

CREATE TABLE IF NOT EXISTS collections (
  collection_id TEXT PRIMARY KEY,
  title TEXT NOT NULL,
  subject TEXT,
  stage TEXT,
  template TEXT,
  source_type TEXT,
  subcollection_key TEXT,
  root_path TEXT,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS subcollections (
  subcollection_pk TEXT PRIMARY KEY,
  collection_id TEXT NOT NULL,
  subcollection_id TEXT NOT NULL,
  title TEXT NOT NULL,
  entry_tex TEXT,
  output_pdf TEXT,
  sort_order INTEGER,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  FOREIGN KEY (collection_id) REFERENCES collections(collection_id) ON DELETE CASCADE,
  UNIQUE (collection_id, subcollection_id)
);

CREATE TABLE IF NOT EXISTS question_core (
  question_id TEXT PRIMARY KEY,

  collection_id TEXT NOT NULL,
  subcollection_id TEXT NOT NULL,
  paper_id TEXT NOT NULL,

  question_no TEXT NOT NULL,
  question_type TEXT NOT NULL,

  source_file TEXT NOT NULL,
  source_anchor TEXT,
  latex_source TEXT NOT NULL,

  subject TEXT NOT NULL,
  stage TEXT NOT NULL,
  origin_type TEXT NOT NULL,

  year INTEGER,
  curriculum TEXT,
  paper_title TEXT,

  asset_refs_json TEXT NOT NULL DEFAULT '[]',
  extra_meta_json TEXT NOT NULL DEFAULT '{}',

  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,

  FOREIGN KEY (collection_id) REFERENCES collections(collection_id) ON DELETE CASCADE,
  FOREIGN KEY (collection_id, subcollection_id)
    REFERENCES subcollections(collection_id, subcollection_id)
    ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS question_annotation (
  question_id TEXT PRIMARY KEY,

  status TEXT NOT NULL DEFAULT 'new',
  tags_json TEXT NOT NULL DEFAULT '[]',
  knowledge_tags_json TEXT NOT NULL DEFAULT '[]',
  method_tags_json TEXT NOT NULL DEFAULT '[]',
  teaching_usage_json TEXT NOT NULL DEFAULT '[]',
  note TEXT NOT NULL DEFAULT '',
  importance INTEGER NOT NULL DEFAULT 0,
  difficulty INTEGER,
  is_typical INTEGER NOT NULL DEFAULT 0,

  mastery TEXT NOT NULL DEFAULT 'unknown',
  review_count INTEGER NOT NULL DEFAULT 0,

  last_reviewed_at TEXT,
  next_review_at TEXT,

  mistake_types_json TEXT NOT NULL DEFAULT '[]',
  is_starred INTEGER NOT NULL DEFAULT 0,

  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,

  FOREIGN KEY (question_id) REFERENCES question_core(question_id) ON DELETE CASCADE,
  CHECK (importance >= 0 AND importance <= 5),
  CHECK (difficulty IS NULL OR (difficulty >= 1 AND difficulty <= 5)),
  CHECK (is_typical IN (0, 1)),
  CHECK (is_starred IN (0, 1))
);

CREATE INDEX IF NOT EXISTS idx_subcollections_collection
  ON subcollections(collection_id, sort_order, subcollection_id);

CREATE INDEX IF NOT EXISTS idx_question_core_lookup
  ON question_core(collection_id, subcollection_id, paper_id, question_no);

CREATE INDEX IF NOT EXISTS idx_question_core_subject_stage
  ON question_core(subject, stage);

CREATE INDEX IF NOT EXISTS idx_question_annotation_status
  ON question_annotation(status);

CREATE INDEX IF NOT EXISTS idx_question_annotation_importance
  ON question_annotation(importance);

CREATE INDEX IF NOT EXISTS idx_question_annotation_difficulty
  ON question_annotation(difficulty);

CREATE INDEX IF NOT EXISTS idx_question_annotation_is_typical
  ON question_annotation(is_typical);

COMMIT;
