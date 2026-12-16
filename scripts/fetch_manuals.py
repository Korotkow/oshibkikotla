import hashlib
import subprocess
import urllib.request
from pathlib import Path

# Official manuals to mirror into the repository.
# Each entry: (repo_path, source_url, expected_md5).
MANUALS_TO_FETCH = [
    (
        "manuals/baxi-eco-life-manual-ru.pdf",
        "https://service.baxi.ru/info/download-manual?name=ECO+Life++%D0%BA%D0%BE%D1%82%D0%BB%D1%8B+-+%D0%B8%D0%BD%D1%81%D1%82%D1%80%D1%83%D0%BA%D1%86%D0%B8%D1%8F.pdf",
        "5cd4b92ee514613c9e44610cc5af7df2",
    ),
    (
        "manuals/baxi-eco-nova-manual-ru.pdf",
        "https://baxi.ru/upload/iblock/051/c396sjw1q7l08cpt556r74vwbqem219d/ECO-Nova-_posle-06.2025_Bertelli_SIT_-kotly-_-instruktsiya.pdf",
        "f1b6ddd1fc04c6d88d1078ba4e026557",
    ),
]


def download(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        return resp.read()


def run_git(args: list) -> str:
    res = subprocess.run(args, check=True, capture_output=True, text=True)
    return (res.stdout or "") + (res.stderr or "")


def main() -> None:
    changed = []
    for repo_path, url, expected_md5 in MANUALS_TO_FETCH:
        dest = Path(repo_path)
        print(f"[{repo_path}] downloading {url}")
        data = download(url)
        actual_md5 = hashlib.md5(data).hexdigest()
        if actual_md5 != expected_md5:
            raise SystemExit(
                f"[{repo_path}] md5 mismatch: expected {expected_md5}, got {actual_md5}. "
                "The official source may have changed; do NOT commit unverified content."
            )
        if dest.exists() and dest.stat().st_size == len(data):
            existing_md5 = hashlib.md5(dest.read_bytes()).hexdigest()
            if existing_md5 == actual_md5:
                print(f"[{repo_path}] already up to date ({len(data)} bytes)")
                continue
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        print(f"[{repo_path}] saved {len(data)} bytes (md5 {actual_md5})")
        changed.append(repo_path)

    if not changed:
        print("Nothing to commit.")
        return

    run_git(["git", "config", "user.name", "github-actions[bot]"])
    run_git(["git", "config", "user.email", "41898282+github-actions[bot]@users.noreply.github.com"])
    run_git(["git", "add", *changed])
    run_git(["git", "commit", "-m", "[skip ci] Mirror official manuals into repo: " + ", ".join(changed)])
    token = subprocess.run(["printenv", "GITHUB_TOKEN"], capture_output=True, text=True).stdout.strip()
    remote = f"https://x-access-token:{token}@github.com/Korotkow/oshibkikotla.git"
    branch = subprocess.run(["git", "rev-parse", "--abbrev-ref", "HEAD"], capture_output=True, text=True).stdout.strip()
    run_git(["git", "push", remote, f"HEAD:{branch}"])
    print("Pushed:", ", ".join(changed))


if __name__ == "__main__":
    main()
