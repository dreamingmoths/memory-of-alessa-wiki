from re import Match, sub
from helpers import as_string, create_attr_list, ensure_path_and_write

class Document:
    def __init__(self, document_path: str | None = None):
        if document_path is None: return

        with open(document_path) as document_file:
            self.contents = document_file.read()

    def replace_variable(self, name: str, element: Element):
        def replacer(match: Match):
            return element.stringify(indent=match.group(1))

        self.contents = sub(rf"( *).* ⭐️ {name} ⭐️ .*", replacer, self.contents)

    def __str__(self):
        return self.contents

    def write_to(self, document_path: str):
        ensure_path_and_write(document_path, self.contents)

    def clone(self):
        document = Document()
        document.contents = self.contents
        return document

class Element:
    def __init__(self,
                 tag: str = None,
                 id: str = None,
                 class_list: list[str] = None,
                 void: bool = None,
                 fragment=False,
                 children=[], 
                 indent_inner=True,
                 **kwargs):
        self.tag = tag
        self.id = id
        self.class_list = class_list or []
        self.attr_list = create_attr_list(kwargs)
        self.void = void
        self.children = children or []
        self.fragment = fragment
        self.depth = 0
        self.base_indent = "    "
        self.indent_inner = indent_inner

    def __str__(self):
        indent = self.get_indent()
        attr_list = self.attr_list
        attr_list += self.id and [f"id={as_string(self.id)}"] or []
        attr_list += create_attr_list({ "class": " ".join(filter(bool, self.class_list)) })

        attrs = len(attr_list) and " " or ""
        attrs += " ".join(attr_list)

        if self.tag is None:
            result = self.stringify_children()
        else:
            result = f"{indent}<{self.tag}{attrs}"

            if self.void or (self.void is None and not len(self.children)): 
                result += " />"
            else:
                result += ">"
                result = self.add_spacing(result, "\n")
                result += self.stringify_children()
                result = self.add_spacing(result, "\n")
                result = self.add_spacing(result, indent)
                result += f"</{self.tag}>"

        return result

    def stringify(self, indent=""):
        Element.PRINT_INDENT = indent
        result = str(self)
        Element.PRINT_INDENT = ""
        return result

    def stringify_children(self):
        def to_string(child: Element | str):
            if isinstance(child, Element):
                return str(child)
            else:
                return "\n".join(self.get_indent() + line for line in child.splitlines())

        result = "\n".join(map(to_string, self.children))
        if not self.indent_inner:
            result = result.strip()

        return result

    def add_spacing(self, string: str, spacing: str):
        if self.indent_inner: string += spacing
        return string

    def append_child(self, element: Element | str):
        self.children.append(element)
        if isinstance(element, Element):
            element._update_depth(self.depth + 1)
        return element

    def append_children(self, *args):
        for child in args:
            self.append_child(child)

    def _update_depth(self, depth: int):
        self.depth = depth
        for element in self.children:
            if isinstance(element, Element):
                element._update_depth(depth + 1)

    def get_indent(self):
        return Element.PRINT_INDENT + self.base_indent * self.depth

    def text(self, value: str):
        self.append_child(Element(None, children=[value]))
        return self
