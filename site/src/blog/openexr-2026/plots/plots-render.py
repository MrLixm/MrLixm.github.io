import abc
import dataclasses
import logging
import re
import tempfile
from pathlib import Path
from typing import Iterator
from typing import Type

import jinja2
import unicodedata

import lxmsite
from lxmsite import PageResource
from lxmsite import SiteConfig

LOGGER = logging.getLogger(__name__)

THIS_DIR = Path(__file__).parent


def slugify(value, allow_unicode=False):
    """
    Convert to ASCII if 'allow_unicode' is False. Convert spaces or repeated
    dashes to single dashes. Remove characters that aren't alphanumerics,
    underscores, or hyphens. Convert to lowercase. Also strip leading and
    trailing whitespace, dashes, and underscores.

    References:
        - [1] https://github.com/django/django/blob/30e0a43937e685083fa1210c3594678a3b813806/django/utils/text.py#L444
    """
    value = str(value)
    if allow_unicode:
        value = unicodedata.normalize("NFKC", value)
    else:
        value = (
            unicodedata.normalize("NFKD", value)
            .encode("ascii", "ignore")
            .decode("ascii")
        )
    value = re.sub(r"[^\w\s-]", "_", value.lower())
    return re.sub(r"[-\s]+", "-", value).strip("-_")


class BaseParameter(abc.ABC):
    name: str = NotImplemented
    icon: str | None = None

    def __init__(self, value: str):
        self._value: str = value

    def __hash__(self):
        return hash((self.id, self._value))

    def __eq__(self, other) -> bool:
        if not isinstance(other, type(self)):
            return False
        return self.value == other.value

    def __lt__(self, other) -> bool:
        if not isinstance(other, type(self)):
            raise TypeError(f"Cannot compare {type(self)} to {type(other)}")
        return self.value < other.value

    def __repr__(self):
        return f"{self.__class__.__name__}({self._value!r})>"

    @property
    def value(self) -> str:
        return self._value

    @property
    def id(self):
        return f"{self.name}-{self.value}"


class OsParameter(BaseParameter):
    name = "operating-system"


class PlotTypeParameter(BaseParameter):
    name = "plot-type"


class ImageSourceParameter(BaseParameter):
    name = "source"


class IOTypeParameter(BaseParameter):
    name = "io-type"


class ThreadsParameter(BaseParameter):
    name = "cpu-threads"


class BitdepthParameter(BaseParameter):
    name = "bitdepth"


@dataclasses.dataclass
class ImageParameters:
    # XXX: order of field define order in the html doc !
    os: OsParameter
    plot_type: PlotTypeParameter
    threads: ThreadsParameter
    bitdepth: BitdepthParameter
    io_type: IOTypeParameter
    source: ImageSourceParameter

    def iter_params(self) -> Iterator[BaseParameter]:
        return iter([getattr(self, field.name) for field in dataclasses.fields(self)])

    @property
    def id(self) -> str:
        return "-".join([param.value for param in self.iter_params()])

    @property
    def input_ids(self) -> list[str]:
        ids = []
        for param in self.iter_params():
            ids.append(param.id)
        return ids

    def __iter__(self):
        return self.iter_params()


@dataclasses.dataclass
class PlotImage:
    path: str
    title: str
    alt: str
    parameters: ImageParameters

    @classmethod
    def from_path(cls, path: Path, relative_root: Path) -> "PlotImage":

        base_name = path.stem.removeprefix("plot-")
        try:
            plot_type, source, io_type, threads, bitdepth, os_name = base_name.split(
                "-"
            )
        except ValueError:
            actual = base_name.split("-")
            raise ValueError(
                f"Cannot split '{base_name}' into 5 parameters: got {actual}"
            )

        threads = str(int(threads[1:]) or 1)

        parameters = ImageParameters(
            os=OsParameter(slugify(os_name)),
            plot_type=PlotTypeParameter(slugify(plot_type)),
            source=ImageSourceParameter(slugify(source)),
            io_type=IOTypeParameter(slugify(io_type)),
            threads=ThreadsParameter(slugify(threads)),
            bitdepth=BitdepthParameter(slugify(bitdepth)),
        )
        title = (
            f"A {plot_type} plot of the '{source}' exr image during {io_type} "
            f"of the {bitdepth}-bitdepth exr with {threads} CPU threads run on {os_name} OS."
        )
        return cls(
            path.relative_to(relative_root).as_posix(),
            title,
            title,
            parameters,
        )


def render(dst_dir: Path) -> list[Path]:
    plot_images: list[PlotImage] = []

    for path in THIS_DIR.glob("*.jpg"):
        plot_image = PlotImage.from_path(path, dst_dir)
        plot_images.append(plot_image)

    parameters: dict[Type[BaseParameter], set[BaseParameter]] = {}

    for plot_image in plot_images:
        for parameter in plot_image.parameters:
            parameters.setdefault(type(parameter), set()).add(parameter)

    parameters: dict[Type[BaseParameter], list[BaseParameter]] = {
        param_class: sorted(list(params)) for param_class, params in parameters.items()
    }

    html_template_path = THIS_DIR / "plots-render.html.jinja2"
    LOGGER.info(f"reading template '{html_template_path}'")
    html_template_txt = html_template_path.read_text("utf-8")
    html_template = jinja2.Template(html_template_txt, autoescape=True)

    css_template_path = THIS_DIR / "plots-render.css.jinja2"
    LOGGER.info(f"reading template '{css_template_path}'")
    css_template_txt = css_template_path.read_text("utf-8")
    css_template = jinja2.Template(css_template_txt, autoescape=True)

    rendered: list[Path] = []

    for namespace in ["plots-left", "plots-right"]:

        render_context = {
            "NAMESPACE": namespace,
            "PlotParameters": parameters,
            "PlotImages": plot_images,
        }

        LOGGER.info("rendering html template")
        html_txt = html_template.render(**render_context)

        html_path = dst_dir / f"{namespace}.html"
        LOGGER.info(f"writing html file to '{html_path}'")
        html_path.write_text(html_txt, encoding="utf-8")
        rendered.append(html_path)

        LOGGER.info("rendering css template")
        css_txt = css_template.render(**render_context)

        css_path = dst_dir / f"{namespace}.css"
        LOGGER.info(f"writing css file to '{css_path}'")
        css_path.write_text(css_txt, encoding="utf-8")
        rendered.append(css_path)

    return rendered


def main() -> list[Path]:
    return render(THIS_DIR.parent)


def test():

    with tempfile.TemporaryDirectory() as tmpdir:
        rendered = render(Path(tmpdir))

    html_path = rendered[0]
    html_txt = html_path.read_text(encoding="utf-8")
    css_path = rendered[1]
    css_txt = css_path.read_text(encoding="utf-8")

    page_css_path = THIS_DIR.parent / "openexr-2026.css"
    page_css_txt = page_css_path.read_text(encoding="utf-8")

    extra_css = """
    body {
        background-color: #28282b;
        color: #fefefe;
        margin: 50px 30%;
        font-family: sans-serif;
    }
    img {
        max-width: 100%;
    }
    """

    final_txt = (
        "<html lang='en'>\n"
        "<head>\n"
        "  <title>plot test</title>\n"
        "  <style>\n"
        f"  {extra_css}"
        f"  {page_css_txt}"
        f"  {css_txt}"
        "  </style>\n"
        "</head>\n"
        "<body>\n"
        f"{html_txt}"
        "</body>\n"
        "</html>\n"
    )
    final_path = THIS_DIR / ".test.plots-render.html"
    LOGGER.info(f"writing html file '{final_path}'")
    final_path.write_text(final_txt)


if __name__ == "__main__":
    lxmsite.configure_logging(logging.WARNING)
    LOGGER.setLevel(logging.DEBUG)
    main()
