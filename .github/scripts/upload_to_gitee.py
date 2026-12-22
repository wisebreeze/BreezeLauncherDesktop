#!/usr/bin/env python3
"""Upload build assets to a Gitee rolling release.

Usage: upload_to_gitee.py <tag> <release_name> <file> [<file> ...]
Creates (or reuses) a release tagged <tag> on Gitee, deletes any
existing assets that share a name with the new files, then uploads
each file. Retries up to 3 times per asset.

If GITEE_RELEASE_BODY is set, its contents are used as the release
body; otherwise a default placeholder is used.
"""
import io
import json
import os
import sys
import time
import urllib.request
import urllib.parse
import urllib.error

GITEE_TOKEN = os.environ["GITEE_TOKEN"]
OWNER = "wisebreeze"
REPO = "BreezeLauncherDesktop"
API_BASE = f"https://gitee.com/api/v5/repos/{OWNER}/{REPO}"


def _human_size(n):
    for unit in ("B", "KB", "MB", "GB"):
        if n < 1024:
            return f"{n:.1f} {unit}"
        n /= 1024
    return f"{n:.1f} TB"


class ProgressReader:
    """Wrap a bytes buffer and report upload progress as it is read."""

    def __init__(self, data, name):
        self._buf = io.BytesIO(data)
        self._total = len(data)
        self._sent = 0
        self._name = name
        self._last_pct = -1
        self._start = time.monotonic()

    def read(self, size=-1):
        chunk = self._buf.read(size)
        if chunk:
            self._sent += len(chunk)
            pct = int(self._sent * 100 / self._total) if self._total else 100
            if pct > self._last_pct:
                self._last_pct = pct
                elapsed = time.monotonic() - self._start
                speed = self._sent / elapsed if elapsed > 0 else 0
                sys.stdout.write(
                    f"\r  {self._name}: {pct:3d}% "
                    f"({_human_size(self._sent)}/{_human_size(self._total)}) "
                    f"@ {_human_size(speed)}/s"
                )
                sys.stdout.flush()
        return chunk

    def finish(self):
        elapsed = time.monotonic() - self._start
        sys.stdout.write(
            f"\r  {self._name}: 100% "
            f"({_human_size(self._total)}) in {elapsed:.1f}s\n"
        )
        sys.stdout.flush()


def _get(path, params=None):
    url = f"{API_BASE}/{path}"
    qs = {"access_token": GITEE_TOKEN}
    if params:
        qs.update(params)
    url = f"{url}?{urllib.parse.urlencode(qs)}"
    req = urllib.request.Request(url, method="GET")
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read())


def _post_json(path, payload):
    url = f"{API_BASE}/{path}?access_token={GITEE_TOKEN}"
    body = json.dumps(payload).encode()
    req = urllib.request.Request(
        url, data=body, method="POST",
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read())


def _post_file(path, filepath, name):
    url = f"{API_BASE}/{path}?access_token={GITEE_TOKEN}"
    boundary = "----BLGitee" + str(int(time.time()))
    parts = []
    parts.append(f"--{boundary}\r\n".encode())
    parts.append(
        b'Content-Disposition: form-data; name="name"\r\n\r\n'
        + f"{name}\r\n".encode()
    )
    parts.append(f"--{boundary}\r\n".encode())
    parts.append(
        f'Content-Disposition: form-data; name="file"; filename="{name}"\r\n'.encode()
    )
    parts.append(b"Content-Type: application/octet-stream\r\n\r\n")
    with open(filepath, "rb") as f:
        parts.append(f.read())
    parts.append(f"\r\n--{boundary}--\r\n".encode())
    body = b"".join(parts)

    reader = ProgressReader(body, name)
    req = urllib.request.Request(
        url, data=reader, method="POST",
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
    )
    try:
        with urllib.request.urlopen(req, timeout=600) as resp:
            reader.finish()
            return json.loads(resp.read())
    except Exception:
        sys.stdout.write("\n")
        sys.stdout.flush()
        raise


def _delete(path):
    url = f"{API_BASE}/{path}?access_token={GITEE_TOKEN}"
    req = urllib.request.Request(url, method="DELETE")
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return resp.status
    except urllib.error.HTTPError as e:
        return e.code


def get_or_create_release(tag, name, body):
    """Find an existing release by tag, or create a new one."""
    releases = _get("releases", {"page": 1, "per_page": 100})
    for r in releases:
        if r.get("tag_name") == tag:
            return r
    return _post_json("releases", {
        "tag_name": tag,
        "name": name,
        "body": body,
        "target_commitish": "main",
        "prerelease": False,
    })


def delete_existing_asset(release_id, asset_name):
    release = _get(f"releases/{release_id}")
    for a in release.get("assets", []):
        if a.get("name") == asset_name:
            code = _delete(f"releases/{release_id}/attach_files/{a['id']}")
            if code in (200, 204):
                print(f"  deleted old {asset_name}")
            return


def upload_asset(release_id, filepath, name):
    size = os.path.getsize(filepath)
    print(f"Uploading {name} ({_human_size(size)})...")
    delete_existing_asset(release_id, name)
    result = _post_file(f"releases/{release_id}/attach_files", filepath, name)
    print(f"  done: {result.get('name', name)}")


def main():
    if len(sys.argv) < 4:
        print("usage: upload_to_gitee.py <tag> <release_name> <file>...", file=sys.stderr)
        sys.exit(1)
    tag = sys.argv[1]
    release_name = sys.argv[2]
    files = sys.argv[3:]

    existing = [f for f in files if os.path.isfile(f)]
    if not existing:
        print("No files to upload")
        return

    total_size = sum(os.path.getsize(f) for f in existing)
    print(f"Ensuring release {tag} exists on Gitee...")
    body = os.environ.get("GITEE_RELEASE_BODY") or (
        "Automated build artifacts from CI. The latest desktop "
        "installers are always attached to this release."
    )
    release = get_or_create_release(tag, release_name, body)
    release_id = release["id"]
    print(f"Release id: {release_id}")
    print(f"{len(existing)} files, total {_human_size(total_size)}")

    for i, filepath in enumerate(existing, 1):
        name = os.path.basename(filepath)
        print(f"\n[{i}/{len(existing)}] {name} ({_human_size(os.path.getsize(filepath))})")
        for attempt in range(3):
            try:
                upload_asset(release_id, filepath, name)
                break
            except Exception as e:
                print(f"  attempt {attempt + 1} failed: {e}")
                if attempt < 2:
                    time.sleep(5 * (attempt + 1))
                else:
                    print(f"  FAILED to upload {name}")

    print("\nAll done.")


if __name__ == "__main__":
    main()
