<div class="nav-button" markdown="1">

[previous page](test.html) 

[next page](test.html)

</div>

# Developer Documentation

:description: The documentation that explains how this website is generated and modified.

[TOC]

This website is built using `lxmsite`, a custom made Python library that allow
to convert a bunch of files to a *static website*.

!!! tip
    A *static website* have all its content structure generated before being
    published online. Every page correspond to a single html file on the server.

`lxmsite` will generate a website that is made only of HTML and CSS. The
"source files" are a mix of Markdown, HTML Jinja templates and
other custom file formats.

You don't need to actually know Python to use `lxmsite` (unless you want to
extend its feature).

## Basics

The central concept for this website is that the source file structure represents
the published site structure. It tries to be as explicit as possible.

```
source/                        >  published/
    index.md                   >      index.html
    index.css                  >      index.css
    blog/                      >      blog/
        article1.md            >          article1.html
        article1-image.jpg     >          article1-image.jpg
```

!!! caution
    All paths/urls are assumed to NOT have whitespaces. Adding whitespaces
    may lead to unexpected consequences during build.

So let's say your website is published at `https://site.com`:

- then `https://site.com/blog/index.html` implies there must be a
  `/blog/index.md` file.
- Same for `https://site.com/images/art.jpg` which
  implies `images/art.jpg` must exist in the source file structure.

!!! hint
    It is possible to exclude some file in the source hierarchy to be collected.
    This is achieved using the custom `.siteignore` mechanism.

!!! hint
    A common convention for the web is that `site.com/blog` will redirect
    to `site.com/blog/index.html` which is why you will usually
    create an `index.md` file in every directory.

    (this convention depends on the web server serving your files).

When you have a basic file structure created, you may want to build the site. `lxmsite`
comes with a build function but it is more convenient to use the
[build script](https://github.com/MrLixm/MrLixm.github.io/blob/main/scripts/build-site.py)
(a CLI).

That build script only require on input: a path to the *site config file*.

The *site config file* is a python file that include a bunch of global variables that
describe how the site must be built. This include what is the source directory
(`SRC_ROOT`) or which directory you want to build it to (`DST_ROOT`).


### .siteignore files

A .siteignore is a file that indicate which path must not be collected to build
the site. It can be found at root but also in any sub-directory.

The file format works as follows:

- each line defines a "path expression" which resolves to multiple paths to ignore.
- a line can be empty
- *path expression* follow the python [glob](https://docs.python.org/3/library/glob.html) syntax
- *path expression* MUST be relative to the .siteignore file directory
- *path expression* may resolve to non-existing paths

!!! admonition
    .siteignore files are cumulative, this means that their paths are made absolute
    then grouped together and its this list which is used to ignore paths.

Example:

```
.siteignore
  **/.*.html
  *.txt
index.html
somestuff.txt
blog/
  .siteignore
     **/*.cpp
  index.html
  .template.html
  snippet.cpp
  resource.txt
```

In the above we have an expression at root that will ignore all html files
that starts with a dot, the `**` is a glob pattern which express recursion,
meaning that `blog/.template.html` will be ignored. We will also ignore
`somestuff.txt` but NOT `resource.txt`. We then ignore `blog/snippet.cpp`.

### shelf feature

A shelf indicate a directory contains a bunch of page you want to "group" together.
For example: a portfolio, a blog, a news-feed.

You create a shelf by simpy adding a `.shelf` file to the root directory.

Currently the shelf can be used in 2 ways:

1. It allow to iterate through its children page from a Jinja template.
    You can retrieve a `ShelfResource` instance using the `Shelf` variable
    in your Jinja template context. The object proivides different method to browse
    its page, on which you can loop using Jinja `{% for %}` clause.

2. It allow to auto-create an rss feed from all the children pages.
    [RSS](https://en.wikipedia.org/wiki/RSS) is the most naive way to allow visitor
    to "suscribe" to a website and get notified for updates. Here, adding a new page
    will add a new item to the RSS feed, which will notify suscribers a new page
    has been published.

The `.shelf` file acts as a config and have a few options to change the shelf behavior.
Its content is a custom syntax which follow the given rules:

- each lines define an option to configure
- an option CANNOT span multiple lines
- a line might be empty
- an option is specified as `key: value` with optional whitespace around the `:`.

  - *key* must be one of the available pre-defined option keys.
  - *value* must be a valid python object (so a string must be quoted for example).

And the following option keys are supported:


| name            | type      | description                                                                              |
|-----------------|-----------|------------------------------------------------------------------------------------------|
| `ignored_pages` | list[str] | List of relative page url to not include in browse methods (relative to the shelf file). |
| `disable_rss`   | bool      | True to disable the auto-generation of an rss feed.                                      |


### build process

This is how the source file structure is parsed the site final file structure:

- collect all file paths in the source directory and ignore some paths using the .siteignore files.
- read and convert markdown file as pages
- collect shelves
- render pages with their template and write to disk
- build redirection pages
- build shelves rss feed
- copy static resources

See `lxmsite._build` for the code implementation.


## Creating a page

All pages MUST have a .md file, even if it just has a title. You are then
free to define its content using the standard markdown syntax or to manually
create the html with a template.

### writing markdown content

The official markdown syntax is supported: <https://daringfireball.net/projects/markdown/syntax.>

### page metadata

Those are the fields that are understood as page metadata:

| name            | description                                                                                                                                                                        |
|-----------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| `authors`       | Comma separated list of person who authored the page. See <https://developer.mozilla.org/en-US/docs/Web/HTML/Element/meta/name>                                                    |
| `tags`          | Comma separated list of arbitrary labels matching the page topics                                                                                                                  |
| `language`      | Language of the page. As standardized by <https://developer.mozilla.org/en-US/docs/Web/HTML/Global_attributes/lang> and <https://www.w3.org/International/articles/language-tags/> |
| `title`         | Additional override if the md file title is not desired. See <https://ogp.me/#metadata>                                                                                            |
| `type`          | Caracterize the kind of content of the page. As standardized by <https://ogp.me/#types>                                                                                            |
| `image`         | Relative file path to the image to use as cover for the page. See <https://ogp.me/#metadata>                                                                                       |
| `image-alt`     | Alt text to describe the content of the `image` field.                                                                                                                             |
| `description`   | Short, human-readable summary of the page content. See <https://ogp.me/#optional>                                                                                                  |
| `date-created`  | Date at which the page was created. Format is `YYYY-MM-DDThh:mm`. See <https://en.wikipedia.org/wiki/ISO_8601>                                                                     |
| `date-modified` | Date at which the page was last modified. Format is `YYYY-MM-DDThh:mm`. See <https://en.wikipedia.org/wiki/ISO_8601>                                                               |
| `color-scheme`  | Either "dark" or "light", must match the overall color scheme used to style the page (css stylesheet). This currently only affect the search bar.                                  |
| `template`      | Relative file path to the html template to use for rendering the page.                                                                                                             |
| `stylesheets`   | Comma separated list of stylesheet path relative to the page. Prefix with a + to inherit the parent stylesheets.                                                                   |
| `status`        | either `published` (default); `unlisted` or `unpublished`.                                                                                                                         |


!!! important
    None of the field are when read by the code mandatory but:

    - `date-created` is required when using Shelf and parsing children pages by last created.
    - `template` is required when building the page to html

Some extra fields may be used depending on the context (whose existence is
only defined in some html template):

**blog context:**

| name        | description                                                     |
|-------------|-----------------------------------------------------------------|
| `category`  | (optional) which type of content is the page                    |
| `cover`     | (optional) path to an image to display on top of the blog post. |
| `cover-alt` | (optional) the alt text for the cover image.                    |


**resources context:**

| name       | description                                  |
|------------|----------------------------------------------|
| `category` | (optional) which type of content is the page |


A field is specified under the page title as `:field-name: value`. Example:

```markdown
# my page

:description: this is quite a long summary that would be
  cool to wrap on 2 lines.
```

!!! note
    - All file paths must be relative to the parent directory of the md file.
    - All file paths use posix-like forward slashes, like `my/path/to/file`.
    - All file paths refer to the built site, not files in the source directory.

See `lxmsite._page` for the code implementation.

### status

This field allow to control the page visibility:

- `published`: the default, page is visible and included everywhere.
- `unlisted`: the page is accessible but is not listed in shelves.
- `unpublished`: the page is accessible in local build but become ignored on publish.
  - keep in mind that the side medias next to the page are still published

!!! note

    Only the blog section display the status under the page title.


### custom markdown syntax

In extent to the builtin markdown syntax we provide additional features.

Some of those feature are implemented as "directives" which is the same concept copied
from the RestructuredText language.

A directive is structured as:

```rst
.. directivename:: argument1 argument2
    :option1:
    :option2:

    content
```

#### include

Inject the content of a file in the Markdown document.

If no option is provided, the content is injected as is, which means the Markdown
parser will parse it.

Available options are:

* `code`: the text will be wrapped in a superfence code blocks and the value will be appened to the header.
* `lines`:
  an expression that describe the lines to extract from the file.
  It can either be 2 integer seprated by a colon: that's a start-end range
  (you can use negative number, where -1 indicate the last line).
  Or it can be multiple integer separated by a comma, which correspond each to an individual line.
* `encoding`: the file encoding used for reading.

Example:

```rst
#.. include:: myfile.py
    :code: python {linenums="1" title="myfile.py"}
    :lines: 5-10
```

#### code blocks

You can embed code snippets with the [superfence syntax](https://facelessuser.github.io/pymdown-extensions/extensions/superfences/). 

It uses [pygments](https://pygments.org/) to provide syntax highlighting.

- The list of supported languages: <https://pygments.org/languages/>

#### admonitions

Admonitions are "extras" from the Markdown python library: <https://python-markdown.github.io/extensions/admonition/.>

We have implemented styling for the following classes:

```
admonition, attention, caution, danger, error, hint, important, note, tip, warning
```

To render a specific admonition type with a custom title:

```markdown
!!! warning "🍕 About pizza"
    Pineapple do belongs on them.
```

Will render:

!!! warning "🍕 About pizza"
    Pineapple do belongs on them.


#### url-preview

This is a custom directive which allow you to share links as "static embeds", meaning they have the box with rich
content that is prettier than just a link, but you actually have to write all the rich content yourself instead of
having fetch using javascript.

It required one mandatory argument which is the url to "prettify".

The directive have 4 options:

- `title`: title to use for the preview
- `image`: url to an image file (relative or absolute).
- `svg`: relative url to a local svg file (relative to the page directory).
- `color`: the css color of the svg.
- `svg-size`: 1 or 2 number indicating the size of the svg. ex: '64' will set the svg to 64x64 px

The content of the directive will be used as description.

Example:

```rst
.. url-preview:: https://liamcollod.xyz
    :title: Website - Liam Collod
    :image: ../.static/images/cover-social.jpg

    Check my website & blog. VFX, imaging and software development.
```

will render:

.. url-preview:: https://liamcollod.xyz
    :title: Website - Liam Collod
    :image: ../.static/images/cover-social.jpg

    Check my website & blog. VFX, imaging and software development.

#### image-grid

When needing to display a lot of image in a non-sequential layout (so as a grid), you
can use the `.. image-grid::` directive.

It accepts no argument, neither options and all works based on its content.

Each line of the content is treated as an image. You group images into one row
by separating them by a blank line. The line must start by the image uri, relative
to the page its in and is optionally followed by the image caption.

!!! warning
    The image path cannot contain whitespaces

It is possible the image caption span multiple lines; in that case the following lines
must start with a 2+ spaced indent.

Example:

```rst
.. image-grid::

    path/to/image1.jpg
    path/to/image2.jpg

    path/to/image3.jpg some caption that will be displayed under
    path/to/image4.jpg the caption can span
        multiple lines if it's too long.
    path/to/image5.jpg
```

#### image-gallery

The `.. image-gallery::` is a more advanced directive to showcase images,
their metqdata and their caption.

It's build upon a 2-column layout in which you choose to add images or their caption
independently.

The directive have no arguments and expect 4 mandatory options:

- `:left:` comma separated list of items id to add to the left column (in order).
- `:right:` comma separated list of items id to add to the right column (in order).
- `:left-width:` a single float, the width in percent of the left column
- `:right-width:` a single float, the width in percent of the right column

You can specify one optional option:

-   `:template:` a path relative to the file that correspond to an html Jinja template to render.
    *(Note that the template root become the parent directory of the template)*

    -   The template have access to a single `Columns` variable. The variable is a dict
        with the following structure:
        
        ```python
        Columns = {
            "left": {
                "width": int,
                "children": [
                    {
                        "type": str,
                        "id": str,
                        "uri": str,
                        "metadata": dict[str, str],
                        "caption": str,
                        "classes": str,
                    },
                    ...
                ]
            }, 
            "right": {...}, 
            "responsive": {...}
        }
        ```

The content will allow to specify which image to display and configure their caption
and metadata. This is achieved by using another directive `.. image-frame::`.

You add as much `image-frame` directive as there is image to showcase.

##### image-frame

This directive allow to declare an image, its identifier, and its metadata. It have
2 "modes" to specify the metadata: inline in the md file or retrieved from a meta file.
The 2 modes can be used together where the inline metadata will override any metadata
specified in the file.

It expects 3 mandatory arguments, 1 optional option and optional content.

The 3 arguments are in order: "image id", "label id", "image uri / meta file path"

The 1 options is `:metadata:` which expect to define a mapping of "metadata name": "value",
formalized as a list of line where each line is a pair.

!!! tip
    Each pair will correspond to a list item that will receive the metadata name as
    css-class which allow indifidual styling based on the metadata.

The content will be the image caption (its "label").

Example:

```rst
.. image-gallery::
    :left: image1
    :right: label1, image2, label2
    :left-width: 35
    :right-width: 65

    .. image-frame:: image1 label1 photo1.jpg
        :metadata:
            date: 2024-11 early morning
            location: France - Lyon - Parc de la Tete d’Or
            film: 35mm Kodak Gold 200
            lens: Minolta MD 35mm

        some of the text descrption of the image
        that can span multiple lines

    .. image-frame:: image2 label2 photo2.jpg.meta
        :metadata:
            author: Liam

        -- {caption} -- (shot on {camera})
```

In the above example, we define the first image inline, while the second image
relies on a meta file. However for that second image we add an extra metadata key
"author" and we slightly improve the meta file caption thanks to tokens `{meta name}`.

!!! tip
    Any metadata key defined in the meta file can be used in the directive content.

##### image .meta file

A meta file allow to specify an image metadata as key: value pair with a quite
human-friendly syntax (close to yaml but not yaml).

The meta file name MUST the full image filename it characterizes (including the file 
format suffix) + the `.meta` suffix. Example:

```
photo-cat.png > photo-cat.png.meta
```

For its content, each line represent a metadata to set. The syntax is `metadata name: value`.
It's possible the value span multiple lines if you indent the following lines with at
least 2 spaces. Example:

```
camera: Lumix S5IIX
description: here is some text that
    will be spanning multiple lines
date: Monday
```

The metadata names can be whatever you want except for `caption` that must correspond
to the caption used to label the image.

!!! warning
    Do not put empty lines between metadatas as they will be treated as part of the value
    of the last metadata defined. However you can add an empty line at the end of the
    document and it will be ignored.


## .meta.json files

We see previously that each markdown page can define some metadata at its top. However,
specifying everytime some of those fields is a repetitive task. To adress this issue
you can use meta files.

Meta files are json files whose content specify default metadata value to use for all
files that are next or children in the hierarchy of the meta file. The meta file hierachy
is recursively merged so the meta file "closest" to your page will get priority.

Example:

```
.meta.json
index.md
blog/
    .meta.json
    index.md
    post1.md
    post2.md
```

> In the above example `.meta.json` at root will affect `index.md` but also all
> files in the `blog/` directory. However the content of `blog/.meta.json` will take
> priority over the root one.

Meta file use standard JSON syntax, where a non-nested dict is expected. Each root key
defines the name of the metadata to set, which is the same as you would use in the markdown
page. The value can either be a string or list of string.

List of strings are handled differently but allow merging, this mean that the child
meta file will `extend()` the parent meta file list if it exists. When resolved
in the md file, lists are converted back to string by joining its items with a `,`.

It's also totally possibel that for the same metadata key, switch between a list type
or a str type. A str type will override any list value defined before, and a list value
when the previous value was a string, will cast the previous value to a list automatically.

*The code logic can be found in `lmxsite._browse`.*

## Writing page html templates

All html templates are processed with [Jinja](https://jinja.palletsprojects.com/en/stable/).
Refers to their documentation for how to write Jinja templates.

In addition to the standard Jinja syntax, the following objects are available (some
explained in details after):

**filters:**

- `slugify`: make the string url-compatible
- `mksiteabs`: Convert the given site-relative url to absolute.
- `mksiterel`: make an internal link relative to the site root
- `mkpagerel`: make an internal link relative to the current page
- `prettylink`: remove the ".html" or "index.html" of internal links

**variables:**

- `Page`: the page instance being rendered.
- `Config`: the global site config used.
- `Context`: additional variables specific to this build.
- `Shelf`: optional parent shelf the page belongs to (can be None).
- `ShelfLibrary`: collection of all shelves the site has.
- `include_script_output`: function to include the output of a python script.

### the Page object

This object is an instance of `lxmsite.PageResource` so you can check the object code
to see the available attributes in details.

```
Page.title
Page.metadata
Page.url_path
Page.html_content
Page.html_blocks
Page.html_template
Page.status
Page.stylesheets
```

#### Page.html_blocks

When parsing the markdown file, the runtime will collect any html entity which have an
`id` attribute defined and store it's id mapped to its html content.

For example if you have the following markdown file:

```markdown
# demo

a block example

<div id="demo-block">
<p>hello world</p>
</div>
```

then `Page.html_blocks` will be equal to:

```python
Page.html_blocks = {"demo-block": '<div id="demo-block">\n<p>hello world</p>\n</div>'}
```


### script system

The jinja syntax is not enough and you wish some part of the template was procedurally
generated ? You can use the script include system to run an arbitrary python script
that generates html (or actually anything).

To create a script, create a standard python file next to the template (can actually
be stored anywhere but you need to specify its path relative to the template it is used
in). Inside, you only need to declare one mandatory function:

```python
def generate(template_renderer: lxmsite.PageTemplateRenderer) -> str:
    # your implementation here
    pass
```

The function when executed will return the text that need to be included in the template.
The only argument `template_renderer` is a copy of the instance that is responsible
for rendering the template that the script was called from. It allows in theory to
recursively render another jinja template from the script or use its attributes for
whatever you might need.

To use a script inside a template you use the `include_script_output` variable that is
actually a function to call with the script path (relative to the template):

```html
<div>
    {{ include_script_output("script_name.py") }}
</div>
```

The `include_script_output` function also have an addition `resolve` argument which expect
a boolean and specify if the returned string by the script is a jinja template that need 
to be rendered.

```html
/* example where we return a dict in the scrip[t generate() function */
<div>
    {{ include_script_output("script_name.py", False)["some key"] }}
</div>
```


### cross-referencing

How to link to other html pages or static content ?

First, reminder that all relative urls are relative to the page they are on.
This mean that if you want to link to a resources based on its site root location,
like `.static/icon/icon.svg` you will need to make it relative to the page
instead. This is easily done using the custom jinja filter `mkpagerel`.

Example:

```html+jinja
<img src="{{ ".static/icons/icon.svg"|mkpagerel }}">
```

If you need the opposite you can also use `mksiterel` to make a page-relative
url; relative to the site root instead.

And if you ever need an absolute url you can use `mksiteabs` that will prepend
the site url but only on publish.

Then when linking pages or content, you must link a file, never a directory.
While once published `work/myproject/` might resolve fine by the server,
locally it will not, and you will need to link `work/myproject/index.html`
instead. However just because this make links uglier you can use `prettylink`
that will shorten the links on publish; best of both worlds !

## Rss feeds

When creating a shelf, a rss feed will automatically be generated from that shelf as
long as a template is specified in the site-config using `RSS_FEED_TEMPLATE`.

The template is a regular jinja2 file that have access to the same **filters** as the
page templates, but different **variables** which are:

- `URL_PATH`: the url path of the feed file; relative to the site root
- `Config`: the global site config used.
- `Shelf`: the shelf object to generate the feed from

The generated feed can be accessed at `{shelf url}/{shelf name}.rss.xml`.

## Search feature

Implemented through <https://pagefind.app/>

## Optimize images

You can have image automatically optimized at build time by using opti files:

- the file must be named exactly as the image it optimizes with the additional `.opti` suffix.

  - example: `/src/img.png` > `/src/img.png.opti`

- the file content follow the JSON file format syntax

- JSON content is a shallow tree of pre-defined keys that are defined below. All keys are optional.

| name                 | description                                                                        |
|----------------------|------------------------------------------------------------------------------------|
| `convert_mode`       | Optional Pillow conversion mode to conver to. Usually "RGB" to convert RGBA pngs.  |
| `target_format`      | name of a format supported by Pillow to write the optimized file as.               |
| `target_file_suffix` | suffix for the optimized file written to disk.                                     |
| `format_kwargs`      | Pillow compatible kwargs for the given `target_format`.                            |
| `max_dimensions`     | Optional maximum pixel dimensions the image must not be larger than while.         |
