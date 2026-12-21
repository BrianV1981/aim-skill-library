#!/usr/bin/env python3
"""
Skill library compatibility tests (TDD).

Guards:
- Grok, AGY, OpenCode, Codex CLI, Codex Desktop (Windows 11), and DeepSeek (`dsh`) packs are installable and frontmatter-valid
- No machine-local absolute home paths, personal emails, or private brand slugs in tracked files
- No retired `Escape`-before-`Enter` instructions in `aim-handoff` or skill bodies
- No forbidden POSIX-only constructs (`bwrap`, `tmux`, `/bin/bash`, `./aim`) in `vessels/codex-desktop` skill overrides
- Dual-vessel skills document host tools and dual-OS (`./aim` + `.\aim.cmd` / `joshua_os`) paths
- Registry/manifest/disk/README consistency for library skills
"""
from __future__ import annotations

import hashlib
import os
import re
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    yaml = None

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
VESSELS = ROOT / "vessels"
REGISTRY = ROOT / "registry" / "skills.yaml"
INSTALL = ROOT / "scripts" / "install.sh"

ALL_VESSELS = ("agy", "grok", "opencode", "codex", "codex-desktop", "deepseek")

HOME_ABS_RE = re.compile(r"/home/[A-Za-z0-9._-]+|/Users/[A-Za-z0-9._-]+")
NAME_RE = re.compile(r"^[a-z0-9]([a-z0-9-]{0,62}[a-z0-9])?$")
FRONTMATTER_RE = re.compile(r"^---\n(.*?)\n---\n", re.S)
EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@([A-Za-z0-9.-]+\.[A-Za-z]{2,})\b")

# SHA-256 digests of private vertical/personal handles (hashed so this file stays 100% public-clean).
BLOCKED_TOKEN_SHA256 = frozenset(
    {
        "b79fafb507b743632970498f59e2571be5919bcfa3043b307a051ddf313d529d",
        "88f0113407c40ac3db17a94c955410a7edcbc0b3c795ca5617c6e60f0675fad7",
        "4b423892acbca69f60468015068e6d64f63d51ab20a87d33234da1d3a213bd3f",
        "dc7acf07352d8aa04a8e5979afded5bfbecb169a309cdf0adb6fcf97940610b4",
        "e8ce7f3ce82e7995540d77a86c6643363f3ce2a431d55265fef01fa957eacae6",
        "066b71c3eea054d13aca39883ee2c6bdc4b37eda3ce318c45533f38b4488b9e8",
        "24eedf0a7290e8a71e1d726a53e316e30eeb99096e8ae03325909b5ed2c52883",
        "80dae1dfc5c2ed26cc63c3d2ff9db38961a9d3ec46a4392ff268459d146beb73",
        "c042c37d9ec08c6b5c8e09376ea0404d8a081fd83e8dbe24aa7e7432a651f40e",
    }
)

GROK_FILE_TOOLS = ("search_replace", "write")
AGY_FILE_TOOLS = (
    "replace_file_content",
    "write_to_file",
    "multi_replace_file_content",
)
GROK_IMAGE_TOOLS = ("image_gen",)
AGY_IMAGE_TOOLS = ("generate_image",)


def skill_dirs() -> list[Path]:
    if (ROOT / ".git").exists() and shutil.which("git"):
        proc = subprocess.run(
            ["git", "-C", str(ROOT), "ls-files", "-z", "skills"],
            capture_output=True,
            check=False,
        )
        if proc.returncode == 0 and proc.stdout:
            names: set[str] = set()
            for raw_rel in proc.stdout.decode("utf-8", errors="ignore").split("\0"):
                if not raw_rel:
                    continue
                parts = Path(raw_rel).parts
                if len(parts) >= 2 and parts[0] == "skills" and (SKILLS / parts[1]).is_dir():
                    names.add(parts[1])
            if names:
                return [SKILLS / n for n in sorted(names)]
    return sorted(p for p in SKILLS.iterdir() if p.is_dir())


def tracked_repo_files() -> list[Path]:
    if (ROOT / ".git").exists() and shutil.which("git"):
        proc = subprocess.run(
            ["git", "-C", str(ROOT), "ls-files", "-z"],
            capture_output=True,
            check=False,
        )
        if proc.returncode == 0 and proc.stdout:
            out: list[Path] = []
            for raw_rel in proc.stdout.decode("utf-8", errors="ignore").split("\0"):
                if raw_rel:
                    p = ROOT / raw_rel
                    if p.is_file():
                        out.append(p)
            if out:
                return out
    return [
        p
        for p in ROOT.rglob("*")
        if p.is_file()
        and ".git" not in p.parts
        and "workspace" not in p.parts
        and "__pycache__" not in p.parts
    ]


def parse_frontmatter(text: str) -> dict:
    m = FRONTMATTER_RE.match(text)
    if not m:
        raise AssertionError("missing YAML frontmatter")
    if yaml is None:
        body = m.group(1)
        name_m = re.search(r"^name:\s*(.+)$", body, re.M)
        desc_m = re.search(r"^description:\s*", body, re.M)
        return {
            "name": name_m.group(1).strip().strip("\"'") if name_m else None,
            "description": "present" if desc_m else None,
            "_raw": body,
        }
    data = yaml.safe_load(m.group(1))
    if not isinstance(data, dict):
        raise AssertionError("frontmatter is not a mapping")
    return data


def manifest_ids(vessel: str) -> list[str]:
    path = VESSELS / vessel / "manifest.txt"
    ids: list[str] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        ids.append(line)
    return ids


def load_registry() -> dict:
    text = REGISTRY.read_text(encoding="utf-8")
    if yaml is None:
        raise unittest.SkipTest("PyYAML required for registry tests")
    return yaml.safe_load(text)


class TestFrontmatterAndLayout(unittest.TestCase):
    def test_every_skill_has_valid_frontmatter(self):
        self.assertTrue(skill_dirs(), "no skills found")
        for d in skill_dirs():
            skill_md = d / "SKILL.md"
            self.assertTrue(skill_md.is_file(), f"missing SKILL.md in {d.name}")
            text = skill_md.read_text(encoding="utf-8")
            fm = parse_frontmatter(text)
            name = fm.get("name")
            desc = fm.get("description")
            self.assertTrue(name, f"{d.name}: missing name")
            self.assertTrue(desc, f"{d.name}: missing description")
            self.assertRegex(str(name), NAME_RE, f"{d.name}: invalid name {name!r}")
            self.assertEqual(
                d.name,
                str(name),
                f"dir {d.name!r} must equal frontmatter name {name!r}",
            )
            self.assertRegex(d.name, NAME_RE, f"dir name not skill-safe: {d.name}")

    def test_no_machine_absolute_home_paths(self):
        offenders: list[str] = []
        check_roots = [*skill_dirs(), VESSELS, ROOT / "docs", ROOT / "scripts"]
        for root_entry in check_roots:
            for path in root_entry.rglob("*"):
                if not path.is_file():
                    continue
                if path.suffix not in {".md", ".sh", ".ps1", ".py", ".txt", ".yaml", ".yml"}:
                    continue
                if "__pycache__" in path.parts:
                    continue
                text = path.read_text(encoding="utf-8", errors="replace")
                for i, line in enumerate(text.splitlines(), 1):
                    if re.search(r"/home/<user>|/home/user\b|/home/YOU\b|/Users/you\b|<WindowsUser>|C:\\Users\\<user>", line, re.I):
                        continue
                    if HOME_ABS_RE.search(line) or re.search(r"C:\\Users\\[A-Za-z0-9._-]+", line):
                        offenders.append(f"{path.relative_to(ROOT)}:{i}: {line.strip()}")
        readme_txt = (ROOT / "README.md").read_text(encoding="utf-8")
        for i, line in enumerate(readme_txt.splitlines(), 1):
            if re.search(r"/home/<user>|/home/user\b|/home/YOU\b|/Users/you\b|<WindowsUser>|C:\\Users\\<user>", line, re.I):
                continue
            if HOME_ABS_RE.search(line) or re.search(r"C:\\Users\\[A-Za-z0-9._-]+", line):
                offenders.append(f"README.md:{i}: {line.strip()}")
        self.assertEqual(
            offenders,
            [],
            "machine-local absolute home paths forbidden:\n" + "\n".join(offenders),
        )


class TestRedactionAndAntiPatterns(unittest.TestCase):
    """SKIL-005 guards: zero retired Escape-before-Enter and zero personal/private-brand leaks."""

    def test_no_retired_escape_before_enter_in_handoff_or_skills(self):
        handoff_files = [
            SKILLS / "aim-handoff" / "SKILL.md",
            VESSELS / "agy" / "skills" / "aim-handoff" / "SKILL.md",
            VESSELS / "codex" / "skills" / "aim-handoff" / "SKILL.md",
            VESSELS / "codex-desktop" / "skills" / "aim-handoff" / "SKILL.md",
            VESSELS / "grok" / "skills" / "aim-handoff" / "SKILL.md",
            VESSELS / "opencode" / "skills" / "aim-handoff" / "SKILL.md",
        ]
        for hf in handoff_files:
            self.assertTrue(hf.is_file(), f"missing expected handoff file: {hf.relative_to(ROOT)}")
            body = hf.read_text(encoding="utf-8")
            self.assertIsNone(
                re.search(r"\bescape\b", body, re.I),
                f"{hf.relative_to(ROOT)} still mentions retired Escape key",
            )

        for md_path in [*SKILLS.rglob("SKILL.md"), *VESSELS.rglob("SKILL.md")]:
            body = md_path.read_text(encoding="utf-8")
            self.assertIsNone(
                re.search(r"escape\s*`?\s*then\s*`?enter", body, re.I),
                f"{md_path.relative_to(ROOT)} instructs retired 'Escape then Enter'",
            )

    def test_no_personal_emails_or_private_vertical_brands(self):
        allowed_email_domains = {"example.com", "example.org", "users.noreply.github.com"}
        offenders: list[str] = []

        for fpath in tracked_repo_files():
            rel = str(fpath.relative_to(ROOT))
            txt = fpath.read_text(encoding="utf-8", errors="ignore")

            for m in EMAIL_RE.finditer(txt):
                domain = m.group(1).lower()
                if domain not in allowed_email_domains:
                    offenders.append(f"{rel}: disallowed email domain '{domain}'")
                    break

            for tok in re.findall(r"[A-Za-z0-9]+(?:-[A-Za-z0-9]+)*", txt):
                low = tok.lower()
                candidates = {low, *low.split("-")}
                if any(
                    hashlib.sha256(c.encode("utf-8")).hexdigest() in BLOCKED_TOKEN_SHA256
                    for c in candidates
                    if c
                ):
                    offenders.append(f"{rel}: blocked private slug/handle")
                    break

        self.assertEqual(
            offenders,
            [],
            "unredacted personal emails or private slugs found:\n" + "\n".join(offenders),
        )


class TestDualVesselTools(unittest.TestCase):
    def test_memory_wiki_documents_grok_and_agy_file_tools(self):
        text = (SKILLS / "aim-memory-wiki" / "SKILL.md").read_text(encoding="utf-8")
        for tool in GROK_FILE_TOOLS:
            self.assertIn(tool, text, f"aim-memory-wiki missing Grok tool {tool}")
        self.assertTrue(
            any(t in text for t in AGY_FILE_TOOLS),
            "aim-memory-wiki must still document AGY file tools",
        )

    def test_mega_guide_documents_grok_image_tool(self):
        path = SKILLS / "aim-mega-guide" / "SKILL.md"
        self.assertTrue(path.is_file(), "aim-mega-guide skill missing (rename from .skill)")
        text = path.read_text(encoding="utf-8")
        for tool in GROK_IMAGE_TOOLS:
            self.assertIn(tool, text, f"aim-mega-guide missing Grok image tool {tool}")
        self.assertTrue(
            any(t in text for t in AGY_IMAGE_TOOLS) or "vessel" in text.lower(),
            "aim-mega-guide should dual-document image tools or vessel table",
        )

    def test_mega_article_documents_dual_tools_and_frontmatter(self):
        path = SKILLS / "aim-mega-article" / "SKILL.md"
        self.assertTrue(path.is_file(), "aim-mega-article skill missing")
        text = path.read_text(encoding="utf-8")
        fm = parse_frontmatter(text)
        self.assertEqual(fm.get("name"), "aim-mega-article")
        for tool in GROK_IMAGE_TOOLS:
            self.assertIn(tool, text, f"aim-mega-article missing Grok image tool {tool}")
        self.assertTrue(any(t in text for t in AGY_IMAGE_TOOLS))
        self.assertTrue(any(t in text for t in GROK_FILE_TOOLS))
        self.assertTrue(any(t in text for t in AGY_FILE_TOOLS))
        self.assertIsNone(HOME_ABS_RE.search(text))

    def test_aim_mail_documents_both_skill_install_roots_and_amail_verbs(self):
        path = SKILLS / "aim-mail" / "SKILL.md"
        self.assertTrue(path.is_file(), "canonical skills/aim-mail/SKILL.md required (#35)")
        text = path.read_text(encoding="utf-8")
        fm = parse_frontmatter(text)
        self.assertEqual(fm.get("name"), "aim-mail")
        self.assertIn(".grok/skills/aim-mail", text)
        self.assertIn(".gemini/skills/aim-mail", text)
        self.assertIn(".codex/skills/aim-mail", text)
        for required_token in (
            "A-Mail",
            "amail send",
            "amail inbox",
            "amail read",
            "amail reply",
            "amail ack",
            "amail check",
            "amail wait",
            "install-agy-sidecar",
            "install-hooks",
            "--driver tmux",
            "codex-desktop",
            "mcp__aim_mail__aim_mail",
            "--operator-approved",
            "max_hops=1",
        ):
            self.assertIn(required_token, text)
        self.assertNotIn("tmux_send.sh", text)

    def test_communicate_deprecated_redirect_and_tmux_send_retired(self):
        self.assertFalse(
            (VESSELS / "agy" / "skills" / "aim-communicate").exists(),
            "divergent vessels/agy/skills/aim-communicate override must stay removed (#17/#19/#24/#35)",
        )
        self.assertFalse(
            (SKILLS / "aim-communicate" / "scripts" / "tmux_send.sh").exists(),
            "legacy skills/aim-communicate/scripts/tmux_send.sh must be retired (#35)",
        )
        redirect_text = (SKILLS / "aim-communicate" / "SKILL.md").read_text(encoding="utf-8")
        fm = parse_frontmatter(redirect_text)
        self.assertEqual(fm.get("name"), "aim-communicate")
        self.assertIn("DEPRECATED", redirect_text.upper())
        self.assertIn("aim-mail", redirect_text)
        self.assertIn("amail", redirect_text)
        self.assertNotIn("tmux_send.sh", redirect_text)

        for md_path in [*SKILLS.rglob("SKILL.md"), *VESSELS.rglob("SKILL.md")]:
            body = md_path.read_text(encoding="utf-8")
            self.assertNotIn("tmux_send.sh", body, f"{md_path.relative_to(ROOT)} still references retired tmux_send.sh")
            self.assertNotIn("aim-communicate.md", body, f"{md_path.relative_to(ROOT)} still references scratchpad aim-communicate.md")

        self.assertIn("aim-mailbox", (ROOT / "docs" / "COMPANIONS.md").read_text(encoding="utf-8"))

    def test_calc_documents_both_skill_install_roots(self):
        text = (SKILLS / "aim-calc" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn(".grok/skills", text)
        self.assertIn(".gemini/skills", text)
        self.assertIn(".codex\\skills", text)
        self.assertIn(".agents/skills", text)

    def test_dual_os_powershell_and_joshua_os_modernization(self):
        sessions_txt = (SKILLS / "aim-sessions" / "SKILL.md").read_text(encoding="utf-8")
        for token in ("./aim sessions", r".\aim.cmd sessions", r".\aim.cmd search-sessions", r".\aim.cmd recall"):
            self.assertIn(token, sessions_txt)

        export_txt = (SKILLS / "aim-export-cartridge" / "SKILL.md").read_text(encoding="utf-8")
        for token in ("joshua_os", r"venv\Scripts\python.exe", "$env:TEMP", r".\aim.cmd"):
            self.assertIn(token, export_txt)
        self.assertNotIn("aim-agy_os", export_txt)

        audit_txt = (SKILLS / "aim-audit" / "SKILL.md").read_text(encoding="utf-8")
        for token in (r".\aim.cmd", "functions.apply_patch", "joshua_os"):
            self.assertIn(token, audit_txt)
        self.assertNotIn("aim-agy_os", audit_txt)


class TestBwrapForgeNotStub(unittest.TestCase):
    def test_bwrap_has_runnable_command_shape(self):
        text = (SKILLS / "aim-bwrap-forge" / "SKILL.md").read_text(encoding="utf-8")
        self.assertNotIn("aim-joshua", text)
        self.assertNotIn("bwrap --unshare-all ...", text)
        self.assertIn("bwrap", text)
        self.assertIn("--unshare-all", text)
        self.assertIn("tmux", text)


class TestRegistryAndManifests(unittest.TestCase):
    def test_manifest_skills_exist_on_disk(self):
        for vessel in ALL_VESSELS:
            for sid in manifest_ids(vessel):
                exists = (SKILLS / sid).is_dir() or (VESSELS / vessel / "skills" / sid).is_dir()
                self.assertTrue(
                    exists,
                    f"vessel {vessel} lists {sid} but neither skills/{sid} nor vessels/{vessel}/skills/{sid} exists",
                )

    def test_registry_library_skills_exist_and_cover_manifests(self):
        reg = load_registry()
        library = {
            s["id"]: s for s in reg.get("skills", []) if s.get("type") == "library"
        }
        companions = {
            s["id"]: s for s in reg.get("companions", [])
        }
        on_disk = {d.name for d in skill_dirs()}
        self.assertEqual(
            on_disk - set(library.keys()),
            set(),
            f"on-disk skills missing from registry: {on_disk - set(library.keys())}",
        )
        for sid, meta in library.items():
            self.assertTrue((SKILLS / sid).is_dir(), f"registry id missing on disk: {sid}")
            vessels = set(meta.get("vessels") or [])
            self.assertTrue(vessels, f"{sid}: registry vessels empty")

        for vessel in ALL_VESSELS:
            for sid in manifest_ids(vessel):
                if (SKILLS / sid).is_dir():
                    self.assertIn(sid, library, f"{vessel} manifest skill not in registry: {sid}")
                    self.assertIn(
                        vessel,
                        library[sid].get("vessels") or [],
                        f"{sid}: in {vessel} manifest but registry vessels omit {vessel}",
                    )
                else:
                    self.assertTrue(
                        (VESSELS / vessel / "skills" / sid).is_dir() or sid in companions,
                        f"{vessel} manifest override {sid} missing from vessels/{vessel}/skills/",
                    )

    def test_readme_library_table_covers_all_registered_skills_and_flagship(self):
        reg = load_registry()
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        for s in reg.get("skills", []):
            if s.get("type") == "library":
                sid = s["id"]
                self.assertIn(f"**{sid}**", readme, f"README.md library table omits {sid} (#31)")
        for token in ("deepseek", "codex-desktop", "aim-joshua", "$HOME\\.gemini\\config\\skills"):
            self.assertIn(token, readme)
        self.assertNotIn("Flagship engine: [aim-agy]", readme)

    def test_no_orphan_skill_suffix_dirs(self):
        bad = [d.name for d in skill_dirs() if d.name.endswith(".skill")]
        self.assertEqual(bad, [], f"rename *.skill dirs: {bad}")

    def test_skill_dirs_ignores_untracked_scratch_dirs_inside_git(self):
        untracked = SKILLS / "_tmp_untracked_scratch_skill"
        try:
            untracked.mkdir(exist_ok=True)
            (untracked / "SKILL.md").write_text("untracked scratch", encoding="utf-8")
            discovered = {d.name for d in skill_dirs()}
            self.assertNotIn("_tmp_untracked_scratch_skill", discovered)
        finally:
            if untracked.exists():
                shutil.rmtree(untracked)


class TestInstallSmoke(unittest.TestCase):
    def _install(self, vessel: str, dest: Path) -> str:
        proc = subprocess.run(
            [str(INSTALL), "--vessel", vessel, "--dest", str(dest), "--mode", "copy"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(
            proc.returncode,
            0,
            f"install {vessel} failed:\n{proc.stdout}\n{proc.stderr}",
        )
        self.assertNotIn("SKIP ", proc.stdout, f"install {vessel} skipped skills:\n{proc.stdout}")
        return proc.stdout

    def test_install_grok_and_agy_no_skips(self):
        if os.name == "nt" or not shutil.which("bash"):
            self.skipTest("POSIX bash required for scripts/install.sh")
        with tempfile.TemporaryDirectory() as tmp:
            grok_dest = Path(tmp) / "grok"
            agy_dest = Path(tmp) / "agy"
            self._install("grok", grok_dest)
            self._install("agy", agy_dest)
            for sid in manifest_ids("grok"):
                self.assertTrue((grok_dest / sid / "SKILL.md").is_file(), sid)
            for sid in manifest_ids("agy"):
                self.assertTrue((agy_dest / sid / "SKILL.md").is_file(), sid)
            wiki = (agy_dest / "aim-memory-wiki" / "SKILL.md").read_text(encoding="utf-8")
            self.assertTrue(any(t in wiki for t in AGY_FILE_TOOLS))
            self.assertTrue(any(t in wiki for t in GROK_FILE_TOOLS))

    def test_python_and_powershell_cross_platform_installers(self):
        import sys
        from unittest.mock import patch

        install_py = ROOT / "scripts" / "install.py"
        install_ps1 = ROOT / "scripts" / "install.ps1"
        self.assertTrue(install_py.is_file(), "scripts/install.py required for Windows/cross-platform installs")
        self.assertTrue(install_ps1.is_file(), "scripts/install.ps1 required for Windows PowerShell installs")
        ps1_txt = install_ps1.read_text(encoding="utf-8")
        self.assertIn("install.py", ps1_txt)
        # Regression (#22): never array-splat @("-3") onto py.exe in PowerShell 5.1
        self.assertNotIn("@prefixArgs", ps1_txt)
        self.assertIn(r"$HOME\.gemini\config\skills", ps1_txt)

        with tempfile.TemporaryDirectory() as tmp:
            for vessel in ALL_VESSELS:
                dest = Path(tmp) / f"py-{vessel}"
                proc = subprocess.run(
                    [sys.executable, str(install_py), "--vessel", vessel, "--dest", str(dest), "--mode", "copy"],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(proc.returncode, 0, f"install.py {vessel} failed:\n{proc.stdout}\n{proc.stderr}")
                self.assertNotIn("SKIP ", proc.stdout)
                for sid in manifest_ids(vessel):
                    self.assertTrue((dest / sid / "SKILL.md").is_file(), f"{vessel} missing {sid}")

            scripts_dir = str(ROOT / "scripts")
            if scripts_dir not in sys.path:
                sys.path.insert(0, scripts_dir)
            import install as install_mod

            fallback_dest = Path(tmp) / "win-fallback"
            with patch("os.symlink", side_effect=OSError("WinError 1314: A required privilege is not held")):
                rc = install_mod.main(["--vessel", "codex", "--dest", str(fallback_dest), "--mode", "symlink"])
                self.assertEqual(rc, 0)
                self.assertTrue((fallback_dest / "aim-memory-wiki" / "SKILL.md").is_file())

    def test_opencode_install_generates_slash_command_wrappers_and_preserves_arguments(self):
        import sys

        install_py = ROOT / "scripts" / "install.py"
        with tempfile.TemporaryDirectory() as tmp:
            oc_config = Path(tmp) / ".config" / "opencode"
            skills_dest = oc_config / "skills"
            commands_dest = oc_config / "commands"

            comp_dir = skills_dest / "aim-browser"
            comp_dir.mkdir(parents=True)
            (comp_dir / "SKILL.md").write_text(
                "---\nname: aim-browser\ndescription: Shared Co-Pilot Chromium CDP engine.\n---\n# Browser\n",
                encoding="utf-8",
            )
            commands_dest.mkdir(parents=True)
            (commands_dest / "my-custom.md").write_text(
                "---\ndescription: User command\n---\nCustom $ARGUMENTS\n",
                encoding="utf-8",
            )

            proc = subprocess.run(
                [sys.executable, str(install_py), "--vessel", "opencode", "--dest", str(skills_dest), "--mode", "copy"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, f"opencode install.py failed:\n{proc.stdout}\n{proc.stderr}")

            for sid in [*manifest_ids("opencode"), "aim-browser"]:
                cmd_file = commands_dest / f"{sid}.md"
                self.assertTrue(cmd_file.is_file(), f"missing OpenCode slash wrapper: {cmd_file}")
                body = cmd_file.read_text(encoding="utf-8")
                fm = parse_frontmatter(body)
                self.assertTrue(fm.get("description"), f"{sid}.md missing description frontmatter")
                self.assertIn(f"`{sid}`", body)
                self.assertIn("skill", body.lower())
                self.assertIn("$ARGUMENTS", body, f"{sid}.md must preserve literal $ARGUMENTS")

            generic_aim = commands_dest / "aim.md"
            self.assertTrue(generic_aim.is_file(), "missing generic /aim wrapper commands/aim.md")
            self.assertIn("$ARGUMENTS", generic_aim.read_text(encoding="utf-8"))
            self.assertTrue((commands_dest / "my-custom.md").is_file(), "unrelated user command must be preserved")

            if os.name != "nt" and shutil.which("bash"):
                sh_root = Path(tmp) / "proj" / ".opencode"
                sh_skills = sh_root / "skills"
                sh_cmds = sh_root / "commands"
                sh_proc = subprocess.run(
                    [str(INSTALL), "--vessel", "opencode", "--dest", str(sh_skills), "--mode", "symlink"],
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(sh_proc.returncode, 0, f"opencode install.sh failed:\n{sh_proc.stdout}\n{sh_proc.stderr}")
                self.assertTrue((sh_cmds / "aim-handoff.md").is_file())
                self.assertIn("$ARGUMENTS", (sh_cmds / "aim-handoff.md").read_text(encoding="utf-8"))
                self.assertTrue((sh_cmds / "aim.md").is_file())

    def test_opencode_docs_and_manifest_unify_global_and_project_paths(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        compat = (ROOT / "docs" / "VESSEL_DUAL_COMPAT.md").read_text(encoding="utf-8")
        manifest = (VESSELS / "opencode" / "manifest.txt").read_text(encoding="utf-8")

        self.assertIn(".config/opencode/skills", readme)
        self.assertIn(".opencode/skills", readme)
        self.assertIn(".config/opencode/commands", readme)
        self.assertIn(".config/opencode/skills", compat)
        self.assertIn(".config/opencode/skills", manifest)


class TestDeepSeekVessel(unittest.TestCase):
    """DeepSeek Harness (dsh) vessel: pack contents, alias, docs, and skill contract."""

    def test_dsh_context_skill_is_valid_and_dsh_specific(self):
        d = VESSELS / "deepseek" / "skills" / "aim-dsh-context"
        text = (d / "SKILL.md").read_text(encoding="utf-8")
        fm = parse_frontmatter(text)
        self.assertEqual(fm.get("name"), "aim-dsh-context")
        self.assertEqual(d.name, str(fm.get("name")), "override dir must equal frontmatter name")
        for token in (".dsh/skills", "user-invocable", "subagent", "search_lancedb", "pwsh"):
            self.assertIn(token, text, f"aim-dsh-context missing DSH fact: {token}")

    def test_deepseek_manifest_is_cross_platform_pack(self):
        ids = manifest_ids("deepseek")
        self.assertIn("aim-handoff", ids)
        self.assertIn("aim-dsh-context", ids)
        for excluded in ("aim-grok-context", "aim-rename-session", "aim-bwrap-forge"):
            self.assertNotIn(excluded, ids, f"{excluded} must not ship in the DSH pack")
        for sid in ids:
            self.assertTrue(
                (SKILLS / sid).is_dir() or (VESSELS / "deepseek" / "skills" / sid).is_dir(),
                f"deepseek manifest lists {sid} but no skill body exists",
            )

    def test_dsh_alias_resolves_to_deepseek(self):
        import sys

        scripts_dir = str(ROOT / "scripts")
        if scripts_dir not in sys.path:
            sys.path.insert(0, scripts_dir)
        import install as install_mod

        self.assertEqual(install_mod.normalize_vessel("dsh"), "deepseek")
        self.assertEqual(install_mod.normalize_vessel("DeepSeek"), "deepseek")
        self.assertEqual(install_mod.normalize_vessel("agy"), "agy")

    def test_installers_accept_deepseek(self):
        ps1 = (ROOT / "scripts" / "install.ps1").read_text(encoding="utf-8")
        sh = (ROOT / "scripts" / "install.sh").read_text(encoding="utf-8")
        self.assertIn('"deepseek"', ps1)
        self.assertIn("deepseek", sh)
        self.assertIn("deepseek", (ROOT / "scripts" / "install.py").read_text(encoding="utf-8"))

    def test_docs_document_dsh_roots(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        compat = (ROOT / "docs" / "VESSEL_DUAL_COMPAT.md").read_text(encoding="utf-8")
        for token in (".dsh/skills", "$DSH_HOME", "aim-dsh-context"):
            self.assertIn(token, readme)
        self.assertIn("DeepSeek", compat)
        self.assertIn(".dsh/skills", compat)


class TestCodexDesktopVessel(unittest.TestCase):
    """SKIL-004: Windows 11 OpenAI Codex Desktop (`codex-desktop`) pack, overrides, scope & docs."""

    def test_codex_desktop_manifest_and_exclusions(self):
        ids = manifest_ids("codex-desktop")
        expected = [
            "aim-mail",
            "aim-communicate",
            "aim-calc",
            "aim-memory-search",
            "aim-list-sessions",
            "aim-export-cartridge",
            "aim-memory-wiki",
            "aim-handoff",
            "aim-sessions",
            "aim-audit",
            "aim-static-site",
            "aim-codex-context",
        ]
        self.assertEqual(ids, expected)
        for excluded in ("aim-bwrap-forge", "aim-grok-context", "aim-rename-session"):
            self.assertNotIn(excluded, ids)

    def test_codex_context_and_windows_handoff_contracts(self):
        ctx_dir = VESSELS / "codex-desktop" / "skills" / "aim-codex-context"
        ctx_txt = (ctx_dir / "SKILL.md").read_text(encoding="utf-8")
        fm_ctx = parse_frontmatter(ctx_txt)
        self.assertEqual(fm_ctx.get("name"), "aim-codex-context")
        self.assertEqual(ctx_dir.name, str(fm_ctx.get("name")))
        for token in (
            r"%USERPROFILE%\.codex\skills",
            r".codex\skills",
            r".agents\skills",
            "$aim-",
            "mcp__aim_mail__aim_mail",
            "functions.exec_command",
            "functions.apply_patch",
            ".sandbox",
            r".\aim.cmd",
            "9009",
            "search_lancedb",
        ):
            self.assertIn(token, ctx_txt, f"aim-codex-context missing live Win11 fact: {token}")

        ho_dir = VESSELS / "codex-desktop" / "skills" / "aim-handoff"
        ho_txt = (ho_dir / "SKILL.md").read_text(encoding="utf-8")
        fm_ho = parse_frontmatter(ho_txt)
        self.assertEqual(fm_ho.get("name"), "aim-handoff")
        for token in (
            r".\aim.cmd",
            "codex-blackbox",
            "functions.apply_patch",
            "mcp__aim_mail__aim_mail",
            "git push origin main",
        ):
            self.assertIn(token, ho_txt, f"codex-desktop aim-handoff missing Windows fact: {token}")

    def test_forbidden_posix_constructs_absent_from_codex_desktop_overrides_and_install(self):
        import sys

        forbidden_re = re.compile(r"\bbwrap\b|\btmux\b|/bin/bash|(?<![A-Za-z0-9_])\.\/aim\b")
        for md_path in (VESSELS / "codex-desktop" / "skills").rglob("SKILL.md"):
            body = md_path.read_text(encoding="utf-8")
            m = forbidden_re.search(body)
            self.assertIsNone(
                m,
                f"{md_path.relative_to(ROOT)} contains forbidden POSIX token {m.group(0)!r}" if m else "",
            )

        install_py = ROOT / "scripts" / "install.py"
        with tempfile.TemporaryDirectory() as tmp:
            fake_codex_skills = Path(tmp) / ".codex" / "skills"
            # Pre-seed internal `.system` (must be preserved) and stale `aim-bwrap-forge` (must be pruned)
            (fake_codex_skills / ".system").mkdir(parents=True)
            (fake_codex_skills / ".system" / "marker.txt").write_text("keep", encoding="utf-8")
            (fake_codex_skills / "aim-bwrap-forge").mkdir(parents=True)
            (fake_codex_skills / "aim-bwrap-forge" / "SKILL.md").write_text("stale", encoding="utf-8")

            proc = subprocess.run(
                [
                    sys.executable,
                    str(install_py),
                    "--vessel",
                    "codex-win",
                    "--dest",
                    str(fake_codex_skills),
                    "--mode",
                    "copy",
                ],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, f"{proc.stdout}\n{proc.stderr}")
            self.assertIn("Hint (Codex Desktop):", proc.stdout)
            self.assertTrue((fake_codex_skills / ".system" / "marker.txt").is_file(), ".system must be preserved")
            self.assertFalse((fake_codex_skills / "aim-bwrap-forge").exists(), "stale aim-bwrap-forge must be cleaned")
            self.assertTrue((fake_codex_skills / "aim-codex-context" / "SKILL.md").is_file())
            installed_handoff = (fake_codex_skills / "aim-handoff" / "SKILL.md").read_text(encoding="utf-8")
            self.assertIsNone(forbidden_re.search(installed_handoff))

    def test_codex_desktop_aliases_scope_resolution_and_docs(self):
        import sys

        scripts_dir = str(ROOT / "scripts")
        if scripts_dir not in sys.path:
            sys.path.insert(0, scripts_dir)
        import install as install_mod

        self.assertEqual(install_mod.normalize_vessel("codex-desktop"), "codex-desktop")
        self.assertEqual(install_mod.normalize_vessel("codex-win"), "codex-desktop")
        self.assertEqual(install_mod.normalize_vessel("codex-app"), "codex-desktop")

        with tempfile.TemporaryDirectory() as tmp:
            fake_home = Path(tmp) / "home"
            fake_proj = Path(tmp) / "proj"
            fake_home.mkdir()
            fake_proj.mkdir()

            self.assertEqual(
                install_mod.resolve_default_dest("codex-desktop", "user", home=fake_home, cwd=fake_proj),
                fake_home / ".codex" / "skills",
            )
            self.assertEqual(
                install_mod.resolve_default_dest("codex-desktop", "project", home=fake_home, cwd=fake_proj),
                fake_proj / ".agents" / "skills",
            )

            env = os.environ.copy()
            env["HOME"] = str(fake_home)
            env["USERPROFILE"] = str(fake_home)
            proc_user = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "install.py"), "--vessel", "codex-desktop", "--scope", "User", "--mode", "copy"],
                cwd=str(fake_proj),
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc_user.returncode, 0, f"{proc_user.stdout}\n{proc_user.stderr}")
            self.assertTrue((fake_home / ".codex" / "skills" / "aim-codex-context" / "SKILL.md").is_file())

            proc_proj = subprocess.run(
                [sys.executable, str(ROOT / "scripts" / "install.py"), "--vessel", "codex-app", "--scope", "Project", "--mode", "copy"],
                cwd=str(fake_proj),
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc_proj.returncode, 0, f"{proc_proj.stdout}\n{proc_proj.stderr}")
            self.assertTrue((fake_proj / ".agents" / "skills" / "aim-codex-context" / "SKILL.md").is_file())

        codex_doc = ROOT / "docs" / "CODEX_WINDOWS.md"
        self.assertTrue(codex_doc.is_file(), "docs/CODEX_WINDOWS.md required")
        doc_txt = codex_doc.read_text(encoding="utf-8")
        for token in ("codex-desktop", "mcp__aim_mail__aim_mail", "functions.apply_patch", r".\aim.cmd", "9009"):
            self.assertIn(token, doc_txt)


class TestPolicyDoc(unittest.TestCase):
    def test_dual_compat_policy_exists(self):
        path = ROOT / "docs" / "VESSEL_DUAL_COMPAT.md"
        self.assertTrue(path.is_file(), "docs/VESSEL_DUAL_COMPAT.md required")
        text = path.read_text(encoding="utf-8")
        self.assertIn("AGY", text)
        self.assertIn("Grok", text)
        self.assertIn("Codex Desktop", text)
        self.assertIn("dual", text.lower())


if __name__ == "__main__":
    unittest.main()
