import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from html.parser import HTMLParser

from revision_ia import AMBIGUOUS_THRESHOLD, HIGH_THRESHOLD, get_level, get_top_signals, is_code_file, score_lines

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
IMAGE_EXTENSIONS = (".png", ".jpg", ".jpeg", ".webp", ".gif", ".avif", ".svg")
IMAGE_C2PA_MARKERS = {b"compositeWithTrainedAlgorithmicMedia": "C2PA: contiene partes generadas con IA", b"trainedAlgorithmicMedia": "C2PA: imagen generada con IA"}
IMAGE_GENERATOR_PATTERN = rb"(ChatGPT|OpenAI|DALL(?:-|\xc2\xb7| )?E|Midjourney|Adobe Firefly|Gemini|Google AI|Stable Diffusion|Leonardo\.Ai|Ideogram|Bing Image Creator|Microsoft Designer|Negative prompt:)"
IMAGE_MAX_BYTES = 1024 * 1024
VOID_TAGS = ("area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr")
OPTIONAL_CLOSE_TAGS = ("p", "li", "dt", "dd", "option", "optgroup", "tr", "td", "th", "thead", "tbody", "tfoot", "colgroup", "caption")
PHP_PATHS = ("/Applications/XAMPP/xamppfiles/bin/php", "/opt/homebrew/bin/php", "/usr/local/bin/php")
PHP_BLOCK_PATTERN = r"<\?(?:php\b|=)(.*?)(\?>|\Z)"
PHP_ALT_KEYWORDS = ("if", "foreach", "for", "while", "switch")
PHP_PAIRS = {")": "(", "]": "[", "}": "{"}
JS_CHECK_SCRIPT = "const vm = require('vm'); const code = require('fs').readFileSync(0, 'utf8'); try { new vm.Script(code, { filename: process.argv[1] }); } catch (error) { const line = (error.stack.split('\\n')[0].match(/:(\\d+)$/) || [])[1]; console.log((line ? 'línea ' + line + ': ' : '') + error.message); process.exit(1); }"


class PageParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.problems = []
        self.open_tags = []
        self.ids = {}
        self.references = []
        self.scripts = []
        self.script_sources = []
        self.current_script = None

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        line = self.getpos()[0]

        if tag not in VOID_TAGS:
            self.open_tags.append((tag, line))

        if attributes.get("id"):
            self.ids.setdefault(attributes["id"], []).append(line)

        if tag == "img" and "alt" not in attributes:
            self.problems.append(("aviso", line, "<img> sin atributo alt"))

        for name in ("src", "href"):
            if attributes.get(name):
                self.references.append((attributes[name], line))

        if tag == "script":
            if attributes.get("src"):
                self.script_sources.append((attributes["src"], line))
            elif attributes.get("type", "text/javascript") in ("text/javascript", "application/javascript"):
                self.current_script = {"line": line, "code": ""}

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)

        if tag not in VOID_TAGS:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        line = self.getpos()[0]

        if tag == "script" and self.current_script:
            self.scripts.append(self.current_script)
            self.current_script = None

        if tag in VOID_TAGS:
            return

        if not any(open_tag == tag for open_tag, _ in self.open_tags):
            self.problems.append(("error", line, "</" + tag + "> cierra una etiqueta que no está abierta"))
            return

        while self.open_tags:
            open_tag, open_line = self.open_tags.pop()

            if open_tag == tag:
                return

            if open_tag not in OPTIONAL_CLOSE_TAGS:
                self.problems.append(("error", open_line, "<" + open_tag + "> no se cierra (se cerró </" + tag + "> en la línea " + str(line) + ")"))

    def handle_data(self, data):
        if self.current_script:
            self.current_script["code"] += data

    def close(self):
        super().close()

        for tag, line in self.open_tags:
            if tag not in OPTIONAL_CLOSE_TAGS:
                self.problems.append(("error", line, "<" + tag + "> no se cierra"))

        for element_id, lines in self.ids.items():
            if len(lines) > 1:
                self.problems.append(("error", lines[1], "id \"" + element_id + "\" repetido (también en la línea " + str(lines[0]) + ")"))

        seen_sources = {}

        for source, line in self.script_sources:
            if source in seen_sources:
                self.problems.append(("aviso", line, "<script src=\"" + source + "\"> repetido (también en la línea " + str(seen_sources[source]) + ")"))
            else:
                seen_sources[source] = line


def get_project_files():
    output = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard"], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    return [path for path in output.splitlines() if os.path.isfile(os.path.join(ROOT, path))]


def read_text(path):
    with open(os.path.join(ROOT, path), encoding="utf-8", errors="replace") as file:
        return file.read()


def is_local_reference(reference):
    return not re.match(r"^([a-z][a-z0-9+.-]*:|//|#|\?)", reference, re.IGNORECASE) and "{" not in reference and "$" not in reference


def resolve_reference(path, reference):
    clean = re.split(r"[?#]", reference)[0]

    if not clean:
        return None

    return os.path.normpath(os.path.join(os.path.dirname(path), clean)).replace(os.sep, "/")


def check_local_references(path, references, project_paths):
    problems = []

    for reference, line in references:
        if not is_local_reference(reference):
            continue

        target = resolve_reference(path, reference)

        if target and target not in project_paths and not os.path.exists(os.path.join(ROOT, target)):
            problems.append(("error", line, "el archivo \"" + reference + "\" no existe"))

    return problems


def check_javascript(path, code, first_line=1):
    result = subprocess.run(["node", "-e", JS_CHECK_SCRIPT, path], input=code, capture_output=True, text=True)

    if result.returncode == 0:
        return []

    message = result.stdout.strip() or result.stderr.strip().splitlines()[-1]
    match = re.match(r"línea (\d+): (.*)", message)

    if match:
        return [("error", first_line + int(match.group(1)) - 1, "JS: " + match.group(2))]

    return [("error", first_line, "JS: " + message)]


def check_html(path, project_paths, has_node, text=None):
    parser = PageParser()
    parser.feed(read_text(path) if text is None else text)
    parser.close()
    problems = parser.problems + check_local_references(path, parser.references, project_paths)

    if has_node:
        for script in parser.scripts:
            if script["code"].strip():
                problems += check_javascript(path, script["code"], script["line"])

    return problems


def check_css(path, project_paths):
    text = read_text(path)
    without_comments = re.sub(r"/\*.*?\*/", lambda match: "\n" * match.group(0).count("\n"), text, flags=re.DOTALL)
    problems = []
    depth = 0

    for number, line in enumerate(without_comments.splitlines(), 1):
        for character in line:
            depth += 1 if character == "{" else -1 if character == "}" else 0

            if depth < 0:
                problems.append(("error", number, "CSS: sobra una llave }"))
                depth = 0

    if depth > 0:
        problems.append(("error", len(text.splitlines()), "CSS: falta cerrar " + str(depth) + " llave(s) {"))

    references = [(match.group(2), without_comments.count("\n", 0, match.start()) + 1) for match in re.finditer(r"url\(\s*(['\"]?)([^'\")]+)\1\s*\)", without_comments)]
    return problems + check_local_references(path, references, project_paths)


def find_php():
    return shutil.which("php") or next((path for path in PHP_PATHS if os.path.isfile(path)), None)


def check_php_lint(path, php):
    result = subprocess.run([php, "-l", os.path.join(ROOT, path)], capture_output=True, text=True)

    if result.returncode == 0:
        return []

    message = (result.stderr or result.stdout).strip().splitlines()[0]
    match = re.search(r"on line (\d+)", message)
    short_message = re.sub(r"^PHP\s+|\s+in \S+ on line \d+$", "", message)
    return [("error", int(match.group(1)) if match else 1, "PHP: " + short_message)]


def strip_php_code(code, first_line, problems):
    output = []
    quote = None
    quote_line = first_line
    line = first_line
    index = 0

    while index < len(code):
        character = code[index]
        pair = code[index:index + 2]

        if character == "\n":
            line += 1

        if quote:
            if character == "\\":
                output.append("  ")
                index += 2
                continue

            if character == quote:
                quote = None

            output.append("\n" if character == "\n" else " ")
        elif character in ("'", '"'):
            quote = character
            quote_line = line
            output.append(" ")
        elif pair == "//" or character == "#":
            end = code.find("\n", index)
            end = len(code) if end == -1 else end
            output.append(" " * (end - index))
            index = end
            continue
        elif pair == "/*":
            end = code.find("*/", index + 2)
            end = len(code) if end == -1 else end + 2
            comment = code[index:end]
            output.append(re.sub(r"[^\n]", " ", comment))
            line += comment.count("\n") - (1 if comment.startswith("\n") else 0)
            index = end
            continue
        else:
            output.append(character)

        index += 1

    if quote:
        problems.append(("error", quote_line, "PHP: texto entre comillas " + quote + " sin cerrar"))

    return "".join(output)


def find_closing_paren(code, start):
    depth = 0

    for index in range(start, len(code)):
        depth += 1 if code[index] == "(" else -1 if code[index] == ")" else 0

        if depth == 0:
            return index

    return -1


def check_php_structure(blocks, problems):
    stack = []
    alt_stack = []

    for code, first_line in blocks:
        for index, character in enumerate(code):
            line = first_line + code.count("\n", 0, index)

            if character in "([{":
                stack.append((character, line))
            elif character in PHP_PAIRS:
                if not stack or stack[-1][0] != PHP_PAIRS[character]:
                    problems.append(("error", line, "PHP: sobra un " + character + " o falta abrir su " + PHP_PAIRS[character]))
                else:
                    stack.pop()

        for match in re.finditer(r"\b(end(?:if|foreach|for|while|switch)|if|foreach|for|while|switch)\b", code):
            word = match.group(1)
            line = first_line + code.count("\n", 0, match.start())

            if word.startswith("end"):
                if not alt_stack or alt_stack[-1][0] != word[3:]:
                    problems.append(("error", line, "PHP: " + word + " sin su " + word[3:] + "(...):"))
                else:
                    alt_stack.pop()

                continue

            opening = code.find("(", match.end())

            if opening == -1 or code[match.end():opening].strip():
                continue

            closing = find_closing_paren(code, opening)

            if closing != -1 and code[closing + 1:].lstrip().startswith(":"):
                alt_stack.append((word, line))

    for character, line in stack:
        problems.append(("error", line, "PHP: falta cerrar " + character))

    for word, line in alt_stack:
        problems.append(("error", line, "PHP: " + word + "(...): sin su end" + word))


def check_php(path, project_paths, has_node, php):
    text = read_text(path)
    problems = []
    blocks = []

    for match in re.finditer(PHP_BLOCK_PATTERN, text, re.DOTALL):
        first_line = text.count("\n", 0, match.start(1)) + 1

        if not match.group(2) and text[match.end():].strip():
            problems.append(("error", first_line, "PHP: <?php sin cerrar con ?>"))

        blocks.append((strip_php_code(match.group(1), first_line, problems), first_line))

    check_php_structure(blocks, problems)
    html = re.sub(PHP_BLOCK_PATTERN, lambda match: "\n" * match.group(0).count("\n"), text, flags=re.DOTALL)

    if html.strip():
        problems += check_html(path, project_paths, has_node, html)

    if php:
        problems += check_php_lint(path, php)

    return problems


def check_json(path):
    try:
        json.loads(read_text(path))
    except json.JSONDecodeError as error:
        return [("error", error.lineno, "JSON: " + error.msg)]

    return []


def validate_files(paths, project_paths):
    has_node = bool(shutil.which("node"))
    php = find_php()
    skipped = []
    results = {}

    for path in paths:
        extension = os.path.splitext(path)[1].lower()

        if extension in (".html", ".htm"):
            results[path] = check_html(path, project_paths, has_node)
        elif extension == ".js" and has_node:
            results[path] = check_javascript(path, read_text(path))
        elif extension == ".css":
            results[path] = check_css(path, project_paths)
        elif extension == ".php":
            results[path] = check_php(path, project_paths, has_node, php)
        elif extension == ".json":
            results[path] = check_json(path)

    if not has_node:
        skipped.append("JS (no se encontró node)")

    if not php:
        skipped.append("revisión completa de PHP (solo se hizo la básica; instala PHP con: brew install php)")

    return results, skipped


def inspect_image(path):
    with open(os.path.join(ROOT, path), "rb") as file:
        content = file.read()

    evidence = [label for marker, label in IMAGE_C2PA_MARKERS.items() if marker in content][:1]
    generators = sorted(set(match.decode("utf-8", "ignore").replace("\xb7", "-") for match in re.findall(IMAGE_GENERATOR_PATTERN, content)))

    if generators:
        evidence.append("metadatos mencionan " + ", ".join(generators))

    return {"path": path, "size": len(content), "evidence": evidence}


def get_used_images(project_files, image_paths):
    used = set()

    for path in project_files:
        if not path.lower().endswith((".html", ".htm", ".css", ".js", ".php", ".json")) or "assets/vendor/" in path:
            continue

        text = read_text(path)

        for image in image_paths:
            if os.path.basename(image) in text:
                used.add(image)

    return used


def print_section(title):
    print("")
    print(title)
    print("-" * len(title))


def print_ai_index(files):
    print_section("1. Índice de posible código con IA")
    total_lines = sum(file["lines"] for file in files)

    if not total_lines:
        print("No hay código para analizar.")
        return

    score = round(sum(file["score"] * file["lines"] for file in files) / total_lines)
    print("Índice general: " + str(score) + " % — " + get_level(score))
    print("Escala: 🟢 menos de " + str(AMBIGUOUS_THRESHOLD) + " % · 🟡 " + str(AMBIGUOUS_THRESHOLD) + "–" + str(HIGH_THRESHOLD - 1) + " % · 🔴 " + str(HIGH_THRESHOLD) + " % o más")
    print("Los comentarios solo cuentan en archivos HTML y JS. El índice es una estimación, no una prueba.")
    print("")

    for file in sorted(files, key=lambda item: item["score"], reverse=True):
        print("  " + get_level(file["score"])[:1] + " " + str(file["score"]).rjust(3) + " %  " + file["path"] + " (" + str(file["lines"]) + " líneas)")

        if file["score"] >= AMBIGUOUS_THRESHOLD:
            print("           " + get_top_signals(file["signals"]))


def print_validation(results, skipped):
    print_section("2. Validación del código")
    errors = 0
    warnings = 0

    for path in sorted(results):
        problems = sorted(results[path], key=lambda problem: problem[1])

        if not problems:
            continue

        print(path)

        for kind, line, message in problems:
            print("  " + ("❌" if kind == "error" else "⚠️ ") + " línea " + str(line) + ": " + message)
            errors += kind == "error"
            warnings += kind == "aviso"

    if not errors and not warnings:
        print("✅ Sin problemas en " + str(len(results)) + " archivos.")
    else:
        print("")
        print("Revisados " + str(len(results)) + " archivos: " + str(errors) + " error(es), " + str(warnings) + " aviso(s).")

    if skipped:
        print("Sin revisar: " + ", ".join(skipped) + ".")

    return errors


def print_images(images, used_images):
    print_section("3. Imágenes")

    if not images:
        print("No hay imágenes para revisar.")
        return

    ai_images = [image for image in images if image["evidence"]]
    heavy_images = [image for image in images if image["size"] > IMAGE_MAX_BYTES]
    unused_images = [image for image in images if image["path"] not in used_images]

    print(("🔴 " if ai_images else "🟢 ") + "Con marca de IA en los metadatos: " + str(len(ai_images)) + " de " + str(len(images)))

    for image in ai_images:
        print("    " + image["path"] + " — " + "; ".join(image["evidence"]))

    print(("⚠️  " if heavy_images else "🟢 ") + "Pesan más de " + str(IMAGE_MAX_BYTES // 1024) + " KB: " + str(len(heavy_images)))

    for image in sorted(heavy_images, key=lambda item: item["size"], reverse=True):
        print("    " + image["path"] + " — " + str(round(image["size"] / 1024 / 1024, 1)) + " MB")

    print(("⚠️  " if unused_images else "🟢 ") + "Sin usar en ninguna página: " + str(len(unused_images)))

    for image in unused_images:
        print("    " + image["path"])

    print("Que no haya marca de IA no prueba que la imagen sea original: los metadatos se pierden al exportar, recortar o hacer una captura.")


def main():
    parser = argparse.ArgumentParser(description="Revisa el proyecto: índice de posible código con IA, validación del código e imágenes.")
    parser.add_argument("archivos", nargs="*", help="Archivos a revisar. Sin archivos revisa todo el proyecto.")
    options = parser.parse_args()

    project_files = get_project_files()
    project_paths = set(project_files)
    requested = [os.path.relpath(os.path.abspath(path), ROOT).replace(os.sep, "/") for path in options.archivos]
    selected = [path for path in project_files if not requested or path in requested]
    code_files = [path for path in selected if is_code_file(path)]
    image_paths = [path for path in project_files if path.lower().endswith(IMAGE_EXTENSIONS) and "assets/vendor/" not in path]

    files = []

    for path in code_files:
        lines = [line for line in read_text(path).splitlines() if line.strip()]
        result = score_lines(path, lines, False)

        if result:
            files.append(result)

    validation_files = code_files + [path for path in selected if path.endswith(".json") and path.startswith("data/")]
    results, skipped = validate_files(validation_files, project_paths)
    selected_images = [path for path in image_paths if not requested or path in requested]

    print("Revisión local de " + ("todo el proyecto" if not requested else ", ".join(requested)))
    print_ai_index(files)
    errors = print_validation(results, skipped)
    print_images([inspect_image(path) for path in selected_images], get_used_images(project_files, image_paths))

    if errors:
        sys.exit(1)


if __name__ == "__main__":
    main()
