# Embedded font evidence supplement candidate

Status: font identities and family OFL applicability evidenced;
full-package distribution remains partial.

The fixed Bento v1.0.10 shell SHA256 is
 a84df41ea6275a9e8ed4ee212ffe52b5d4effa4a8dfbdf55dd7df0251db2f358.
Two WOFF2 files were extracted by decoding its base64 DEFLATE runtime.
Each exactly equals its data URI in nyblnet/bento commit
030a81a9be3ba9317d680db5202661e0a65b7ec8 slides/src/fontdata.ts.

Fraunces Black:
- Embedded WOFF2 SHA256
  628051c1bd196ee82e88cb02015e46b8fc30f505215b424d29627ec613395a0d.
- Font name table: Version 1.000;[b76b70a41], Fraunces-Black.
- Font name-table copyright: Copyright 2020 The Fraunces Project Authors
  (github.com/undercasetype/Fraunces).
- Full upstream OFL.txt at undercasetype/Fraunces commit
  7ccdec31c6028118dce3e47fe864e3744460371d says Copyright 2018 The Fraunces
  Project Authors. Preserve this upstream text and the embedded 2020 text
  separately. Do not rewrite either date or attribute the font to Bento/PAISHU.

Instrument Sans:
- Embedded WOFF2 SHA256
  6219bc4bfdfc5d9b2201dcdf046218b122a758f932e25ed5f168f929b7ca2311.
- Font name table: Version 1.000;gftools[0.9.28], InstrumentSans-Regular.
- Font name-table copyright: Copyright 2022 The Instrument Sans Project
  Authors (https://github.com/Instrument/instrument-sans).
- Full upstream OFL.txt at Instrument/instrument-sans commit
  7fa22308a3d0c94ee2b3cd537a1196b65db34a3e retains that 2022 copyright.

Both name tables point to https://scripts.sil.org/OFL. The fixed Bento source
and shell expressly license both typefaces under OFL 1.1. Proposed OFL files
are exact upstream bytes, with source/hash mapping in the receipt. They are
family-license evidence, not a byte-identical historical font release package.
Current Google Fonts served WOFF2 bytes did not match these embedded files;
do not substitute those files or claim exact original Google download URLs.
The shell's MIT text covers code and does not relicense the fonts.
Preserve font copyright/license information in redistributed font/document
assets and respect the complete OFL conditions, including modified-font naming
conditions when applicable. No font modification was made.
Avatar, QR, hero-image permission and local contribution title remain unproved.
No Source, Live, Current, Queue, or memory writes are authorized by this note.
