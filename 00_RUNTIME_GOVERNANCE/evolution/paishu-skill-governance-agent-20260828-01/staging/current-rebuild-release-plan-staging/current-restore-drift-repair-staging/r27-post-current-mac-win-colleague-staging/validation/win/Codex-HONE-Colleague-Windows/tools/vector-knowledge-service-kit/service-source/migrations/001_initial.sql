CREATE TABLE IF NOT EXISTS schema_migrations (
  version TEXT PRIMARY KEY,
  applied_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

DO $$ BEGIN
  CREATE TYPE kb_access_tier AS ENUM ('public', 'internal', 'confidential');
EXCEPTION WHEN duplicate_object THEN NULL;
END $$;

DO $$ BEGIN
  CREATE TYPE kb_document_status AS ENUM ('draft', 'review', 'active', 'deprecated');
EXCEPTION WHEN duplicate_object THEN NULL;
END $$;

CREATE TABLE IF NOT EXISTS kb_collections (
  id UUID PRIMARY KEY,
  slug TEXT NOT NULL UNIQUE CHECK (slug ~ '^[a-z0-9][a-z0-9-]{1,62}$'),
  name TEXT NOT NULL,
  description TEXT,
  embedding_model TEXT NOT NULL,
  embedding_dimensions INTEGER NOT NULL CHECK (embedding_dimensions = 768),
  default_access_tier kb_access_tier NOT NULL DEFAULT 'internal',
  status kb_document_status NOT NULL DEFAULT 'active',
  created_at TIMESTAMPTZ NOT NULL,
  updated_at TIMESTAMPTZ NOT NULL
);

CREATE TABLE IF NOT EXISTS kb_documents (
  id UUID PRIMARY KEY,
  collection_id UUID NOT NULL REFERENCES kb_collections(id) ON DELETE RESTRICT,
  external_id TEXT NOT NULL,
  title TEXT NOT NULL,
  source_uri TEXT NOT NULL,
  metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
  owner TEXT NOT NULL,
  status kb_document_status NOT NULL DEFAULT 'draft',
  access_tier kb_access_tier NOT NULL DEFAULT 'internal',
  language TEXT NOT NULL DEFAULT 'zh-CN',
  content_hash TEXT NOT NULL,
  current_revision INTEGER NOT NULL CHECK (current_revision > 0),
  last_reviewed_at DATE,
  created_at TIMESTAMPTZ NOT NULL,
  updated_at TIMESTAMPTZ NOT NULL,
  UNIQUE (collection_id, external_id)
);

CREATE TABLE IF NOT EXISTS kb_document_revisions (
  id UUID PRIMARY KEY,
  document_id UUID NOT NULL REFERENCES kb_documents(id) ON DELETE RESTRICT,
  revision_number INTEGER NOT NULL CHECK (revision_number > 0),
  content TEXT NOT NULL,
  content_hash TEXT NOT NULL,
  active BOOLEAN NOT NULL DEFAULT TRUE,
  superseded_at TIMESTAMPTZ,
  created_at TIMESTAMPTZ NOT NULL,
  UNIQUE (document_id, revision_number)
);

CREATE TABLE IF NOT EXISTS kb_chunks (
  id UUID PRIMARY KEY,
  document_id UUID NOT NULL REFERENCES kb_documents(id) ON DELETE RESTRICT,
  revision_id UUID NOT NULL REFERENCES kb_document_revisions(id) ON DELETE RESTRICT,
  chunk_index INTEGER NOT NULL CHECK (chunk_index >= 0),
  content TEXT NOT NULL,
  approximate_tokens INTEGER NOT NULL CHECK (approximate_tokens > 0),
  embedding vector(768) NOT NULL,
  embedding_model TEXT NOT NULL,
  metadata JSONB NOT NULL DEFAULT '{}'::jsonb,
  active BOOLEAN NOT NULL DEFAULT TRUE,
  superseded_at TIMESTAMPTZ,
  created_at TIMESTAMPTZ NOT NULL,
  UNIQUE (revision_id, chunk_index)
);

CREATE TABLE IF NOT EXISTS kb_audit_events (
  id UUID PRIMARY KEY,
  event_type TEXT NOT NULL,
  actor TEXT NOT NULL,
  collection_id UUID REFERENCES kb_collections(id) ON DELETE SET NULL,
  document_id UUID REFERENCES kb_documents(id) ON DELETE SET NULL,
  details JSONB NOT NULL DEFAULT '{}'::jsonb,
  created_at TIMESTAMPTZ NOT NULL
);

CREATE INDEX IF NOT EXISTS kb_documents_collection_status_idx
  ON kb_documents (collection_id, status, access_tier, updated_at DESC);
CREATE INDEX IF NOT EXISTS kb_documents_review_idx
  ON kb_documents (collection_id, last_reviewed_at)
  WHERE status = 'active';
CREATE INDEX IF NOT EXISTS kb_documents_metadata_idx
  ON kb_documents USING GIN (metadata jsonb_path_ops);
CREATE INDEX IF NOT EXISTS kb_chunks_active_document_idx
  ON kb_chunks (document_id, active, chunk_index);
CREATE INDEX IF NOT EXISTS kb_chunks_embedding_hnsw_idx
  ON kb_chunks USING hnsw (embedding vector_cosine_ops)
  WITH (m = 16, ef_construction = 128)
  WHERE active;
CREATE INDEX IF NOT EXISTS kb_chunks_content_trgm_idx
  ON kb_chunks USING GIN (content gin_trgm_ops)
  WHERE active;
CREATE INDEX IF NOT EXISTS kb_audit_events_created_idx
  ON kb_audit_events (created_at DESC);
