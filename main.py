import sys
from dotenv import load_dotenv

load_dotenv()

from heuristics import analyze_input
from llm_explainer import explain


def format_report(result, explanation):
    lines = []
    lines.append("===== Laporan PhishLens =====")
    lines.append("Input            : " + (result["url"] or result["text"]))
    lines.append("Skor            : " + str(result["score"]) + "/100")
    lines.append("Tingkat         : " + result["level"])
    lines.append("")
    lines.append("Temuan:")
    if result["findings"]:
        for f in result["findings"]:
            lines.append("  - " + f)
    else:
        lines.append("  (tidak ada indikator menarik perhatian)")
    lines.append("")
    lines.append("Penjelasan & Saran:")
    lines.append(explanation)
    return "\n".join(lines)


def process_input(s):
    result = analyze_input(s)
    explanation = explain(result["findings"], url=result["url"], text=result["text"])
    print(format_report(result, explanation))


def prompt_inputs():
    inputs = []
    while True:
        try:
            raw = input("Masukkan URL atau teks pesan (kosong untuk keluar): ")
        except EOFError:
            break
        s = raw.strip()
        if not s:
            break
        inputs.append(s)
    return inputs


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    inputs = argv if argv else prompt_inputs()
    for s in inputs:
        process_input(s)


if __name__ == "__main__":
    main()
