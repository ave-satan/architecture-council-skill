"""Language-neutral, cross-artifact structural contracts for Architecture Council."""
from __future__ import annotations

import hashlib
import json
import re
import subprocess
import tarfile
import zipfile
from collections import defaultdict
from datetime import datetime
from pathlib import Path, PurePosixPath
from urllib.parse import unquote

PLACEHOLDER_RE = re.compile(r"\{\{[^{}]+\}\}")
LINK_RE = re.compile(r"\[[^\]]*\]\((<[^>]+>|[^)]+)\)")
CORE_ROLES = {"intake_requirements", "domain_architect", "solution_architect", "implementation_maintainability", "arbiter"}
KNOWN_ROLES = CORE_ROLES | {"system_discovery", "solution_space_challenger", "alternative_architect", "red_team", "security_privacy", "performance_reliability", "data_consistency", "operations_observability", "verification_strategist", "evolution_integration"}
RECOMMENDATIONS = {"ACCEPTED", "ACCEPTED_WITH_CONDITIONS", "REWORK_REQUIRED", "REJECTED", "BLOCKED", "ESCALATED"}
HUMAN_STATUSES = {"AWAITING_HUMAN_REVIEW", "CHANGES_REQUESTED", "APPROVED", "REJECTED", "ON_HOLD"}
MATURITIES = {"DESIGN_CANDIDATE", "EVIDENCE_AUTHORIZED", "IMPLEMENTATION_READY", "NOT_READY"}
README_MARKERS = ("summary", "overview", "reading", "documents", "adrs", "interpretation", "next", "implementation")
REQ_PATTERN = r"(?:BR|FR|QA(?:-[A-Z]+)?|INV|CON|TR)-\d{3,}"
PRE_V2_NAMES = {
    "user-scenarios.md": "feature-charter.md",
    "requirements-and-risks.md": "requirements.md",
    "existing-system.md": "current-system.md",
    "system-boundaries.md": "system-context.md",
    "solution-architecture.md": "target-architecture.md",
    "rollout-and-acceptance.md": "delivery-plan.md",
    "work-breakdown.md": "implementation-plan.md",
    "evidence/council-findings.md": "evidence/council-review.md",
}
SECTIONED_FORMATS = {"sectioned-v1", "sectioned-v2"}
COMPACT_ALIASES = {
    "feature-classification.md": "user-scenarios.md",
    "verification-plan.md": "rollout-and-acceptance.md",
    "process-ledger.md": "evidence/council-findings.md",
    "evidence/architecture-options.md": "evidence/council-findings.md",
    "evidence/package-validation.md": "evidence/council-findings.md",
    "human-review.md": "README.md",
}


FRONTMATTER = re.compile(r"\A---[ \t]*\n(.*?)\n---(?:\n|$)", re.S)
ROLE_FIELD = re.compile(r"^selected_roles:[ \t]*([^\n]*)(?:\n[ \t]*-[ \t]+[^\n]+)*", re.M)


def role_field_value(field: str) -> str:
    first, *items = field.splitlines()
    if not items:
        return first.partition(":")[2].strip()
    roles = [item.lstrip().removeprefix("-").strip().strip("\"'") for item in items]
    return json.dumps(roles)


def frontmatter(text: str) -> dict[str, str]:
    match = FRONTMATTER.match(text)
    result = {}
    if match:
        for line in match[1].splitlines():
            pair = re.match(r"^([\w]+):[ \t]*(.*?)\s*$", line)
            if pair:
                value = pair[2]
                if value.startswith('"'):
                    try:
                        value = json.loads(value)
                    except json.JSONDecodeError:
                        value = value.strip('"')
                else:
                    value = value.strip("'")
                result[pair[1]] = str(value)
        roles = ROLE_FIELD.search(match[1])
        if roles:
            result["selected_roles"] = role_field_value(roles[0])
    return result


def package_format(package: Path) -> str:
    path = package / "README.md"
    return frontmatter(path.read_text(encoding="utf-8")).get("package_format", "") if path.is_file() else ""


def compact_package(package: Path) -> bool:
    return package_format(package) in SECTIONED_FORMATS


def artifact_path(package: Path, name: str) -> Path:
    layout = package_format(package)
    if layout in SECTIONED_FORMATS:
        name = COMPACT_ALIASES.get(name, name)
    if layout != "sectioned-v2":
        name = PRE_V2_NAMES.get(name, name)
    return package / name


def text_at(package: Path, name: str) -> str:
    path = artifact_path(package, name)
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def useful(value: str) -> bool:
    return bool(value.strip()) and value.strip().casefold() not in {"tbd", "pending", "none", "—", "-"} and not PLACEHOLDER_RE.search(value)


def mandatory_roles(level: str, context: str) -> set[str]:
    roles = set(CORE_ROLES)
    if level in {"L2", "L3"}:
        roles |= {"solution_space_challenger", "red_team"}
        if context == "brownfield":
            roles.add("system_discovery")
    if level == "L3":
        roles.add("security_privacy")
    return roles


def roles_value(value: str) -> set[str]:
    return {part.strip().strip('"\'') for part in value.strip("[]").split(",") if part.strip() and not PLACEHOLDER_RE.search(part)}


def selected_roles(package: Path, cli_roles=None) -> set[str]:
    # CLI can add a role, never erase requirements recorded in the package.
    stored = roles_value(frontmatter(text_at(package, "process-ledger.md")).get("selected_roles", ""))
    return stored | roles_value(cli_roles or "")


def without_code(text: str) -> str:
    lines, fence = [], None
    for line in text.splitlines(keepends=True):
        block = re.match(r'^ {0,3}(`{3,}|~{3,})(.*)$', line.rstrip('\r\n'))
        if fence:
            if block and block[1][0] == fence[0] and len(block[1]) >= fence[1] and not block[2].strip():
                fence = None
            lines.append('\n' if line.endswith('\n') else '')
        elif block:
            fence = (block[1][0], len(block[1]))
            lines.append('\n' if line.endswith('\n') else '')
        else:
            lines.append(line)
    return ''.join(lines)


def cells(line: str) -> list[str]:
    return [part.strip().replace(r"\|", "|") for part in re.split(r"(?<!\\)\|", line.strip().strip("|"))]


def table(text: str, marker: str | None = None) -> list[list[str]]:
    """Read the first table (after a unique marker when specified), skipping its header."""
    text = without_code(text)
    if marker is not None:
        token = f"<!-- {marker} -->"
        if text.count(token) != 1:
            return []
        text = text.split(token, 1)[1]
    started = False
    rows = []
    for line in text.splitlines():
        if line.lstrip().startswith("|"):
            started = True
            if re.fullmatch(r"\|[\s:|\-]+\|", line.strip()):
                continue
            rows.append(cells(line))
        elif started or line.startswith("<!-- AC:"):
            break
    return rows[1:]


def heading_ids(text: str, pattern: str) -> set[str]:
    return {m[1] for m in re.finditer(r"^#{1,6}\s+[^\n]*?\b(" + pattern + r")\b", without_code(text), re.M)}


def heading_slug(title: str) -> str:
    title = re.sub(r"<!--.*?-->", "", title).strip()
    title = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", title)
    title = re.sub(r"<[^>]*>", "", title).casefold()
    return re.sub(r"[^\w\- ]", "", title).replace(" ", "-")


def markdown_anchors(text: str) -> set[str]:
    text = without_code(text)
    anchors = set(re.findall(r'<a\s+(?:id|name)=["\']([^"\']+)["\']', text))
    occurrences = defaultdict(int)
    for title in re.findall(r"^#{1,6}\s+(.+?)\s*#*\s*$", text, re.M):
        slug = heading_slug(title)
        n = occurrences[slug]
        anchors.add(slug if n == 0 else f"{slug}-{n}")
        occurrences[slug] += 1
    return anchors


def markdown_sections(text: str) -> dict[str, tuple[str, str] | None]:
    """Resolve generated/explicit anchors to their heading and bounded body.

    An explicit anchor immediately before a heading belongs to that section.
    Fenced examples and neighboring contract tables are not section outputs.
    Duplicate explicit anchors are ambiguous, rather than last-write-wins.
    """
    lines = text.splitlines()
    headings, boundaries, pending = [], [], []
    occurrences = defaultdict(int)
    fence = None
    for index, line in enumerate(lines):
        block = re.match(r"^\s*(`{3,}|~{3,})(.*)$", line)
        if fence:
            if block and block[1][0] == fence[0] and len(block[1]) >= fence[1] and not block[2].strip():
                fence = None
            continue
        if block:
            fence = (block[1][0], len(block[1]))
            pending = []
            continue
        anchors = re.findall(r'<a\s+(?:id|name)=["\']([^"\']+)["\'][^>]*>\s*</a>', line)
        heading = re.match(r"^(#{1,6})\s+(.+?)\s*#*\s*$", line)
        if heading:
            title = heading[2]
            slug = heading_slug(title)
            n = occurrences[slug]
            occurrences[slug] += 1
            keys = [slug if n == 0 else f"{slug}-{n}", *[a for _, a in pending], *anchors]
            start = pending[0][0] if pending else index
            headings.append((start, index, len(heading[1]), title, set(keys)))
            pending = []
        elif anchors and not re.sub(r'<a\b[^>]*>\s*</a>', '', line).strip():
            pending.extend((index, anchor) for anchor in anchors)
        elif line.strip():
            pending = []
        if re.match(r"^<!-- (?:AC|SSC):[^>]+ -->", line):
            boundaries.append(index)
    sections = {}
    for start, index, level, title, anchors in headings:
        run_ids = set(re.findall(r'\bRUN-\d{3,}\b', title))
        end = next((s for s, _, depth, next_title, _ in headings if s > index
                    and (depth <= level or set(re.findall(r'\bRUN-\d{3,}\b', next_title)) - run_ids)), len(lines))
        end = min([end, *[b for b in boundaries if index < b < end]])
        body = '\n'.join(lines[index + 1:end])
        for anchor in anchors:
            sections[anchor] = None if anchor in sections else (title, body)
    return sections


def linked_definition(source: Path, raw: str, expected: str, pattern: str) -> bool:
    """The destination heading must define the ID in the link's label."""
    target, fragment, bounds = resolve_link(source, raw)
    if not target.is_file() or target.suffix != '.md':
        return False
    text = target.read_text(encoding='utf-8')
    if fragment:
        section = markdown_sections(text).get(fragment)
        return bool(section and heading_ids('# ' + section[0], pattern) == {expected})
    if bounds:
        text = '\n'.join(text.splitlines()[bounds[0] - 1:bounds[1]])
    return heading_ids(text, pattern) == {expected}


def resolve_link(source: Path, raw: str) -> tuple[Path, str, tuple[int, int] | None]:
    target = unquote(raw.strip().strip("<>"))
    path, _, fragment = target.partition("#")
    line_range = None
    suffix = re.search(r":(\d+)(?:[-:](\d+))?$", path)
    if suffix:
        line_range = (int(suffix[1]), int(suffix[2] or suffix[1]))
        path = path[:suffix.start()]
    elif re.fullmatch(r"L\d+(?:-L?\d+)?", fragment):
        nums = [int(x) for x in re.findall(r"\d+", fragment)]
        line_range = (nums[0], nums[-1])
        fragment = ""
    return ((source.parent / path).resolve() if path else source.resolve(), fragment, line_range)


def link_errors(source: Path, raw: str) -> list[str]:
    target = raw.strip().strip("<>")
    if re.match(r"^[A-Za-z][\w+.-]*://", target) or target.startswith(("mailto:", "data:")):
        return []  # Remote URLs are not fetched by this local validator.
    path, fragment, bounds = resolve_link(source, raw)
    if not path.exists():
        return [f"Неразрешимая ссылка: {raw}"]
    if bounds:
        if not path.is_file() or bounds[0] < 1 or bounds[1] < bounds[0] or bounds[1] > len(path.read_text(encoding="utf-8", errors="replace").splitlines()):
            return [f"Несуществующий диапазон строк: {raw}"]
    if fragment and path.is_file() and path.suffix == ".md":
        if fragment not in markdown_anchors(path.read_text(encoding="utf-8")):
            return [f"Несуществующий раздел: {raw}"]
    return []


def check_links(package, report, template_mode, allow_missing_render):
    compact = compact_package(package)
    for path in package.rglob("*.md"):
        relative = path.relative_to(package)
        metadata = frontmatter(path.read_text(encoding="utf-8"))
        historical = (relative.parts[0] == "adr"
                      and metadata.get("status") in {"SUPERSEDED", "REJECTED"})
        historical = historical or (not compact and relative.parts[0] == "evidence"
                                    and metadata.get("status") == "SUPERSEDED")
        if historical:
            # Historical ADR prose may reference anchors replaced later.
            continue
        for raw in LINK_RE.findall(without_code(path.read_text(encoding="utf-8"))):
            if template_mode and PLACEHOLDER_RE.search(raw):
                continue
            if (template_mode or allow_missing_render) and "diagrams/rendered/" in raw:
                continue
            for error in link_errors(path, raw):
                report.error(f"{path.relative_to(package)}: {error}")


def check_readme(package, language, report, template_mode):
    text = text_at(package, "README.md")
    for marker in README_MARKERS:
        if without_code(text).count(f"<!-- AC:README:{marker} -->") != 1:
            report.error(f"README: отсутствует уникальный marker AC:README:{marker}")
    if template_mode:
        return
    meta = frontmatter(text)
    if meta.get("artifact_language") != language:
        report.error("README: artifact_language не совпадает с --language")
    if meta.get("implementation_start", "NOT_REQUESTED") != "NOT_REQUESTED":
        report.error("README: implementation_start должен быть NOT_REQUESTED")


def is_na(value: str) -> bool:
    if not value.startswith("N/A;"):
        return False
    parts = dict(re.findall(r"(?:^|;)\s*(reason|owner)=([^;]+)", value))
    return all(useful(parts.get(key, "")) for key in ("reason", "owner"))


def check_traceability(package, report, template_mode=False):
    requirements_path = artifact_path(package, "requirements-and-risks.md")
    architecture_path = artifact_path(package, "solution-architecture.md")
    req_text = text_at(package, "requirements-and-risks.md")
    if "<!-- AC:TRACEABILITY -->" not in without_code(req_text):
        report.error("Requirements: отсутствует marker AC:TRACEABILITY")
    if template_mode:
        return
    definitions = heading_ids(req_text, REQ_PATTERN)
    if not definitions:
        report.error("Requirements: отсутствуют определения требований")
    rows = table(req_text, "AC:TRACEABILITY")
    br_ids = {x for x in definitions if x.startswith("BR-")}
    scenarios = heading_ids(text_at(package, "user-scenarios.md"), r"SCN-\d{3,}")
    increments = heading_ids(text_at(package, "rollout-and-acceptance.md"), r"INC-\d{3,}")
    verification_text = text_at(package, "verification-plan.md")
    ver_rows = table(verification_text, "AC:VERIFICATIONS")
    ver_ids = {r[0] for r in ver_rows if r and re.fullmatch(r"VER-\d{3,}", r[0])}
    signal_ids = {r[0] for r in table(verification_text, "AC:SIGNALS") if r and re.fullmatch(r"SIG-\d{3,}", r[0])}
    adrs = {frontmatter(p.read_text()).get("id", "") for p in (package / "adr").glob("*.md")
            if frontmatter(p.read_text()).get("status") not in {"SUPERSEDED", "REJECTED"}}
    observed = set()
    for row in rows:
        if len(row) != 7:
            report.error("Traceability: ожидается 7 колонок")
            continue
        business, req, scenario, arch, inc, ver, signal = row
        linked_req = re.fullmatch(r'\[(' + REQ_PATTERN + r')\]\((<[^>]+>|[^)]+)\)', req)
        if linked_req:
            req = linked_req[1]
            destination, _, _ = resolve_link(requirements_path, linked_req[2])
            if destination != requirements_path.resolve():
                report.error(f'Traceability {req}: Requirement link должен вести в {requirements_path.name}')
            elif not linked_definition(requirements_path, linked_req[2], req, REQ_PATTERN):
                report.error(f'Traceability {req}: ссылка не ведёт на определение этого требования')
        observed.add(req)
        if req not in definitions:
            report.error(f"Traceability: неизвестное требование {req}")
        for i, value in enumerate(row):
            if not useful(value):
                report.error(f"Traceability {req}: пустое обязательное звено {i + 1}")
            if value.startswith("N/A") and (i == 1 or not is_na(value)):
                report.error(f"Traceability {req}: N/A требует reason и owner")
        for label, value, known in (("BR", business, br_ids), ("SCN", scenario, scenarios), ("INC", inc, increments), ("VER", ver, ver_ids), ("SIG", signal, signal_ids)):
            if is_na(value):
                continue
            refs = set(re.findall(r"\b" + label + r"-\d{3,}\b", value))
            if not refs or refs - known:
                report.error(f"Traceability {req}: неизвестная связь {label}: {value}")
        if not is_na(arch):
            links = LINK_RE.findall(arch)
            ids = set(re.findall(r"\bADR-\d{3,}\b", arch))
            if not links and (not ids or ids - adrs):
                report.error(f"Traceability {req}: отсутствует разрешимая архитектура/ADR")
            for link in links:
                path, _, _ = resolve_link(requirements_path, link)
                if path != architecture_path.resolve() and path.parent != (package / "adr").resolve():
                    report.error(f"Traceability {req}: architecture link должен вести к Target или ADR")
                if path.parent == (package / "adr").resolve() and path.is_file():
                    adr_meta = frontmatter(path.read_text())
                    current_revision = frontmatter(text_at(package, "README.md")).get("architecture_revision")
                    if adr_meta.get("status") in {"SUPERSEDED", "REJECTED"} or adr_meta.get("architecture_revision") != current_revision:
                        report.error(f"Traceability {req}: ссылка ведёт к неактуальному ADR")
                for error in link_errors(requirements_path, link):
                    report.error(error)
        if not is_na(ver):
            for vid in re.findall(r"\bVER-\d{3,}\b", ver):
                if not any(r[0] == vid and req in re.findall(REQ_PATTERN, r[1]) for r in ver_rows if len(r) >= 2):
                    report.error(f"Traceability {req}: {vid} не проверяет это требование")
    for req in sorted(definitions - observed):
        report.error(f"Traceability: потеряно требование {req}")


def role_runs(package):
    return table(text_at(package, "process-ledger.md"), "AC:ROLE_RUNS")


def output_reference(package, value):
    links = LINK_RE.findall(value)
    raw = links[0] if len(links) == 1 else value.strip('`')
    if re.match(r"^[A-Za-z][\w+.-]*://", raw):
        return None
    path, fragment, bounds = resolve_link(artifact_path(package, "process-ledger.md"), raw)
    return (path, fragment, bounds) if path.is_relative_to(package.resolve()) and path.is_file() else None


def output_path(package, value):
    reference = output_reference(package, value)
    return reference[0] if reference else None


def section_output(package, run):
    """Bind a section output to the run whose actor/input the ledger records."""
    reference = output_reference(package, run[5])
    if not reference:
        return False
    path, fragment, bounds = reference
    if bounds or path.suffix != '.md':
        return False
    sections = markdown_sections(path.read_text(encoding='utf-8'))
    if fragment:
        section = sections.get(fragment)
    elif path != artifact_path(package, 'process-ledger.md').resolve():
        candidates = {section for section in sections.values() if section
                      and heading_ids('# ' + section[0], r'RUN-\d{3,}') == {run[0]}}
        section = next(iter(candidates)) if len(candidates) == 1 else None
    else:
        return False
    if not section or heading_ids('# ' + section[0], r'RUN-\d{3,}') != {run[0]}:
        return False
    body = re.sub(r'<!--.*?-->|<a\b[^>]*>\s*</a>|^#{1,6}\s+[^\n]*$', '', section[1], flags=re.S | re.M)
    return useful(body)


def waiver_for(package, actor, roles, revision, report):
    for row in table(text_at(package, "process-ledger.md"), "AC:WAIVERS"):
        if len(row) != 7:
            continue
        wid, wa, wr, rev, person, stamp, evidence = row
        if wa != actor or roles_value(wr) != roles or rev != revision:
            continue
        path = output_path(package, evidence)
        try:
            datetime.fromisoformat(stamp.replace("Z", "+00:00"))
        except ValueError:
            continue
        if not useful(wid) or not useful(person) or path is None:
            continue
        meta = frontmatter(path.read_text())
        if (meta.get("status") == "APPROVED" and meta.get("architecture_revision") == revision
                and meta.get("approved_by") == person and meta.get("approved_at") == stamp):
            report.warn(f"WAIVED {wid}: {actor}, {', '.join(sorted(roles))}; человеческое evidence требует ручной проверки")
            return True
    return False


def check_roles(package, roles, report, template_mode):
    if template_mode:
        return
    readme = frontmatter(text_at(package, "README.md"))
    revision = readme.get("architecture_revision", "")
    rows = role_runs(package)
    latest = {}
    actors = defaultdict(set)
    ids = set()
    for row in rows:
        if len(row) != 9 or not all(useful(x) for x in row):
            report.error("Process Ledger: неполная запись Role Runs (9 обязательных колонок)")
            continue
        run, stage, role, actor, input_rev, output, gate, started, completed = row
        if run in ids:
            report.error(f"Role Runs: повторный run_id {run}")
        ids.add(run)
        if role not in KNOWN_ROLES:
            report.error(f"Role Runs: неизвестная роль {role}")
        actors[actor].add(role)
        latest[role] = row
        try:
            start = datetime.fromisoformat(started.replace("Z", "+00:00"))
            end = datetime.fromisoformat(completed.replace("Z", "+00:00"))
            if start.tzinfo is None or end.tzinfo is None or end < start:
                raise ValueError()
        except (ValueError, TypeError):
            report.error(f"Role Runs {run}: неверные Started/Completed")
    compact = compact_package(package)
    coverage = ({row[0]: row for row in table(text_at(package, "process-ledger.md"), "AC:ROLE_COVERAGE") if row}
                if not compact else {})
    for role in sorted(roles):
        if role not in latest:
            report.gate(f"Для выбранной роли нет завершённого запуска: {role}")
            continue
        run = latest[role]
        if run[6] in {"CONDITIONAL_PASS", "REWORK", "BLOCKED"}:
            report.gate(f"Role Runs {run[0]}: последний результат должен быть PASS (указан {run[6]})")
        elif run[6] != "PASS":
            report.error(f"Role Runs {run[0]}: последний результат должен быть PASS")
        path = output_path(package, run[5])
        if path is None or (not compact and not useful(re.sub(r"\A---.*?\n---", "", path.read_text(), count=1, flags=re.S))):
            report.error(f"Role Runs {run[0]}: отсутствует непустой output")
        else:
            meta = frontmatter(path.read_text())
            if meta.get("architecture_revision", meta.get("revision")) != revision:
                report.error(f"Role Runs {run[0]}: output относится к другой revision")
            if role == 'arbiter' and meta.get('council_recommendation') != readme.get('council_recommendation'):
                report.error(f'Role Runs {run[0]}: рекомендация арбитра не совпадает с итогом пакета')
            if compact:
                if not section_output(package, run):
                    report.error(f'Role Runs {run[0]}: нужна непустая секция с заголовком этого run_id')
                if path != artifact_path(package, 'process-ledger.md').resolve():
                    for key, value in (("run_id", run[0]), ("actor_id", run[3]), ("input_revision", run[4])):
                        if key in meta and meta[key] != value:
                            report.error(f'Role Runs {run[0]}: {key} output не совпадает с ledger')
            elif (role in {"arbiter", "red_team", "alternative_architect"}
                                or path.parent.name == "specialist-reviews"):
                for key, value in (("run_id", run[0]), ("actor_id", run[3]), ("input_revision", run[4])):
                    if meta.get(key) != value:
                        report.error(f"Role Runs {run[0]}: {key} output не совпадает с ledger")
        if not compact:
            covered = coverage.get(role, [])
            if len(covered) != 6 or covered[-1] != "COMPLETE" or output_path(package, covered[1]) != path or path is None:
                report.error(f"Role Coverage {role}: нужен COMPLETE с тем же output")
    for actor, actor_roles in actors.items():
        conflict = (("arbiter" in actor_roles or "red_team" in actor_roles) and len(actor_roles) > 1
                    or {"solution_architect", "alternative_architect"} <= actor_roles
                    or {"solution_architect", "solution_space_challenger"} <= actor_roles)
        if conflict and not waiver_for(package, actor, actor_roles, revision, report):
            report.error(f"Actor {actor}: несовместимые роли {sorted(actor_roles)} без действующего waiver")


def check_solution_space_coverage(package, level, report, template_mode):
    if level == "L1":
        return
    text = text_at(package, "evidence/architecture-options.md")
    for marker in ("SSC:MAP", "SSC:FAMILIES", "SSC:CHALLENGE", "SSC:GATE"):
        if without_code(text).count(f"<!-- {marker} -->") != 1:
            report.error(f"Architecture Options: отсутствует уникальный marker {marker}")
    if template_mode:
        return
    meta = frontmatter(text)
    if meta.get("solution_space_coverage") != "PASS":
        report.gate("Solution Space Coverage Gate должен иметь PASS до арбитража")
    if meta.get("missed_solution_family_status") not in {"NONE", "REWORKED"}:
        report.gate("Открытый MISSED_SOLUTION_FAMILY блокирует арбитраж")
    matches = [row for row in role_runs(package) if len(row) == 9 and row[0] == meta.get("coverage_challenger_run_id")]
    if len(matches) != 1 or matches[0][2] != "solution_space_challenger" or matches[0][6] != "PASS":
        report.gate("Coverage: нет завершённого Solution Space Challenger run")
    elif (meta.get("coverage_challenger_actor_id") != matches[0][3]
          or meta.get("coverage_input_revision") != matches[0][4]
          or output_path(package, matches[0][5]) != artifact_path(package, "evidence/architecture-options.md").resolve()
          or compact_package(package) and not section_output(package, matches[0])):
        report.error("Coverage: actor/input/output не совпадают с challenger run")
    families = table(text, "SSC:FAMILIES")
    if not families or any(len(row) != 6 or not all(useful(x) for x in row) for row in families):
        report.error("Coverage: нужны заполненные строки семейств (6 колонок)")
    options = table(text, "AC:OPTIONS")
    if not options:
        report.error("Coverage: отсутствуют варианты AC:OPTIONS")
    else:
        option_ids = set()
        viable = False
        for row in options:
            if (len(row) != 3 or not all(useful(value) for value in row)
                    or not re.fullmatch(r'OPT-[\w.-]+', row[0])
                    or row[2] not in {'VIABLE', 'PLAUSIBLE_PENDING_FEASIBILITY', 'NOT_VIABLE'}):
                report.error('Coverage: AC:OPTIONS требует 3 заполненные колонки, OPT ID и допустимый feasibility')
                continue
            if row[0] in option_ids:
                report.error(f'Coverage: повторный Option ID {row[0]}')
            option_ids.add(row[0])
            viable |= row[2] == 'VIABLE'
        if not viable:
            report.gate("Coverage: нет VIABLE кандидата; используй draft для незавершённого evidence")


def check_approval(row, location, report):
    if len(row) != 3:
        report.error(f"{location}: требуется запись решения владельца для текущей ревизии")
        return
    owner, decision, source = row
    # Keep localized conditions free-form. Match the decision itself, never a word in a quotation or negation.
    outcome = decision.split(" — ", 1)[0].strip('`').casefold()
    if outcome != "approved" and decision.casefold().rstrip(".") not in {"approved", "одобрено", "утверждено"}:
        report.error(f"{location}: последнее решение должно содержать явное APPROVED")
    for label, value in (("автор решения", owner), ("источник", source)):
        value = value.strip('`').casefold()
        if not useful(value) or value in {"ожидается", "нет", "n/a"}:
            report.error(f"{location}: для APPROVED требуется {label}")


def check_status_consistency(package, report, template_mode):
    if template_mode:
        return
    readme = frontmatter(text_at(package, "README.md"))
    revision = readme.get("architecture_revision", "")
    if not useful(revision):
        report.error("README: отсутствует architecture_revision")
    for key, choices in (("council_recommendation", RECOMMENDATIONS), ("human_review_status", HUMAN_STATUSES), ("design_maturity", MATURITIES)):
        if readme.get(key) not in choices:
            report.error(f"README: неизвестное значение {key}")
    if compact_package(package):
        readme_text = text_at(package, "README.md")
        legacy_decision = package / "decision-brief.md"
        human_review_text = readme_text
        if "<!-- AC:HUMAN_REVIEW -->" not in without_code(readme_text) and legacy_decision.is_file():
            human_review_text = legacy_decision.read_text(encoding="utf-8")
        rows = table(human_review_text, "AC:HUMAN_REVIEW")
        if not rows:
            report.error("README: отсутствует запись AC:HUMAN_REVIEW или метка не уникальна")
        elif readme.get("human_review_status") == "APPROVED":
            row = next((r for r in reversed(rows) if len(r) >= 2 and r[1].strip('`') == revision), [])
            check_approval(row[:1] + row[2:], "AC:HUMAN_REVIEW", report)
    elif readme.get("human_review_status") == "APPROVED":
        # The original split format stores the revision in the document header and uses three columns.
        rows = table(text_at(package, "human-review.md"))
        check_approval(rows[-1] if rows else [], "human-review.md", report)
    for path in sorted(package.glob("*.md")) + sorted((package / "adr").glob("*.md")):
        if ".template." in path.name or path.name.endswith("-template.md"):
            continue
        meta = frontmatter(path.read_text())
        if path.parent.name == "adr" and meta.get("status") in {"SUPERSEDED", "REJECTED"}:
            continue
        actual = meta.get("architecture_revision", meta.get("revision"))
        if actual != revision:
            report.error(f"{path.relative_to(package)}: architecture_revision не совпадает с {revision}")
        if "revision" in meta and meta["revision"] != revision:
            report.error(f"{path.name}: конфликт revision и architecture_revision")
        for key in ("council_recommendation", "human_review_status", "design_maturity"):
            required = path.parent == package and (path.name == "README.md" or key == "human_review_status" and path.name == "implementation-handoff.md")
            if (required or key in meta) and meta.get(key) != readme.get(key):
                report.error(f"{path.name}: не совпадает {key}")
        if path.name == "human-review.md" and meta.get("status") != readme.get("human_review_status"):
            report.error("human-review.md: не совпадает human review status")
        requires_boundary = path.name in {"final-decision.md", "implementation-handoff.md"} or (
            path.name in {"README.md", "decision-brief.md"} and "implementation_start" in meta
        )
        if path.parent == package and requires_boundary and meta.get("implementation_start") != "NOT_REQUESTED":
            report.error(f"{path.name}: implementation_start должен быть NOT_REQUESTED")
    for path in (package / "evidence").rglob("*.md"):
        meta = frontmatter(path.read_text())
        if ((not compact_package(package) and meta.get("status") == "SUPERSEDED")
                or path.name == "README.md" or ".template." in path.name):
            continue
        if meta.get("architecture_revision") != revision:
            report.error(f"{path.relative_to(package)}: активный evidence относится к другой revision")
        for field in ("subject_revision",):
            if field in meta and meta[field] != revision:
                report.error(f"{path.name}: не совпадает {field}")


def check_current_validation(package, report, template_mode, review_phase=True,
                             validation_candidate=False):
    if template_mode or not review_phase:
        return
    readme = frontmatter(text_at(package, "README.md"))
    revision = readme.get("architecture_revision", "")
    validation = frontmatter(text_at(package, "evidence/package-validation.md"))
    if validation.get("architecture_revision") != revision:
        report.error("package-validation относится не к текущей revision")
    status_key = "package_validation_status" if compact_package(package) else "status"
    if not validation_candidate and validation.get(status_key) != "PASS":
        report.error("package-validation должен иметь PASS для текущей revision")
    if compact_package(package):
        text = text_at(package, "evidence/package-validation.md")
        rows = table(text, "AC:PACKAGE_VALIDATION")
        if without_code(text).count("<!-- AC:PACKAGE_VALIDATION -->") != 1:
            report.error('Council Review: нужен уникальный marker AC:PACKAGE_VALIDATION')
            return
        if validation_candidate:
            return  # This invocation computes the result; it cannot require that result beforehand.
        if len(rows) != 1:
            report.error("Council Review: нужна ровно одна актуальная строка AC:PACKAGE_VALIDATION")
            return
        row = rows[0]
        if len(row) != 5:
            report.error('AC:PACKAGE_VALIDATION: ожидается 5 заполненных колонок')
            return
        snapshot, errors, gates, warnings, status = row
        snapshot_revision = snapshot.split(';', 1)[0].strip().strip('`')
        snapshot_revision = re.sub(r'^revision\s*=\s*', '', snapshot_revision)
        if not useful(revision) or snapshot_revision != revision:
            report.error('AC:PACKAGE_VALIDATION: Snapshot не относится к текущей revision')
        if not re.fullmatch(r'0+', errors) or not re.fullmatch(r'0+', gates) or status != 'PASS':
            report.error('AC:PACKAGE_VALIDATION: PASS требует ноль Errors, ноль Open gates и Status PASS')
        if not warnings.strip() or PLACEHOLDER_RE.search(warnings):
            report.error('AC:PACKAGE_VALIDATION: заполни Warnings / ручные границы либо укажи None')


def without_validation_record(text):
    """Exclude the not-yet-computed result fields when computing a validation candidate."""
    marker = '<!-- AC:PACKAGE_VALIDATION -->'
    visible = without_code(text)
    if visible.count(marker) != 1:
        return text
    header = FRONTMATTER.match(text)
    if header:
        text = re.sub(r"^package_validation_status:.*$", "package_validation_status: PENDING",
                      header[0], flags=re.M) + text[header.end():]
    lines = text.splitlines(keepends=True)
    marker_line = next(i for i, line in enumerate(visible.splitlines()) if marker in line)
    before, lines = ''.join(lines[:marker_line + 1]), lines[marker_line + 1:]
    kept, started, finished = [], False, False
    for line in lines:
        if not finished and line.lstrip().startswith('|'):
            started = True
            continue
        if started or line.strip() and not line.lstrip().startswith('|'):
            finished = True
        kept.append(line)
    return before + ''.join(kept)


def archive_contains_package(path, report):
    """Inspect member names only; never unpack provider evidence into the workspace."""
    try:
        if path.name.casefold().endswith('.zip'):
            with zipfile.ZipFile(path) as archive:
                names = archive.namelist()
        elif path.name.casefold().endswith(('.tar', '.tar.gz', '.tgz')):
            with tarfile.open(path, 'r:*') as archive:
                names = [member.name for member in archive if member.isfile()]
        else:
            report.warn(f'{path.name}: формат архива не проверен; вручную исключи копию архитектурного пакета')
            return False
    except (OSError, ValueError, zipfile.BadZipFile, tarfile.TarError) as exc:
        report.error(f'{path.name}: нельзя проверить содержимое архива: {exc}')
        return False
    directories = defaultdict(set)
    for name in names:
        member = PurePosixPath(name.replace('\\', '/'))
        directories[str(member.parent)].add(member.name)
    core = {'README.md', 'user-scenarios.md', 'requirements-and-risks.md', 'solution-architecture.md', 'rollout-and-acceptance.md'}
    old_core = {PRE_V2_NAMES.get(name, name) for name in core}
    return any(core <= files or old_core <= files for files in directories.values())


def check_evidence_hygiene(package, report, template_mode=False):
    """Keep current sectioned evidence small, linked and non-archival."""
    if template_mode or not compact_package(package):
        return
    evidence = package / "evidence"
    council = artifact_path(package, "evidence/council-findings.md")
    linked = set()
    if council.is_file():
        for raw in LINK_RE.findall(without_code(council.read_text(encoding="utf-8"))):
            path, _, _ = resolve_link(council, raw)
            linked.add(path)
    archive_suffixes = (".tar", ".tar.gz", ".tgz", ".zip", ".7z")
    for path in package.rglob("*"):
        if path.is_file() and path.name.casefold().endswith(archive_suffixes):
            if not path.is_relative_to(evidence):
                report.error(f'{path.relative_to(package)}: архивы вне evidence запрещены')
            elif path.resolve() in linked and archive_contains_package(path, report):
                report.error(f"{path.relative_to(package)}: архивы пакета запрещены")
    if not evidence.is_dir():
        return
    for path in evidence.rglob("*"):
        if not path.is_file() or path == council or (path.suffix == '.md' and ".template." in path.name):
            continue
        name = path.name.casefold()
        if name == "revision-impact.md":
            report.error("evidence/revision-impact.md запрещён; обновляй текущие документы")
            continue
        text = path.read_text(encoding='utf-8') if path.suffix == '.md' else ''
        meta = frontmatter(text)
        approval = meta.get('status') == 'APPROVED' and useful(meta.get('approved_by', '')) and useful(meta.get('approved_at', ''))
        council_copy = 'selected_roles' in meta or bool(table(text, 'AC:ROLE_RUNS'))
        if name.startswith(("council-review", "council-findings")) and (not approval or council_copy):
            report.error(f"{path.relative_to(package)}: versioned-копии Council Review запрещены")
            continue
        if meta.get("status") == "SUPERSEDED":
            report.error(f"{path.relative_to(package)}: superseded evidence должен оставаться в Git")
            continue
        if path.resolve() not in linked:
            report.error(f"{path.relative_to(package)}: дополнительный evidence не связан из Council Review")


def classification_digest(package, *, charter_text=None, legacy_bytes=False):
    digest = hashlib.sha256()
    for name in ("user-scenarios.md", "requirements-and-risks.md", "existing-system.md", "system-boundaries.md"):
        path = artifact_path(package, name)
        if path.is_file():
            raw = path.read_bytes()
            if compact_package(package) and name == "user-scenarios.md":
                if charter_text is not None:
                    raw = charter_text.encode("utf-8")
                if not legacy_bytes:
                    text = raw.decode("utf-8")
                    header = FRONTMATTER.match(text)
                    if header:
                        def canonical_roles(match):
                            roles = roles_value(role_field_value(match[0]))
                            return "selected_roles: " + json.dumps(sorted(roles))
                        normalized = ROLE_FIELD.sub(canonical_roles, header[1], count=1)
                        text = text[:header.start(1)] + normalized + text[header.end(1):]
                        raw = text.encode("utf-8")
                raw = re.sub(rb"^classification_basis_sha256:.*$", b"classification_basis_sha256:", raw, flags=re.M)
            digest.update(path.name.encode() + b"\0" + raw + b"\0")
    return digest.hexdigest()


def check_classification(package, level, context, roles, report, template_mode):
    if template_mode:
        return
    meta = frontmatter(text_at(package, "feature-classification.md"))
    if meta.get("level") != level or meta.get("context") != context:
        report.error("Classification: --level/--context не совпадают с документом")
    stamp = meta.get("classification_basis_sha256")
    if stamp != classification_digest(package) and stamp != classification_digest(package, legacy_bytes=True):
        report.error("Classification устарела: пересмотри риски/роли и выполни record_classification.py")
    for role in roles - KNOWN_ROLES:
        report.error(f"Неизвестная выбранная роль: {role}")
    for role in mandatory_roles(level, context) - roles:
        report.error(f"Отсутствует обязательная роль профиля: {role}")
    recorded = roles_value(meta.get("selected_roles", ""))
    if recorded != roles:
        report.error("Classification selected_roles не совпадают с ledger/CLI")
    if compact_package(package):
        text = text_at(package, "feature-classification.md")
        if without_code(text).count("<!-- AC:CLASSIFICATION -->") != 1 or not table(text, "AC:CLASSIFICATION"):
            report.error("Feature Charter: отсутствует секция AC:CLASSIFICATION")


def mermaid_blocks(text):
    """Read fenced blocks, ignoring Mermaid examples inside other code fences."""
    fence = None
    body = []
    for number, line in enumerate(text.splitlines(), 1):
        if fence is None:
            match = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line)
            if match:
                fence, language, start = match[1], match[2].strip(), number
                body = []
        elif re.fullmatch(r" {0,3}" + re.escape(fence[0]) + "{" + str(len(fence)) + r",}\s*", line):
            if language == "mermaid":
                yield start, "\n".join(body), True
            fence = None
        else:
            body.append(line)
    if fence is not None and language == "mermaid":
        yield start, "\n".join(body), False


def has_sequence_message(lines):
    """Recognize a sender, an arrow and a recipient before the Mermaid message label."""
    directives = {"note", "participant", "actor", "create", "title", "alt", "else", "opt", "par", "and",
                  "loop", "critical", "option", "break", "box", "rect"}
    for line in lines:
        for statement in line.split(";"):
            route, colon, _ = statement.strip().partition(":")
            if not colon or not route or route.split()[0].casefold() in directives:
                continue
            endpoints = re.split(r"(?:<<)?--?(?:>>?|x|\)|[/\\])", route, maxsplit=1)
            if len(endpoints) == 2 and endpoints[0].strip() and endpoints[1].strip().lstrip("+-").strip():
                return True
    return False


def check_diagrams(package, report, allow_missing_render=False, context="greenfield", level="L2"):
    readme = frontmatter(text_at(package, "README.md"))
    revision = readme.get("architecture_revision")
    per_scenario = readme.get("scenario_diagrams") == "per-scenario"
    target = artifact_path(package, "solution-architecture.md")
    expected_flows = set()
    if per_scenario:
        scenarios = heading_ids(text_at(package, "user-scenarios.md"), r"SCN-\d{3,}")
        expected_flows = {scenario.lower() + "-flow" for scenario in scenarios}
    compact = compact_package(package)
    sources = [(path, 0, path.read_text(), True) for path in package.glob("diagrams/**/*.mmd")]
    for path in package.rglob("*.md"):
        sources.extend((path, line, body, closed) for line, body, closed in mermaid_blocks(path.read_text()))
    found = set()
    seen = set()
    for path, line, text, closed in sources:
        location = str(path.relative_to(package)) + (f":{line}" if line else "")
        meta = frontmatter(path.read_text()) if line else {}
        historical = (path.relative_to(package).parts[0] == 'adr'
                      and meta.get('status') in {'SUPERSEDED', 'REJECTED'})
        historical = historical or (not compact and path.relative_to(package).parts[0] == 'evidence'
                                    and meta.get('status') == 'SUPERSEDED')
        expected_revision = meta.get('architecture_revision') if historical else revision
        if not closed:
            report.error(f"{location}: незакрытый блок mermaid")
        fields = dict(re.findall(r"^\s*%%\s+ac_(\w+):\s*(.+)$", text, re.M))
        content = [s.strip() for s in text.splitlines() if s.strip() and not s.lstrip().startswith("%%")]
        if not content:
            report.error(f"{location}: пустая схема mermaid")
        if fields.get("kind") == "research":
            if not path.relative_to(package).parts[0] == "evidence":
                report.error(f"{location}: ac_kind research разрешён только в evidence; обязательные схемы остаются нормативными")
            elif fields.get("id") or fields.get("normative"):
                report.error(f"{location}: исследовательская схема не должна объявлять ac_id или ac_normative")
            continue
        if fields.get("kind") not in (None, "normative"):
            report.error(f"{location}: неизвестный ac_kind {fields['kind']}")
        required = ("state", "purpose", "scope", "legend", "revision", "normative") + (("id",) if line else ())
        missing = ["ac_" + field for field in required if not fields.get(field)]
        if missing:
            report.error(f"{location}: нет metadata {', '.join(missing)}")
        if line and fields.get("id"):
            key = (str(path.relative_to(package)), fields["id"])
            if key in seen:
                report.error(f"{location}: повторный ac_id {fields['id']}")
            seen.add(key)
            if not historical:
                found.add(key)
            if per_scenario and path == target and re.fullmatch(r"scn-\d{3,}-flow", fields["id"]):
                if fields["id"] not in expected_flows:
                    report.error(f"{location}: у схемы {fields['id']} нет сценария в уставе")
                if fields.get("state") != "target" or content[:1] != ["sequenceDiagram"]:
                    report.error(f"{location}: {fields['id']} требует sequenceDiagram с ac_state: target")
                elif not has_sequence_message(content[1:]):
                    report.error(f"{location}: у {fields['id']} нет сообщения между участниками сценария")
        if historical and not useful(expected_revision or ''):
            report.error(f'{location}: историческая схема требует architecture_revision документа')
        if expected_revision and fields.get("revision") and not PLACEHOLDER_RE.search(expected_revision) and fields["revision"] != expected_revision:
            report.error(f"{location}: revision схемы не совпадает с {'историческим документом' if historical else 'пакетом'}")
        ref = fields.get("normative", "")
        if ref and not PLACEHOLDER_RE.search(ref):
            for error in link_errors(path, ref):
                report.error(f"{location}: {error}")
    for identifier in sorted(expected_flows):
        if (target.name, identifier) not in found:
            report.error(f"{target.name}: отсутствует обязательная схема {identifier}")
    required = [("solution-architecture.md", "target-container", "diagrams/target/container-view.mmd")]
    if not per_scenario:
        required.append(("solution-architecture.md", "key-flow", "diagrams/target/key-flow-sequence.mmd"))
    if context == "brownfield":
        required.append(("existing-system.md", "current-container", "diagrams/current/container-view.mmd"))
    for document, identifier, legacy in required if level in {'L2', 'L3'} else []:
        document = artifact_path(package, document).name
        if (document, identifier) not in found and not (package / legacy).is_file():
            report.error(f"{document}: отсутствует обязательная схема {identifier}")


def check_evidence_locations(package, context, report):
    current = frontmatter(text_at(package, "existing-system.md"))
    for path in [artifact_path(package, "existing-system.md"), *(package / "evidence").rglob("*.md")]:
        if not path.is_file():
            continue
        text = path.read_text()
        if "<!-- AC:CODE_EVIDENCE -->" not in without_code(text):
            continue
        rows = table(text, "AC:CODE_EVIDENCE")
        meta = frontmatter(text)
        if not rows and meta.get("code_evidence_status") == "NOT_APPLICABLE" and useful(meta.get("code_evidence_reason", "")):
            continue
        root = Path(meta.get("repository_root", current.get("repository_root", "")))
        if not root.is_absolute() or not root.is_dir() or not rows:
            report.error(f"{path.name}: code evidence требует repository_root и записи либо обоснованный NOT_APPLICABLE")
            continue
        for row in rows:
            if len(row) != 5:
                report.error(f"{path.name}: code evidence ожидает 5 колонок")
                continue
            claim, filename, revision, start, end = row
            try:
                relative = Path(filename)
                if relative.is_absolute() or ".." in relative.parts:
                    raise ValueError("нужен repo-relative путь")
                if revision.startswith("WORKTREE:"):
                    source = (root / relative).resolve()
                    if not source.is_relative_to(root.resolve()):
                        raise ValueError("source вне repository_root")
                    raw = source.read_bytes()
                    if hashlib.sha256(raw).hexdigest() != revision.removeprefix("WORKTREE:"):
                        raise ValueError("WORKTREE hash изменился")
                else:
                    if not re.fullmatch(r"[a-f0-9]{40}(?:[a-f0-9]{24})?", revision):
                        raise ValueError("нужен полный commit SHA или WORKTREE:sha256")
                    result = subprocess.run(["git", "-C", str(root), "show", "--no-ext-diff", "--no-textconv", f"{revision}:{filename}"], capture_output=True, timeout=10)
                    if result.returncode:
                        raise ValueError("файл отсутствует на указанной revision")
                    raw = result.stdout
                lo, hi = int(start), int(end)
                if not 1 <= lo <= hi <= len(raw.splitlines()):
                    raise ValueError("несуществующий диапазон строк")
            except (ValueError, OSError, subprocess.TimeoutExpired) as error:
                report.error(f"{path.name} {claim}: {error}")
