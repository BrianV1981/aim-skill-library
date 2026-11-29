#!/usr/bin/env python3
"""
Skill library compatibility tests (TDD).

Guards:
- Grok vessel pack is installable and frontmatter-valid
- AGY vessel pack remains installable
- No machine-local absolute home paths in skill bodies
- Dual-vessel skills document both Grok and AGY tools where required
- Registry/manifest/disk consistency for library skills
"""
from __future__ import annotations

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

HOME_ABS_RE = re.compile(r"/home/[A-Za-z0-9._-]+|/Users/[A-Za-z0-9._-]+")
NAME_RE = re.compile(r"^[a-z0-9]([a-z0-9-]{0,62}[a-z0-9])?$")
FRONTMATTER_RE = re.compile(r"^---\n(.*?)\n---\n", re.S)

# Skills that must document both hosts' file/image tools (dual body strategy).
DUAL_FILE_EDIT_SKILLS = {"aim-memory-wiki"}
DUAL_IMAGE_SKILLS = {"aim-mega-guide"}

GROK_FILE_TOOLS = ("search_replace", "write")
AGY_FILE_TOOLS = (
    "replace_file_content",
    "write_to_file",
    "multi_replace_file_content",
)
GROK_IMAGE_TOOLS = ("image_gen",)
# AGY / other hosts may use generate_image; keep if present for dual docs.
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


def parse_frontmatter(text: str) -> dict:
    m = FRONTMATTER_RE.match(text)
    if not m:
        raise AssertionError("missing YAML frontmatter")
    if yaml is None:
        # Minimal fallback: name + description presence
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
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        ids.append(line)
    return ids


def load_registry() -> dict:
    text = REGISTRY.read_text()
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
            # Directory name should match skill name (no .skill suffix dirs).
            self.assertEqual(
                d.name,
                str(name),
                f"dir {d.name!r} must equal frontmatter name {name!r}",
            )
            self.assertRegex(d.name, NAME_RE, f"dir name not skill-safe: {d.name}")

    def test_no_machine_absolute_home_paths(self):
        offenders: list[str] = []
        check_roots = [*skill_dirs(), VESSELS]
        for skill_dir in check_roots:
            for path in skill_dir.rglob("*"):
                if not path.is_file():
                    continue
                if path.suffix not in {".md", ".sh", ".py", ".txt", ".yaml", ".yml"}:
                    continue
                if "__pycache__" in path.parts:
                    continue
                text = path.read_text(encoding="utf-8", errors="replace")
                for i, line in enumerate(text.splitlines(), 1):
                    # Allow example placeholders that are clearly non-machine
                    if re.search(r"/home/user\b|/home/YOU\b|/Users/you\b", line, re.I):
                        continue
                    if HOME_ABS_RE.search(line) or re.search(r"C:\\Users\\[A-Za-z0-9._-]+", line):
                        offenders.append(f"{path.relative_to(ROOT)}:{i}: {line.strip()}")
        self.assertEqual(
            offenders,
            [],
            "machine-local absolute home paths forbidden:\n" + "\n".join(offenders),
        )


class TestDualVesselTools(unittest.TestCase):
    def test_memory_wiki_documents_grok_and_agy_file_tools(self):
        text = (SKILLS / "aim-memory-wiki" / "SKILL.md").read_text(encoding="utf-8")
        for tool in GROK_FILE_TOOLS:
            self.assertIn(tool, text, f"aim-memory-wiki missing Grok tool {tool}")
        # Preserve AGY compatibility: at least one AGY tool must remain documented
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
        # Dual: keep or mention AGY/other generate_image when applicable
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

        # Ensure zero active tmux_send.sh or aim-communicate.md instructions across all skills & vessel overrides
        for md_path in [*SKILLS.rglob("SKILL.md"), *VESSELS.rglob("SKILL.md")]:
            body = md_path.read_text(encoding="utf-8")
            self.assertNotIn("tmux_send.sh", body, f"{md_path.relative_to(ROOT)} still references retired tmux_send.sh")
            self.assertNotIn("aim-communicate.md", body, f"{md_path.relative_to(ROOT)} still references scratchpad aim-communicate.md")

        self.assertIn("aim-mailbox", (ROOT / "docs" / "COMPANIONS.md").read_text(encoding="utf-8"))

    def test_calc_documents_both_skill_install_roots(self):
        text = (SKILLS / "aim-calc" / "SKILL.md").read_text(encoding="utf-8")
        self.assertIn(".grok/skills", text)
        self.assertIn(".gemini/skills", text)


class TestBwrapForgeNotStub(unittest.TestCase):
    def test_bwrap_has_runnable_command_shape(self):
        text = (SKILLS / "aim-bwrap-forge" / "SKILL.md").read_text(encoding="utf-8")
        self.assertNotIn("aim-joshua", text)
        self.assertNotIn("bwrap --unshare-all ...", text)
        # Must include concrete bwrap invocation pieces
        self.assertIn("bwrap", text)
        self.assertIn("--unshare-all", text)
        self.assertIn("tmux", text)


class TestRegistryAndManifests(unittest.TestCase):
    def test_manifest_skills_exist_on_disk(self):
        for vessel in ("agy", "grok", "opencode", "codex", "deepseek"):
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
        # Every on-disk skill (except optional orphans we ban) must be registered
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

        for vessel in ("agy", "grok", "opencode", "codex", "deepseek"):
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
        import os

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
            # AGY pack must not lose wiki dual tools after install copy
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
        self.assertIn("install.py", install_ps1.read_text(encoding="utf-8"))

        with tempfile.TemporaryDirectory() as tmp:
            for vessel in ("agy", "grok", "opencode", "codex", "deepseek"):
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

            # Verify Windows unprivileged symlink OSError gracefully falls back to copy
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
        import os
        import sys

        install_py = ROOT / "scripts" / "install.py"
        with tempfile.TemporaryDirectory() as tmp:
            oc_config = Path(tmp) / ".config" / "opencode"
            skills_dest = oc_config / "skills"
            commands_dest = oc_config / "commands"

            # Pre-seed a companion skill (e.g. aim-browser) and a user custom command to ensure
            # companion skills get wrappers too while unrelated user commands are preserved.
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

            # Also verify POSIX install.sh generates the same wrappers when bash is available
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

        # Both global (~/.config/opencode/skills) and project-local (.opencode/skills) + commands/ must be documented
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


class TestPolicyDoc(unittest.TestCase):
    def test_dual_compat_policy_exists(self):
        path = ROOT / "docs" / "VESSEL_DUAL_COMPAT.md"
        self.assertTrue(path.is_file(), "docs/VESSEL_DUAL_COMPAT.md required")
        text = path.read_text(encoding="utf-8")
        self.assertIn("AGY", text)
        self.assertIn("Grok", text)
        self.assertIn("dual", text.lower())


if __name__ == "__main__":
    unittest.main()
