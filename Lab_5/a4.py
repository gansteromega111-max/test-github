from collections import Counter
from pathlib import Path


def decode_rle(seq: str) -> str:
    decoded = []
    i = 0
    n = len(seq)
    while i < n:
        if seq[i].isdigit():
            count = int(seq[i])
            i += 1
            if i < n:
                decoded.append(seq[i] * count)
                i += 1
        else:
            decoded.append(seq[i])
            i += 1
    return "".join(decoded)


def load_sequences(filepath: Path) -> list[dict]:
    records = []
    with filepath.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\r\n")
            if not line.strip():
                continue
            parts = line.split("\t")
            if len(parts) >= 3:
                protein = parts[0].strip()
                organism = parts[1].strip()
                raw_seq = parts[2].strip()
                records.append({
                    "protein": protein,
                    "organism": organism,
                    "seq": decode_rle(raw_seq),
                })
    return records


def load_commands(filepath: Path) -> list[list[str]]:
    commands = []
    with filepath.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.rstrip("\r\n")
            if not line.strip():
                continue
            parts = [p.strip() for p in line.split("\t")]
            commands.append(parts)
    return commands


def op_search(records: list[dict], target_seq: str) -> list[str]:
    query = decode_rle(target_seq)
    matches = [r for r in records if query in r["seq"]]
    lines = ["organism", "protein"]
    if not matches:
        lines.append("NOT FOUND")
    else:
        for r in matches:
            lines.append(r["organism"])
            lines.append(r["protein"])
    return lines


def find_protein_seq(records: list[dict], protein_name: str) -> str | None:
    for r in records:
        if r["protein"] == protein_name:
            return r["seq"]
    return None


def op_diff(records: list[dict], prot1: str, prot2: str) -> list[str]:
    seq1 = find_protein_seq(records, prot1)
    seq2 = find_protein_seq(records, prot2)

    missing = []
    if seq1 is None:
        missing.append(prot1)
    if seq2 is None:
        missing.append(prot2)

    lines = ["amino-acids difference:"]
    if missing:
        lines.append(f"MISSING: {', '.join(missing)}")
        return lines

    min_len = min(len(seq1), len(seq2))
    diffs = sum(1 for i in range(min_len) if seq1[i] != seq2[i])
    diffs += abs(len(seq1) - len(seq2))
    lines.append(str(diffs))
    return lines


def op_mode(records: list[dict], prot_name: str) -> list[str]:
    seq = find_protein_seq(records, prot_name)
    lines = ["amino-acid occurs:"]
    if seq is None:
        lines.append(f"MISSING: {prot_name}")
        return lines

    counts = Counter(seq)
    best_aa, best_count = min(counts.items(), key=lambda item: (-item[1], item[0]))
    lines.append(best_aa)
    lines.append(str(best_count))
    return lines


def process_commands(records: list[dict], commands: list[list[str]]) -> list[str]:
    output_lines = []
    sep = "-" * 40

    for idx, cmd in enumerate(commands, start=1):
        num_str = f"{idx:03d}"
        op = cmd[0]
        output_lines.append(sep)

        if op == "search" and len(cmd) >= 2:
            output_lines.append(f"{num_str} search {cmd[1]}")
            output_lines.extend(op_search(records, cmd[1]))
        elif op == "diff" and len(cmd) >= 3:
            output_lines.append(f"{num_str} diff {cmd[1]} {cmd[2]}")
            output_lines.extend(op_diff(records, cmd[1], cmd[2]))
        elif op == "mode" and len(cmd) >= 2:
            output_lines.append(f"{num_str} mode {cmd[1]}")
            output_lines.extend(op_mode(records, cmd[1]))
        else:
            output_lines.append(f"{num_str} {' '.join(cmd)}")
            output_lines.append("UNKNOWN COMMAND")

    return output_lines


def run_genetic_analysis(seq_file: Path, cmd_file: Path, out_file: Path, author_name: str) -> None:
    records = load_sequences(seq_file)
    commands = load_commands(cmd_file)
    body_lines = process_commands(records, commands)

    final_lines = [author_name, "Генетический поиск"] + body_lines
    out_file.write_text("\n".join(final_lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    base_dir = Path(__file__).parent
    run_genetic_analysis(
        seq_file=base_dir / "sequences.0.txt",
        cmd_file=base_dir / "commands.0.txt",
        out_file=base_dir / "genedata.txt",
        author_name="Якимчик Даниель",
    )