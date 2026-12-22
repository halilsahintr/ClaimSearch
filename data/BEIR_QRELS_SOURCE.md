# BEIR SciFact test relevance judgments
Source: https://huggingface.co/datasets/BeIR/scifact-qrels/resolve/main/test.tsv
Downloaded 22 December 2026; official BEIR test qrels, 300 unique query IDs, 339 positive judgments. No modified relevance labels.
Queries verified against https://huggingface.co/datasets/BeIR/scifact/resolve/main/queries/queries-00000-of-00001.parquet: all 300 query IDs and texts match the bundled original SciFact dev file.
Corpus verified against https://huggingface.co/datasets/BeIR/scifact/resolve/main/corpus/corpus-00000-of-00001.parquet: all 5,183 IDs, titles and abstracts match after normalizing whitespace. Original corpus used with existing embeddings.
SciFact source: Wadden et al. 2020, Fact or Fiction: Verifying Scientific Claims, https://arxiv.org/abs/2004.14974 and https://github.com/allenai/scifact. BEIR: Thakur et al. 2021, https://arxiv.org/abs/2104.08663.
Original dataset license notices in SOURCE_LICENSE.md. Consult BEIR and SciFact terms for redistribution. The test qrels are separate from evidence annotations in original SciFact dev; the older 188-query evaluation is not comparable.
