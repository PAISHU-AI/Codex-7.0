# Vector Adapter Cards

Verified from official first-party sources on 2026-07-19. Examples were not executed.

## Chroma

Official docs: [Chroma getting started](https://docs.trychroma.com/docs/overview/getting-started).
Local process memory; explicit embeddings avoid an implicit model download:

```python
client = chromadb.Client()
collection = client.create_collection("demo")
collection.add(ids=["a", "b"], embeddings=[[1.0, 0.0], [0.0, 1.0]])
hits = collection.query(query_embeddings=[[1.0, 0.0]], n_results=1)
```

Package installation is `DOWNLOAD`. Test persistence separately; an in-memory client is not
a production service.

## FAISS

Official docs: [FAISS getting started](https://github.com/facebookresearch/faiss/wiki/Getting-started).
Local exact reference:

```python
xb = np.asarray([[1.0, 0.0], [0.0, 1.0]], dtype="float32")
index = faiss.IndexFlatL2(2)
index.add(xb)
distances, ids = index.search(xb[:1], 2)
```

Package installation is `DOWNLOAD`; GPU indexes add `GPU`. FAISS does not supply metadata
filters, tenancy, authentication, CRUD service semantics, or a durable source of truth.

## Qdrant

Official docs: [Qdrant quickstart](https://qdrant.tech/documentation/quickstart/). Current
client examples use `query_points`:

```python
client = QdrantClient(":memory:")
client.create_collection("demo", vectors_config=models.VectorParams(size=2, distance=models.Distance.DOT))
points = client.query_points("demo", query=[1.0, 0.0], limit=3).points
```

The in-memory example is local after package installation. A container/service start is
`DOWNLOAD/REMOTE_MUTATION`; a remote endpoint adds authentication, data transfer, and
possibly spend.

## Pinecone

Official docs: [Pinecone quickstart](https://docs.pinecone.io/guides/get-started/quickstart).
The following is `AUTH/DATA_LEAVES_DEVICE/SPEND/REMOTE_MUTATION` and must not run without an
exact provider plan:

```python
pc = Pinecone(api_key="...")
pc.create_index_for_model(...)
index = pc.Index("...")
index.upsert_records("namespace", records)
```

Never request a pasted key, auto-create an index, upload user data, or infer that a managed
service is required from the word “production.”

