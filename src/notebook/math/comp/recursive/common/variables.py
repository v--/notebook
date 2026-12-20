from notebook.math.comp.recursive.variable import Variable


def __getattr__(name: str) -> Variable:
    return Variable(name)
