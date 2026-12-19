import click

from notebook.commands.common.exception_handling import with_cli_exception_handler
from notebook.exceptions import NotebookError

from .bibtools import bibtools
from .coderefs import coderefs
from .find_obsolete_figures import find_obsolete_figures
from .format_matrices import format_matrices
from .watcher import watch


# We want the commands accessible from one point, but still allow them to be separate.
# So, instead of using `@nb.command` annotations, we manually insert the commands we want.
@click.group()
@click.pass_context
def nb(ctx: click.Context) -> None:
    ctx.with_resource(with_cli_exception_handler(NotebookError))


nb.commands.update({
    'bibtools': bibtools,
    'coderefs': coderefs,
    'find-obsolete-figures': find_obsolete_figures,
    'format-matrices': format_matrices,
    'watcher': watch,
})
