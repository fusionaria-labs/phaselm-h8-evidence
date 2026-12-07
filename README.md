# PhaseLM and H8 · supporting evidence

**Aaron Sturman, Fusionaria Labs · 7 December 2026**  
Companion to *PhaseLM and H8: Elastic, Replayable Associative Memory for Frozen Recurrent Language Models*, manuscript revision v6.

This archive provides numerical evidence for the six numbered tables, the session carry and WikiText experiments, the omitted-history traces, and the repository controls. It includes negative outcomes, relevant controls, per-store results and item-level measurements where the experiment saved them. See the [experiment index](EVIDENCE.md) for file-to-claim mappings and scoring conventions.

## Check the results

Run `python verify.py` from a checkout with Python 3.9 or newer. It uses only the standard library. It verifies the file hashes, prints the numbered tables from saved measurements and checks the raw-text baseline, padding overlap, labelled-scope results, training counts and paired repository scores. It does not load a model or start a training job.

[PROVENANCE.csv](PROVENANCE.csv) records each evidence file’s archived source basename, SHA-256 digest and extraction method. [SHA256SUMS](SHA256SUMS) covers the released bytes. Results reported only in an archived note are identified in the experiment index.

## Access and rights

The [inspection license](LICENSE) permits personal inspection and verification, including running the checker. For broader reuse, contact aaron@fusionaria.cl. Model weights and the private training and inference implementation are held by the author. The public archive excludes raw third-party corpus passages, original repository source snippets, prompts containing them and recoverable token streams. The included synthetic M1 declarations and hashed FineWeb records support the last-mention and overlap checks.

The repository provides an audit of existing measurements. Independent training or fresh model inference requires additional assets. Dataset and model attribution are listed in [EVIDENCE.md](EVIDENCE.md).
