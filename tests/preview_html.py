"""Create an inert, self-contained view of the actual synthetic PHP dashboard."""
from html import escape
from html.parser import HTMLParser


class PreviewParser(HTMLParser):
    TAGS = {"html", "head", "title", "body", "header", "main", "section", "div",
            "span", "strong", "p", "h1", "h2", "table", "thead", "tr", "th",
            "tbody", "td", "label", "small", "footer"}
    MAPPED = {"form": "div", "button": "span", "a": "span"}

    def __init__(self, css):
        super().__init__(convert_charrefs=True)
        if any(s in css.lower() for s in ("<", "@import", "url(")):
            raise ValueError("UNSAFE_STYLESHEET")
        self.css = css
        self.out = []
        self.stack = []
        self.styles = 0

    def handle_decl(self, decl):
        if decl.lower() != "doctype html":
            raise ValueError("INVALID_DOCTYPE")
        self.out.append("<!doctype html>")

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if len(values) != len(attrs):
            raise ValueError("DUPLICATE_ATTRIBUTE")
        if tag == "input":
            if values.get("type") == "hidden":
                return  # remove request ID, job ID, CSRF and all hidden fields
            if values.get("type") != "checkbox":
                raise ValueError("UNEXPECTED_INPUT")
            self.out.append('<input type="checkbox" disabled>')
            return
        if tag == "meta":
            if values.get("charset", "").lower() == "utf-8":
                self.out.append('<meta charset="utf-8">')
            elif values.get("name") == "viewport":
                self.out.append('<meta name="viewport" content="width=device-width, initial-scale=1">')
            else:
                raise ValueError("UNEXPECTED_META")
            return
        if tag == "link":
            if values != {"rel": "stylesheet", "href": "style.css"}:
                raise ValueError("UNEXPECTED_LINK")
            self.styles += 1
            self.out.append("<style>" + self.css +
                            ".preview-disabled{opacity:.42}.button{cursor:default}</style>")
            return
        if tag not in self.TAGS and tag not in self.MAPPED:
            raise ValueError("UNEXPECTED_TAG")
        output_tag = self.MAPPED.get(tag, tag)
        retained = {k: v for k, v in values.items() if k in {"class", "role", "scope", "lang"} and v is not None}
        if tag in {"a", "button"}:
            retained["class"] = "button" + (" preview-disabled" if "disabled" in values else "")
            retained["aria-disabled"] = "true"
        parts = "".join(f' {k}="{escape(v, quote=True)}"' for k, v in retained.items())
        self.out.append(f"<{output_tag}{parts}>")
        self.stack.append((tag, output_tag))
        if tag == "head":
            self.out.append('<meta http-equiv="Content-Security-Policy" content="default-src \'none\'; style-src \'unsafe-inline\'; form-action \'none\'; base-uri \'none\'">')
        if tag == "body":
            self.out.append('<p class="notice" role="status">APERÇU STATIQUE - DONNÉES SIMULÉES - ACTIONS INACTIVES</p>')

    def handle_endtag(self, tag):
        if not self.stack or self.stack[-1][0] != tag:
            raise ValueError("UNBALANCED_HTML")
        _, output_tag = self.stack.pop()
        self.out.append(f"</{output_tag}>")

    def handle_data(self, data):
        self.out.append(escape(data, quote=False))

    def handle_startendtag(self, tag, attrs):
        raise ValueError("UNEXPECTED_SELF_CLOSING_TAG")


def make_preview(html, css):
    parser = PreviewParser(css)
    parser.feed(html)
    parser.close()
    if parser.stack or parser.styles != 1:
        raise ValueError("INVALID_DASHBOARD")
    return "".join(parser.out)
