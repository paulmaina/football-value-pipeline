"""Support dotted unittest names alongside existing sibling fixture imports."""
from pathlib import Path
import sys

test_directory = str(Path(__file__).resolve().parent)
if test_directory not in sys.path:
    sys.path.insert(0, test_directory)

# The research no-loss model's switch (research_config.json no_loss.domestic) is held at C6 for every test: a missing
# file reads as C6, so team_research.enrich never builds C6S2 blocks from the FotMob export on disk. Tests of C6S2
# itself pass their own config or patch research_no_loss_live.CONFIG.
import research_no_loss_live as _no_loss_live  # noqa: E402

NO_LOSS_CONFIG_ABSENT = Path(__file__).with_name('research_config.offline-absent.json')
_no_loss_live.CONFIG = NO_LOSS_CONFIG_ABSENT
