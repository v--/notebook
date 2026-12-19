# Notebook

<!-- __Note__: The corresponding PDF, kept up-to-date, can be found [here](https://ivasilev.net/files/Notebook.pdf). -->

## Introduction

This ever-expanding monograph started as a set of study notes and exercises and gradually outgrew itself to become more and more encyclopedic. Having all these notes in one place is quite helpful for both expressing my own thoughts clearly and for later reference. It is also helpful for tracking connections between seemingly unrelated concepts --- the entire monograph is hyperlinked, and the order of the chapters is more-or-less arbitrary.

The content reflects only my own understanding. Most of the document contains concepts that are new to me at the time of writing, and thus it is naturally rough around the edges. There are a lot of errors, both insignificant and substantial, so read with caution. The document claims no referential nor pedagogical value. Everything is written at the level of abstraction I am comfortable with. Furthermore, some sections in the monograph are much more polished than others. Feel free to open a [GitHub issue](https://github.com/v--/notebook/issues) or [contact me](https://ivasilev.net) if something in this monograph happens to distress you.

I tried putting citations on as many things as possible, often in the left margin or in a separate comment. If there is no citation on a definition or theorem, that means that I don't have a reference for the precise variant I present. I try to mark my own definitions to distinguish them from one taken from other sources. Many of the unoriginal definitions and theorems are restated. The simple proofs are mostly original, and the difficult ones are, often loosely, based on proofs from the places cited.

Last but not least, more algorithmic portions of the monograph have programmatic implementations in the [`src`](https://github.com/v--/notebook/tree/master/src) subdirectory within the source code. I have prioritized following the exposition of the text, so parts of the code are more naive than necessary. Correspondingly, some seemingly trivial algorithms have been described explicitly because their programmatic implementation requires some care.

## License

This is a [public domain](https://en.wikipedia.org/wiki/Public_domain) project: it uses [CC0](https://spdx.org/licenses/CC0-1.0.html) for the text itself and the [Unlicense](https://spdx.org/licenses/Unlicense.html) for the Python code, as per [`REUSE.toml`](./REUSE.toml).

## Project structure

While I have put in a lot of effort into the project structure itself, I believe that, because of the nature of the project, it makes little sense to document it extensively. There is a GNU [`Makefile`](./Makefile) specifying how to build the document. There are also several custom tools that can be found in the [`src/notebook/commands`](./src/notebook/commands) subdirectory - they are available as a single [executable script](https://packaging.python.org/en/latest/guides/writing-pyproject-toml/#creating-executable-scripts) `nb` (that can be run via `uv run nb <subcommand>`).

See the README at [`src/notebook`](./src/notebook) for an overview of how the code is structured.

If you happen to be interested in any aspect of the setup, feel free to [contact me](https://ivasilev.net).

### References

There are hundreds of connections between the text and the code - every algorithm has an implementation, as do many examples. To help maintain them, I created a code reference ("coderef") system, which allows attaching LaTeX labels to Python objects. The "collection" process is implemented in [`coderefs.py`](./src/notebook/support/coderefs.py). An auxiliary file is created by running `uv run nb coderefs collect` and then read in the monograph using the [`ProcessCodeRefs`](./packages/coderefs.sty) macro.

In the average case, we directly attach a reference using the Python code

    @collector.ref('alg:fol_skolemization')
    def skolemize[T](formula: PrenexFormula, signature: FormalLogicSignature, model: FormalLogicStructure[T] | None = None) -> SkolemConfiguration:
      ...

After running the collector, we can write out the fully qualified name of the function in the text using

    \begin{CodeRefDisplay}
      \GetCodeRef{alg:fol_skolemization}
    \end{CodeRefDisplay}

### Figures

Rather than drawing figures inline, we create standalone PDF files and then import them using `\includegraphics`. These externalized figures can be found in the [`figures`](./figures) directory.

We use the following kinds of figures:

* [Asymptote](https://github.com/vectorgraphics/asymptote) (`.asy`) files for 2D and 3D sketches and plots, as well as (graph-theoretic) graphs. 2D projection is used instead of proper 3D rendering (the latter is flaky).
* [tikz-cd](https://ctan.org/pkg/tikz-cd) (`.tex` with document class `classes/tikzcd`) files for commutative and Hasse diagrams and automata.
* [forest](https://ctan.org/pkg/forest) (`.tex` with document class `classes/forest`) files for trees.

### Build system

There are two build systems --- the [`Makefile`](./Makefile) and the [`notebook.commands.watcher`](./src/notebook/commands/watcher) (Usage: `uv run nb watcher [--rebuild-all-figures]`) command. The first one is aimed at full builds, i.e. for continuous integration, while the second one is aimed at incremental builds, i.e. for development.

The figures are built using `pdflatex` for speed (saving a second of build time for hundreds of files is worth it), while the monograph is built using `lualatex`. We have implemented some macros in the [`fonts.sty`](./packages/fonts.sty) file to bridge the gap.

Additional metadata is read by [`TryReadMetadataFile`](./packages/metadata.sty) from the `metadata` file, if it exists. Similarly, a list of files to be whitelisted for building read by [`ProcessIncludeOnly`](./packages/compilation.sty) from the `includeonly` file, if it exists.

### Parsers

A lot of the monograph-related code, as well as some of the tools are based on a recursive descent [parser framework](./src/notebook/parsing) created specifically for various (micro)languages in the monograph:

* [Formal grammar schemas](./src/notebook/math/grammars/parsing)
* [First-order logic terms and formulas with schemas](./src/notebook/math/logic/parsing)
* [Lambda calculus terms with schemas](./src/notebook/math/lambda_/parsing)
* [Plain text](./src/notebook/math/nlp/parsing)

Two additional parsers are included:

* (Limited) [LaTeX](./src/notebook/latex/parsing)
* (Opinionated) [BibTeX](./src/notebook/bibtex/parsing)

### LaTeX tools

There is a tool, [`notebook.commands.format_matrices`](./src/notebook/commands/format_matrices) (Usage: `uv run nb format-matrices figures/*.tex`), made specifically for formatting LaTeX arrays and similar environments.

### Bib(La)TeX tools

There is a set of tools, [`notebook.commands.bibtools`](./src/notebook/commands/bibtools) (Usage: `uv run nb bibtools`), consisting of:

* A "formatter" (`... format bibliography bibliography/*.bib`) that handles name and ISBN/ISSN normalization, reference translation (e.g. DOI, mathnet, zbMATH and other URLs to fields) and other mundane tasks. It also emits warnings when it detects mistakes, e.g. an `@article` entry without a `journal` or an `@inbook` entry without a `booktitle`.

* Several BibLaTeX entry fetch tools:
  * `... fetch doi <id>`
  * `... fetch isbn <id>`
  * `... fetch arxiv <id>`.
  * `... fetch mathnet <id>`.
  * `... fetch stackexchange <url>` (supports question and answer URLs).

Some comments should be made about the parser. It was created specifically for maintaining my personal (digital) library and this monograph's sources in particular.

* The rules for entry fields are based on those of BibLaTeX with some additions (e.g. mathnet, zbMATH, jstor).
* The parser only allows the fields from the [`BibEntry`](./src/notebook/bibtex/entry.py) class. Because this tool was built upon years of maintaining references with other improvised tools, however, a lot of (standard and nonstandard) entry properties accumulated.
* The parser auxiliary logic for handling author names via the [`BibAuthor`](./src/notebook/bibtex/author.py) class. This involves parsing and handling each author separately (with `and` acting as a separator). For Cyrillic languages, Latin transliteration is enforced via the `BibAuthor.short` field that gets read and written to the `shortauthor` BibTeX field.
* The parser tries to unescape certain characters like `&` and `@`, while `BibEntry` tries to escape them when serializing. Exceptions for this are the fields marked as "verbatim" such as `url`.
* The parser also supports verbatim fields, i.e. fields with values enclosed in an additional pair of curly braces like `{{value}}` or `"{value}"`. The value inside does not get processed by the author processing mechanism, thus we can treat "corporate names" like `{{Springer Science and Business Media}}` as one.
