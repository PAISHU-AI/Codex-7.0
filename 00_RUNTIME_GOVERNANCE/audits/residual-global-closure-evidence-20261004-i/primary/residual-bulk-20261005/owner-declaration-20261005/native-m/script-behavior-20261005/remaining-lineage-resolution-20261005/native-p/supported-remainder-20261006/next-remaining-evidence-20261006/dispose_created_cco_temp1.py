import argparse
import hashlib
import json
import os
import pathlib
import stat

PLAN_SHA = "991fd7a5baef15852e2195439c42dba51a5a0e938ea0aedc45cf914c00d20c92"
BASE = pathlib.Path(__file__).parent
TARGET = "/private/tmp/cco-next-metadata.json"

def digest(data):
    return hashlib.sha256(data).hexdigest()

def read_regular(path, private=False):
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    try:
        info = os.fstat(fd)
        assert stat.S_ISREG(info.st_mode)
        if private:
            assert stat.S_IMODE(info.st_mode) == 0o600
        chunks = []
        while chunk := os.read(fd, 65536):
            chunks.append(chunk)
        return b"".join(chunks)
    finally:
        os.close(fd)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--authorization", required=True)
    parser.add_argument("--authorization-sha256", required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--dry-run", action="store_true")
    mode.add_argument("--apply", action="store_true")
    args = parser.parse_args()
    plan_bytes = read_regular(BASE / "PRIMARY-CCO-TEMP1-DISPOSITION-PLAN.json")
    assert digest(plan_bytes) == PLAN_SHA
    plan = json.loads(plan_bytes)
    authorization_path = pathlib.Path(args.authorization)
    assert authorization_path.is_absolute()
    auth_bytes = read_regular(authorization_path, private=True)
    assert digest(auth_bytes) == args.authorization_sha256
    auth = json.loads(auth_bytes)
    assert auth["schema"] == "root-next/cco-temp1-exact-lifecycle-auth-v1"
    assert auth["approved"] is True and auth["action_class"] == "A2"
    assert auth["plan_sha256"] == PLAN_SHA
    assert auth["caller_sha256"] == digest(read_regular(__file__))
    assert auth["target_paths"] == [TARGET]
    assert plan["target"]["path"] == TARGET
    for evidence in plan["retained_evidence"]:
        assert digest(read_regular(evidence["path"])) == evidence["sha256"]
    descriptors = []
    target_fd = None
    try:
        descriptors.append(os.open("/", os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW))
        for name, expected in zip(("private", "tmp"), plan["parents"]):
            fd = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=descriptors[-1])
            descriptors.append(fd)
            info = os.fstat(fd)
            assert (info.st_dev, info.st_ino, stat.S_IMODE(info.st_mode)) == (expected["dev"], expected["ino"], expected["mode"])
        parent_fd = descriptors[-1]
        target_fd = os.open("cco-next-metadata.json", os.O_RDONLY | os.O_NOFOLLOW, dir_fd=parent_fd)
        def verify(info):
            assert stat.S_ISREG(info.st_mode)
            expected = plan["target"]
            actual = {"dev": info.st_dev, "ino": info.st_ino, "mode": stat.S_IMODE(info.st_mode), "uid": info.st_uid, "gid": info.st_gid, "size": info.st_size, "mtime_ns": info.st_mtime_ns, "ctime_ns": info.st_ctime_ns, "nlink": info.st_nlink}
            assert all(actual[key] == expected[key] for key in actual)
        verify(os.fstat(target_fd))
        sha = hashlib.sha256()
        while chunk := os.read(target_fd, 65536):
            sha.update(chunk)
        assert sha.hexdigest() == plan["target"]["sha256"]
        verify(os.stat("cco-next-metadata.json", dir_fd=parent_fd, follow_symlinks=False))
        print(json.dumps({"event": "preflight_passed", "target": TARGET, "plan_sha256": PLAN_SHA, "mode": "apply" if args.apply else "dry_run"}), flush=True)
        if args.apply:
            os.unlink("cco-next-metadata.json", dir_fd=parent_fd)
            try:
                os.stat("cco-next-metadata.json", dir_fd=parent_fd, follow_symlinks=False)
            except FileNotFoundError:
                pass
            else:
                raise AssertionError("target recreated or unlink did not remove leaf")
            for evidence in plan["retained_evidence"]:
                assert digest(read_regular(evidence["path"])) == evidence["sha256"]
        print(json.dumps({"event": "complete", "target": TARGET, "deleted_count": int(args.apply), "retained_evidence_unchanged": True, "new_directory_deletion": 0}), flush=True)
    finally:
        if target_fd is not None:
            os.close(target_fd)
        for fd in reversed(descriptors):
            os.close(fd)

if __name__ == "__main__":
    main()
