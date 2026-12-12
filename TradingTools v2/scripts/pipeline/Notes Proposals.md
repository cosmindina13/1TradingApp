


For a local RAG or retrieval project, the practical threshold is roughly 100,000–250,000 chunks (≈ 0.1–0.25 M vectors). ⁠ Below that, brute-force search (NumPy or FAISS IndexFlatL2) is fast enough — a million float32 vectors at 768 dims takes only ~14 ms to scan, which is invisible next to LLM generation time. ⁠

The widely cited "index stops being premature" point is ~1 million vectors, where FAISS's own guidance switches to composite ANN indexes (IVF, HNSW) because brute-force latency starts to matter. ⁠ At that scale, a 768-dim index needs ~3 GB raw + ~1.5× HNSW overhead ≈ 3.7 GB RAM. ⁠

Scale	Approach	Rationale
< 10k vectors	NumPy / in-memory list	Zero deps, exact, trivial
10k – 200k	FAISS IndexFlatL2 or sqlite-vec	Still fast brute force, SIMD helps
~500k – 1M	pgvector / sqlite-vec / ChromaDB	Single file or existing Postgres, no new infra
> 1M	Dedicated ANN index (HNSW/IVF)	Brute-force latency degrades; ANN becomes worth it

Rule of thumb: if your corpus is a few thousand to a few tens of thousands of chunks (typical personal/local assistant), you don't need a vector index at all. ⁠ Start considering one when you cross ~100k chunks and notice query latency creeping up, and definitely integrate a proper ANN index (HNSW or IVF) once you're past ~1M vectors. ⁠