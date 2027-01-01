#
# Copyright OpenEmbedded Contributors
#
# SPDX-License-Identifier: MIT
#

# Handle mismatches between `uname -m`-style output and Rust's arch names
def arch_to_rust_arch(arch):
    if arch == "ppc64le":
        return "powerpc64le"
    return arch

def find_crate_dir(topdir, name):
    """
    Find the directory of the crate called name in a source tree, the way
    cargo does for a git dependency. The crate can be a workspace member
    anywhere below topdir. Returns None if there is no such crate.
    """
    import os
    try:
        import tomllib
    except ImportError:
        import bb._vendor.tomli as tomllib

    for root, dirs, files in os.walk(topdir):
        # os.walk() order depends on the filesystem
        dirs[:] = sorted(d for d in dirs if d != ".git")
        if "Cargo.toml" not in files:
            continue
        try:
            with open(os.path.join(root, "Cargo.toml"), "rb") as f:
                manifest = tomllib.load(f)
        except ValueError:
            # For example a template or a deliberately broken test case
            continue
        if manifest.get("package", {}).get("name") == name:
            return root
    return None
