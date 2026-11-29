"""Research-only entry point built from the existing HelloWorld functions."""
from helloworld.greet import hello_many, shout
from helloworld.names import clean_name


def greet_group(primary, secondary, loud=False):
    first = clean_name(primary)
    second = clean_name(secondary)
    names = []
    if first:
        names.append(first)
    if second:
        names.append(second)
    greeting = hello_many(names)
    if loud:
        return shout(greeting)
    return greeting
