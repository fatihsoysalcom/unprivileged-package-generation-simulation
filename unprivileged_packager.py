import os
import tarfile
import tempfile
import sys

def main():
    print("=== Unprivileged Packaging (Yetkisiz Paketleme) Demo ===")
    
    # 1. Check current system privileges
    # In a real root environment, os.geteuid() would be 0.
    current_uid = os.getuid() if hasattr(os, 'getuid') else 1000
    current_gid = os.getgid() if hasattr(os, 'getgid') else 1000
    
    print(f"[System] Current Process UID: {current_uid}, GID: {current_gid}")
    if current_uid == 0:
        print("[Warning] You are running as ROOT. The purpose of this demo is to show how to do this WITHOUT root.")
    else:
        print("[System] Running as a regular (unprivileged) user. Perfect!")

    # 2. Create a temporary directory structure representing our package payload
    # Imagine this is a build directory for a .deb or .rpm package.
    with tempfile.TemporaryDirectory() as tmpdir:
        print(f"\n[Build] Creating mock package layout in: {tmpdir}")
        
        # Create a mock binary file
        bin_dir = os.path.join(tmpdir, "usr", "bin")
        os.makedirs(bin_dir)
        bin_path = os.path.join(bin_dir, "my-app")
        with open(bin_path, "w") as f:
            f.write("#!/bin/sh\necho 'Hello from unprivileged package!'\n")
        os.chmod(bin_path, 0o755)
        
        # Create a mock config file
        etc_dir = os.path.join(tmpdir, "etc")
        os.makedirs(etc_dir)
        conf_path = os.path.join(etc_dir, "my-app.conf")
        with open(conf_path, "w") as f:
            f.write("PORT=8080\n")

        # 3. Perform "Pseudoroot" packaging
        # Instead of using system 'tar' which preserves host UIDs (or fails to set root ownership),
        # we programmatically intercept and rewrite the metadata (UID, GID, Username, Groupname).
        # This is conceptually identical to how 'fakeroot' intercepts system calls to fake root ownership,
        # or how modern containerless builders package root-owned files.
        archive_name = "mock_package.tar.gz"
        print(f"\n[Packager] Creating archive: {archive_name}")
        
        def pseudoroot_filter(tarinfo):
            # Intercept metadata and force ownership to root:root (UID 0, GID 0)
            # This is the core concept of "fakeroot" / "pseudoroot"
            tarinfo.uid = 0
            tarinfo.gid = 0
            tarinfo.uname = "root"
            tarinfo.gname = "root"
            return tarinfo

        with tarfile.open(archive_name, "w:gz") as tar:
            # Add the directory structure, applying our pseudoroot filter
            # We strip the local temp directory path to make it relative to root
            for root, dirs, files in os.walk(tmpdir):
                for name in dirs + files:
                    local_path = os.path.join(root, name)
                    archive_path = os.path.relpath(local_path, tmpdir)
                    
                    # Add file with overridden metadata
                    tar.add(local_path, arcname=archive_path, filter=pseudoroot_filter)
                    print(f"  -> Added: /{archive_path} (Faked owner to root:root)")

        # 4. Verify the package contents
        # Let's read the archive back to prove that the files inside are owned by root (UID 0),
        # even though we created them as an unprivileged user.
        print(f"\n[Verifier] Reading metadata from {archive_name} to verify ownership:")
        with tarfile.open(archive_name, "r:gz") as tar:
            for member in tar.getmembers():
                print(f"  File: /{member.name:<18} | Owner: {member.uname}:{member.gname} (UID:{member.uid}/GID:{member.gid}) | Mode: {oct(member.mode)}")

        print("\n[Success] Unprivileged packaging successful! ")
        print("The archive contains root-owned files, generated safely without sudo or root access.")

if __name__ == "__main__":
    # This script is compatible with Unix-like systems (Linux/macOS)
    if os.name == 'nt':
        print("This demo is designed for Unix-like environments (Linux/macOS) where UID/GID concepts apply.")
        sys.exit(1)
    main()