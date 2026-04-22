"""Post the paper markdown draft as a new Apple Note."""
import os
import re
import subprocess
import tempfile


PAPER_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "paper_draft.md")
TITLE = "Village Economy Paper (JASSS draft, 2026-04-22)"


def md_to_notes_html(md: str) -> str:
    """Minimal markdown -> Apple-Notes-friendly HTML."""
    lines = md.splitlines()
    html: list[str] = []

    i = 0
    in_table = False
    table_rows: list[list[str]] = []

    def flush_table():
        nonlocal table_rows, in_table
        if not table_rows:
            return
        html.append("<table border='1' cellpadding='4' cellspacing='0'>")
        head = table_rows[0]
        html.append("<thead><tr>")
        for c in head:
            html.append(f"<th>{inline(c)}</th>")
        html.append("</tr></thead><tbody>")
        for row in table_rows[1:]:
            html.append("<tr>")
            for c in row:
                html.append(f"<td>{inline(c)}</td>")
            html.append("</tr>")
        html.append("</tbody></table>")
        table_rows = []
        in_table = False

    def inline(text: str) -> str:
        # bold
        text = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", text)
        # italic
        text = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<i>\1</i>", text)
        # inline code
        text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
        return text

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()

        # Table detection: a line starting with | and next line is separator
        if stripped.startswith("|") and stripped.endswith("|"):
            # check next line for ---
            if i + 1 < len(lines) and re.match(r"^\|[\s\-:|]+\|$", lines[i + 1].strip()):
                in_table = True
                # header
                cells = [c.strip() for c in stripped.strip("|").split("|")]
                table_rows = [cells]
                i += 2
                # read body rows
                while i < len(lines) and lines[i].strip().startswith("|") and lines[i].strip().endswith("|"):
                    row = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                    table_rows.append(row)
                    i += 1
                flush_table()
                continue

        if in_table:
            flush_table()

        # Headings
        if stripped.startswith("# "):
            html.append(f"<h1>{inline(stripped[2:])}</h1>")
        elif stripped.startswith("## "):
            html.append(f"<h2>{inline(stripped[3:])}</h2>")
        elif stripped.startswith("### "):
            html.append(f"<h3>{inline(stripped[4:])}</h3>")
        elif stripped.startswith("#### "):
            html.append(f"<h4>{inline(stripped[5:])}</h4>")
        elif stripped == "---":
            html.append("<hr/>")
        elif stripped.startswith("- "):
            # collect list
            items = []
            while i < len(lines) and lines[i].strip().startswith("- "):
                items.append(lines[i].strip()[2:])
                i += 1
            html.append("<ul>")
            for it in items:
                html.append(f"<li>{inline(it)}</li>")
            html.append("</ul>")
            continue
        elif stripped == "":
            html.append("<br/>")
        else:
            html.append(f"<div>{inline(stripped)}</div>")
        i += 1

    if in_table:
        flush_table()

    return "\n".join(html)


def main():
    md = open(PAPER_PATH).read()
    html_body = md_to_notes_html(md)
    # Prepend title as H1 (Notes uses first line of body as title)
    full = f"<div><b>{TITLE}</b></div>\n{html_body}"

    # Write to a temp file and call osascript reading it to avoid shell escaping hell
    with tempfile.NamedTemporaryFile("w", suffix=".html", delete=False) as tf:
        tf.write(full)
        tmp_path = tf.name

    # Use AppleScript "set body to (read file ... as «class utf8»)"
    script = f'''
on run
    set theFile to POSIX file "{tmp_path}"
    set theBody to read theFile as «class utf8»
    tell application "Notes"
        set theNote to make new note at folder "Notes" with properties {{body:theBody}}
    end tell
    return "ok"
end run
'''
    result = subprocess.run(
        ["osascript", "-e", script], capture_output=True, text=True
    )
    print("stdout:", result.stdout)
    print("stderr:", result.stderr)
    os.unlink(tmp_path)


if __name__ == "__main__":
    main()
