-- PAIHANG Knowledge OS 2.0 retrieval metadata index.
-- The metadata remains a projection of governed source assets. This migration
-- adds no authority and is applied only during a separately authorized deploy.

CREATE INDEX IF NOT EXISTS kb_documents_metadata_relationship_idx
  ON kb_documents USING GIN (metadata jsonb_ops);

CREATE INDEX IF NOT EXISTS kb_documents_external_id_idx
  ON kb_documents (collection_id, external_id)
  WHERE status = 'active' AND enabled;
