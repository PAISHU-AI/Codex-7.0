# Selected four vendor component review

Status: partial. Three specific components have exact source and complete
license correspondence. PptxGenJS/JSZip retains the following bounded gaps.
Only task-owned audit/candidate files were written.

| Component | Version and current-byte evidence | Complete license candidate | Remaining |
|---|---|---|---|
| fflate | 0.8.1; 1/1 sourceMap source exact | Official MIT exact copy | Whole-Skill/local wrapper rights |
| iobuffer | 5.4.0; 2/2 sourceMap sources exact | Official MIT exact copy | Whole-Skill/local wrapper rights |
| fast-png | 6.4.0; 11/11 sourceMap sources exact | Official MIT exact copy | Whole-Skill/local wrapper rights |
| PptxGenJS/JSZip | Published Pptx bundle exact; fixed JSZip 3.10.1 build input exact | Already promoted complete JSZip license exact; no new candidate | Transformed inner byte mapping and nested full notice inventory |

The three versions are from jsPDF fixed commit
574a9410524b68f8f122c84142d20fb9e9d9a6ef package-lock.json.
Each official tarball matches that lock's SHA512 integrity. Each selected
sourceMap sourcesContent equals the corresponding complete official member.
The current jsPDF JS and the reused map equal members of the SAME official
jspdf-3.0.3.tgz. Versions are not inferred from dependency ranges or names.

PptxGenJS fixed commit 3c9ec1b687c174952166f6a34b5e87ebf69fa469
libs/jszip.min.js equals JSZip 3.10.1 package/dist/jszip.min.js.
Its gulpfile concatenates libs/* and then uglifies. This is build-input
provenance; it does not establish an independently exact mapping of the
transformed inner code in the current Pptx bundle. The existing source license
was read and byte-checked; former task candidates were not treated as Source.

The Pptx lock's pako 1.0.11 resolves to an integrity-matching official tarball.
Only 6/15 full source files match the unminified JSZip sibling, so the exact
full embedded pako version remains unproved. No pako 1.0.11 promotion candidate
is proposed. Do not confuse lock-root readable-stream 1.1.14 with JSZip's
nested readable-stream version, or assume every lock package is embedded.
No transitive inventory is declared complete.

The three new candidates retain original complete copyright and permission
bytes. fflate: Copyright (c) 2023 Arjun Barrett. iobuffer and fast-png:
Copyright (c) 2015 Michaël Zasso. These are original upstream declarations;
no author attribution or copyright date was invented or changed.
Source wrappers and local modifications remain separate partial rights review.
No whole-Skill license, redistribution classification, approval or promotion
is supplied by this receipt. Source/Live/Current/Queue/Memory/Root are untouched.
