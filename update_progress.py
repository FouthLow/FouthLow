import argparse
import re
from pathlib import Path

SVG_PATH = Path("assets/project-progress.svg")
MAX_BAR_WIDTH = 842.0


def update_svg(progress: float, project_name: str | None = None, svg_path: Path = SVG_PATH) -> None:
    if not (0 <= progress <= 100):
        raise ValueError("Progress harus berada di rentang 0 sampai 100.")

    if not svg_path.exists():
        raise FileNotFoundError(f"File tidak ditemukan: {svg_path}")

    content = svg_path.read_text(encoding="utf-8")

    # Format teks persentase (hilangkan .0 jika bilangan bulat)
    pct_str = f"{int(progress)}%" if progress.is_integer() else f"{progress}%"

    # Hitung lebar bar (maksimal 842px)
    bar_width = 0 if progress <= 0 else max(2, round((progress / 100.0) * MAX_BAR_WIDTH))

    # 1. Update lebar bar pada 3 <rect> di dalam bar utama (x="4", y="24")
    bar_colors = {"#e5e5e5", "#ffffff", "#a3a3a3"}
    rect_tag_pattern = re.compile(r"<rect\b[^>]*?/>")
    count = 0

    def replace_bar_width(match: re.Match[str]) -> str:
        nonlocal count
        tag = match.group(0)
        if not re.search(r'\bx="4"', tag) or not re.search(r'\by="24"', tag):
            return tag
        fill_match = re.search(r'\bfill="([^"]+)"', tag)
        if not fill_match or fill_match.group(1).lower() not in bar_colors:
            return tag
        width_match = re.search(r'\bwidth="\d+"', tag)
        if not width_match:
            return tag
        count += 1
        return tag[: width_match.start()] + f'width="{bar_width}"' + tag[width_match.end() :]

    new_content = rect_tag_pattern.sub(replace_bar_width, content)
    if count != 3:
        raise RuntimeError(f"Expected 3 bar <rect> elements to update, got {count}.")

    # 2. Update teks persentase di bagian bawah (y="57")
    pct_pattern = re.compile(
        r'(<text\s+x="425"\s+y="57"[^>]*class="boss-pct"[^>]*>)([^<]+)(</text>)'
    )
    new_content, pct_count = pct_pattern.subn(rf"\g<1>{pct_str}\g<3>", new_content)
    if pct_count != 1:
        raise RuntimeError("Elemen teks persentase tidak ditemukan.")

    # 3. Update nama project jika diberikan
    if project_name:
        title_pattern = re.compile(
            r'(<text\s+x="425"\s+y="16"[^>]*class="boss-title"[^>]*>)([^<]+)(</text>)'
        )
        new_content, title_count = title_pattern.subn(
            rf"\g<1>ACTIVE PROJECT // {project_name}\g<3>", new_content
        )
        if title_count != 1:
            raise RuntimeError("Elemen judul project tidak ditemukan.")

    svg_path.write_text(new_content, encoding="utf-8")
    print(
        f"Updated {svg_path}: progress={pct_str}, width={bar_width}px"
        + (f", project={project_name}" if project_name else "")
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Update project-progress.svg")
    parser.add_argument("progress", type=float, help="Persentase progress (0 - 100)")
    parser.add_argument("--name", "-n", type=str, default=None, help="Nama project baru (opsional)")
    parser.add_argument("--file", "-f", type=Path, default=SVG_PATH, help="Path file SVG")
    args = parser.parse_args()

    update_svg(progress=args.progress, project_name=args.name, svg_path=args.file)


if __name__ == "__main__":
    main()
