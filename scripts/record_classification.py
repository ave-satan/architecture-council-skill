#!/usr/bin/env python3
"""Record the input digest after the Council has rechecked classification and roles."""
import argparse
import json
import re
from pathlib import Path
from package_contract import FRONTMATTER, ROLE_FIELD, roles_value, artifact_path, classification_digest, frontmatter, mandatory_roles, selected_roles


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path)
    args = parser.parse_args()
    package = args.package.resolve()
    path = artifact_path(package, "feature-classification.md")
    text = path.read_text(encoding="utf-8")
    meta = frontmatter(text)
    level, context = meta.get("level"), meta.get("context")
    if level not in {"L1", "L2", "L3"} or context not in {"greenfield", "brownfield"}:
        parser.error("Сначала заполни level и context в Classification")
    roles = selected_roles(package)
    if mandatory_roles(level, context) - roles:
        parser.error("В ledger отсутствуют обязательные роли нового профиля")
    if not all(artifact_path(package, name).is_file() for name in ("user-scenarios.md", "requirements-and-risks.md", "existing-system.md" if context == "brownfield" else "system-boundaries.md")):
        parser.error("Отсутствуют входы классификации")
    header = FRONTMATTER.match(text)
    fields = header[1]
    if roles_value(meta.get("selected_roles", "")) != roles:
        replacement = "selected_roles: " + json.dumps(sorted(roles))
        if ROLE_FIELD.search(fields):
            fields = ROLE_FIELD.sub(replacement, fields, count=1)
        else:
            fields += "\n" + replacement
    stamp_field = re.compile(r"^classification_basis_sha256:.*$", re.M)
    if not stamp_field.search(fields):
        fields += "\nclassification_basis_sha256:"
    def with_fields(value):
        return text[:header.start(1)] + value + text[header.end(1):]
    digest = classification_digest(package, charter_text=with_fields(fields))
    fields = stamp_field.sub("classification_basis_sha256: " + digest, fields, count=1)
    text = with_fields(fields)
    path.write_text(text, encoding="utf-8")
    print("Зафиксированы входы Classification. Команда не оценивает риск и не утверждает решение за человека.")


if __name__ == "__main__":
    main()
