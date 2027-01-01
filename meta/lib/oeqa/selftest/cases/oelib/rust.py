#
# Copyright OpenEmbedded Contributors
#
# SPDX-License-Identifier: MIT
#

import os
import tempfile
from unittest.case import TestCase

import oe.rust

class TestFindCrateDir(TestCase):
    def setUp(self):
        tmpdir = tempfile.TemporaryDirectory()
        self.addCleanup(tmpdir.cleanup)
        self.topdir = tmpdir.name

    def add_manifest(self, path, content):
        os.makedirs(os.path.join(self.topdir, path), exist_ok=True)
        with open(os.path.join(self.topdir, path, "Cargo.toml"), "w") as f:
            f.write(content)

    def test_crate_at_top(self):
        self.add_manifest("", '[package]\nname = "foo"\n')
        self.assertEqual(oe.rust.find_crate_dir(self.topdir, "foo"), self.topdir)

    def test_workspace_member(self):
        self.add_manifest("", '[workspace]\nmembers = ["crates/*"]\n')
        # A dependency on the crate, or a broken manifest, is not a match
        self.add_manifest("crates/bar", '[package]\nname = "bar"\n[dependencies]\nfoo = "1"\n')
        self.add_manifest("crates/broken", 'name = {{ foo }}\n')
        self.add_manifest("crates/foo", '[package]\nname = "foo"\n')
        self.assertEqual(oe.rust.find_crate_dir(self.topdir, "foo"),
                         os.path.join(self.topdir, "crates/foo"))

    def test_missing_crate(self):
        self.add_manifest("", '[package]\nname = "foo"\n')
        self.assertIsNone(oe.rust.find_crate_dir(self.topdir, "bar"))
