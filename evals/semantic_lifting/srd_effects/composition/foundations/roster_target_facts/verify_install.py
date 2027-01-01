"""Rerun all five trace populations with the candidate release digest."""

from unittest.mock import patch
from pathlib import Path
import sys
from ..conditional_hit_roster import verify_install

if __name__ == "__main__":
    with patch.object(verify_install, "here", Path(__file__).resolve().parent):
        verify_install.run(*map(Path, sys.argv[1:]))
