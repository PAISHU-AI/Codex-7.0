ALTER TABLE kb_documents
  ADD COLUMN IF NOT EXISTS enabled BOOLEAN NOT NULL DEFAULT TRUE;

CREATE INDEX IF NOT EXISTS kb_documents_collection_enabled_idx
  ON kb_documents (collection_id, enabled, updated_at DESC)
  WHERE status != 'deprecated';
