"""Current-only internal-use source selection.

The public/colleague consumers continue to use the v1 scope. This variant is
accepted only when the Current builder explicitly selects v3 for an external
stage or an independently approved six-target publication.
"""

from rights_source_selection_v2 import Selection as SourceSelectionV2


class Selection(SourceSelectionV2):
    ALLOWED_SCOPE = "current-internal-only"
