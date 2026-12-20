from notebook.math.lambda_.parsing import parse_variable, parse_variable_placeholder
from notebook.support.variable_factory import VariableFactory

variable_factory = VariableFactory(parse_variable)
variable_placeholder_factory = VariableFactory(parse_variable_placeholder)
