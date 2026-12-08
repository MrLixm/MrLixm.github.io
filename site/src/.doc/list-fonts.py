import logging
from pathlib import Path

import lxmsite

LOGGER = logging.getLogger(__name__)

THISDIR = Path(__file__).parent


def extract_family_names(font_css_path: Path) -> list[str]:
    content = font_css_path.read_text("utf-8").splitlines()
    family_names = []
    for line in content:
        if "font-family" not in line:
            continue
        family_name = line.split("font-family:")[-1].split(";")[0]
        family_name = family_name.strip(" ").strip("'\"")
        family_names.append(family_name)

    return family_names


def main(site_root: Path) -> dict:
    fonts_root = site_root / ".static" / "fonts"

    font_stylesheets = list(fonts_root.rglob("*.css"))

    result = {}

    for font_stylesheet_path in font_stylesheets:

        key = font_stylesheet_path.relative_to(site_root)
        LOGGER.debug(f"reading '{font_stylesheet_path}'")
        value = extract_family_names(font_stylesheet_path)
        result[key] = value

    return result


def generate(template_renderer: lxmsite.PageTemplateRenderer) -> dict:
    return main(template_renderer.site_config.SRC_ROOT)


if __name__ == "__main__":
    print(main(THISDIR.parent))
