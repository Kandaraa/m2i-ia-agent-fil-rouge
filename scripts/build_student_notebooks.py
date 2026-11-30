#!/usr/bin/env python3
"""
build_student_notebooks.py
--------------------------
Levier "Effort Minimal" pour la formation M2i IA-AGENT (Agents IA - État de l'art et mise en œuvre).

Principe :
  Vous ne maintenez et ne testez QUE les notebooks complets dans `solutions/` (exécutés avec
  leurs outputs sauvegardés). Ce script génère automatiquement en 1 commande :
    1. Les notebooks stagiaires propres dans `notebooks/` :
       - Remplace les blocs `# <<< TODO_START` ... `# TODO_END >>>` par un squelette à trous
         (en préservant exactement l'indentation et la consigne).
       - Insère automatiquement juste sous chaque cellule à trous une cellule Markdown contenant :
           * l'output attendu (extrait automatiquement de l'exécution réelle du notebook solution),
           * un bloc déroulable `<details>` contenant la solution (piste Architect / anti-blocage).
       - Supprime les outputs des cellules de code stagiaires (sauf si `# KEEP_OUTPUT` est présent).
    2. Le tableau des liens "Open in Colab" dans `README.md` (entre les balises dédiées).

Syntaxe des balises à placer dans vos notebooks `solutions/*_SOL.ipynb` :
    # <<< TODO_START : Complétez l'appel à client.models.generate_content avec les tools
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt,
        config=config,
    )
    # TODO_END >>>

Usage :
    python build_student_notebooks.py \
        --solutions-dir solutions \
        --output-dir notebooks \
        --github-user VOTRE_USER_GITHUB \
        --repo-name m2i-ia-agent-fil-rouge \
        --update-readme README.md
"""

import argparse
import copy
import json
import re
from pathlib import Path
from typing import List, Tuple

TODO_START_RE = re.compile(r"^(\s*)#\s*<<<\s*TODO_START(?:\s*:\s*(.*))?\s*$")
TODO_END_RE = re.compile(r"^\s*#\s*TODO_END\s*>>>\s*$")
TRAINER_GUIDE_RE = re.compile(
    r"\n*<!--\s*GUIDE_FORMATEUR_START\s*-->.*?<!--\s*GUIDE_FORMATEUR_END\s*-->\n*",
    re.DOTALL,
)



def extract_stdout_preview(cell: dict, max_lines: int = 18, max_chars: int = 1200) -> str:
    """Extrait un aperçu propre de la sortie texte d'une cellule solution exécutée."""
    chunks: List[str] = []
    for out in cell.get("outputs", []):
        otype = out.get("output_type")
        if otype == "stream" and out.get("name") == "stdout":
            text = "".join(out.get("text", []))
            if text.strip():
                chunks.append(text.strip())
        elif otype in ("execute_result", "display_data"):
            data = out.get("data", {})
            if "text/plain" in data:
                text = "".join(data["text/plain"])
                if text.strip():
                    chunks.append(text.strip())
    if not chunks:
        return ""
    combined = "\n".join(chunks)
    lines = combined.splitlines()
    if len(lines) > max_lines:
        lines = lines[:max_lines] + ["... (sortie tronquée)"]
    result = "\n".join(lines)
    if len(result) > max_chars:
        result = result[:max_chars] + "\n... (sortie tronquée)"
    return result


def transform_code_source(source_lines: List[str]) -> Tuple[List[str], List[str], bool]:
    """
    Remplace chaque bloc `# <<< TODO_START ... # TODO_END >>>` par un squelette à trous.
    Retourne : (nouvelles_lignes, blocs_solution_extraits, a_ete_modifie).
    """
    new_lines: List[str] = []
    solution_blocks: List[str] = []
    in_todo = False
    current_sol: List[str] = []
    modified = False

    for line in source_lines:
        raw = line.rstrip("\n")
        if not in_todo:
            m = TODO_START_RE.match(raw)
            if m:
                in_todo = True
                modified = True
                indent = m.group(1)
                hint = (m.group(2) or "Complétez les lignes ci-dessous").strip()
                new_lines.append(f"{indent}# 🔧 À COMPLÉTER : {hint}\n")
                new_lines.append(f"{indent}# Votre code ici (1 à 3 lignes) :\n")
                new_lines.append(f"{indent}...\n")
                current_sol = []
            else:
                new_lines.append(line)
        else:
            if TODO_END_RE.match(raw):
                in_todo = False
                solution_blocks.append("".join(current_sol).rstrip("\n"))
            else:
                current_sol.append(line)

    if in_todo:
        raise ValueError("Balise '# <<< TODO_START' sans '# TODO_END >>>' correspondante !")

    return new_lines, solution_blocks, modified


def build_helper_markdown_cell(solution_blocks: List[str], expected_output: str) -> dict:
    """Crée une cellule Markdown avec l'output attendu + la solution déroulable."""
    md_parts: List[str] = []
    if expected_output:
        md_parts.append("**🎯 Output attendu (vérification immédiate) :**\n```text\n" + expected_output + "\n```\n")
    if solution_blocks:
        joined_sol = "\n\n# --- bloc suivant ---\n".join(solution_blocks)
        md_parts.append(
            "<details>\n"
            "<summary>💡 <b>Indice / Solution</b> (cliquer uniquement si bloqué &gt; 2 min ou en piste Architect)</summary>\n\n"
            "```python\n"
            + joined_sol
            + "\n```\n"
            "</details>"
        )
    text = "\n".join(md_parts)
    return {
        "cell_type": "markdown",
        "metadata": {"generated_by": "build_student_notebooks.py"},
        "source": [line + "\n" for line in text.splitlines()[:-1]] + ([text.splitlines()[-1]] if text.splitlines() else []),
    }


def convert_notebook(sol_path: Path, out_path: Path) -> dict:
    """Convertit un notebook solution en notebook stagiaire prêt pour Google Colab."""
    nb = json.loads(sol_path.read_text(encoding="utf-8"))
    student_nb = copy.deepcopy(nb)
    new_cells = []
    todo_count = 0

    for cell in student_nb.get("cells", []):
        if cell.get("cell_type") == "code":
            source = cell.get("source", [])
            if isinstance(source, str):
                source = source.splitlines(keepends=True)
            full_src = "".join(source)
            keep_output = "# KEEP_OUTPUT" in full_src
            expected_output = extract_stdout_preview(cell)

            transformed_src, sol_blocks, has_todo = transform_code_source(source)
            cell["source"] = transformed_src
            if not keep_output:
                cell["outputs"] = []
                cell["execution_count"] = None

            new_cells.append(cell)

            if has_todo:
                todo_count += len(sol_blocks)
                new_cells.append(build_helper_markdown_cell(sol_blocks, expected_output))
        else:
            # Supprime les blocs 'GUIDE FORMATEUR' réservés à l'animateur dans la version stagiaire
            if cell.get("cell_type") == "markdown":
                md_raw = "".join(cell.get("source", []))
                md_clean = TRAINER_GUIDE_RE.sub("", md_raw).rstrip()
                if md_clean:
                    lines = md_clean.splitlines()
                    cell["source"] = [l + "\n" for l in lines[:-1]] + [lines[-1]]
                    new_cells.append(cell)
            else:
                new_cells.append(cell)

    student_nb["cells"] = new_cells
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(student_nb, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"solution": sol_path.name, "student": out_path.name, "todo_blocks": todo_count}


def colab_badge(github_user: str, repo_name: str, rel_path: str, label: str = "Open In Colab") -> str:
    url = f"https://colab.research.google.com/github/{github_user}/{repo_name}/blob/main/{rel_path}"
    badge = "https://colab.research.google.com/assets/colab-badge.svg"
    return f"[![{label}]({badge})]({url})"


def update_readme_links(readme_path: Path, generated: List[dict], github_user: str, repo_name: str) -> None:
    """Génère ou met à jour le tableau des liens Open in Colab dans README.md."""
    header = [
        "<!-- COLAB_LINKS_START -->",
        "| Notebook | Version Stagiaire (TP) | Checkpoint / Solution (rattrapage 1 clic) |",
        "| :--- | :--- | :--- |",
    ]
    rows = []
    # Inclure le Smoke Test en première ligne s'il existe
    smoke_rel = "notebooks/00_Smoke_Test_Connectivite.ipynb"
    rows.append(
        f"| `00_Smoke_Test_Connectivite.ipynb` | "
        f"{colab_badge(github_user, repo_name, smoke_rel, 'Smoke Test')} | — |"
    )
    for item in generated:
        stu_rel = f"notebooks/{item['student']}"
        sol_rel = f"solutions/{item['solution']}"
        rows.append(
            f"| `{item['student']}` | "
            f"{colab_badge(github_user, repo_name, stu_rel, 'TP')} | "
            f"{colab_badge(github_user, repo_name, sol_rel, 'Checkpoint')} |"
        )
    footer = ["<!-- COLAB_LINKS_END -->"]
    block = "\n".join(header + rows + footer)

    if readme_path.exists():
        content = readme_path.read_text(encoding="utf-8")
        pattern = re.compile(r"<!-- COLAB_LINKS_START -->.*?<!-- COLAB_LINKS_END -->", re.DOTALL)
        if pattern.search(content):
            content = pattern.sub(block, content)
        else:
            content = content.rstrip() + "\n\n## Accès rapide Google Colab\n\n" + block + "\n"
    else:
        content = (
            "# M2i IA-AGENT — Dépôt Fil Rouge (Assistant Analyste & Opérations Entreprise)\n\n"
            "## Accès rapide Google Colab\n\n" + block + "\n"
        )
    readme_path.write_text(content, encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Génère les notebooks stagiaires depuis solutions/")
    parser.add_argument("--solutions-dir", default="solutions", help="Dossier des notebooks solutions exécutés")
    parser.add_argument("--output-dir", default="notebooks", help="Dossier de sortie des notebooks stagiaires")
    parser.add_argument("--github-user", default="<VOTRE_USER_GITHUB>", help="Identifiant GitHub")
    parser.add_argument("--repo-name", default="m2i-ia-agent-fil-rouge", help="Nom du dépôt GitHub")
    parser.add_argument("--update-readme", default="", help="Chemin vers README.md à mettre à jour (optionnel)")
    args = parser.parse_args()

    sol_dir = Path(args.solutions_dir)
    out_dir = Path(args.output_dir)

    sol_files = sorted(sol_dir.glob("*.ipynb"))
    if not sol_files:
        print(f"⚠️  Aucun fichier .ipynb trouvé dans '{sol_dir}'.")
        return

    results = []
    for sol_path in sol_files:
        student_name = sol_path.name.replace("_SOL.ipynb", ".ipynb")
        out_path = out_dir / student_name
        stats = convert_notebook(sol_path, out_path)
        results.append(stats)
        print(f"✅ {stats['solution']} -> {stats['student']} ({stats['todo_blocks']} bloc(s) TODO générés)")

    if args.update_readme:
        update_readme_links(Path(args.update_readme), results, args.github_user, args.repo_name)
        print(f"📄 Liens Open in Colab mis à jour dans {args.update_readme}")


if __name__ == "__main__":
    main()
