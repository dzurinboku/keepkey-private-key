import json
import os
import tempfile
import unittest

from keepkeyprivate.key import (
    check_mnemonic,
    derive_fingerprint,
