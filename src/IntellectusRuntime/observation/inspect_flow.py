"""Create a standalone, offline graph of a saved wording review."""
import argparse
import json
from pathlib import Path

if not __package__:  # Direct script or local unittest discovery.
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from IntellectusRuntime.review.semantic_flow import from_review
from IntellectusRuntime.observation.verify_review import verify
from IntellectusRuntime.review.tool_proxy import strict_object


def report(review):
    verify(review)
    return render(from_review(review), "Reconstructed from one saved wording review. The order of the review stages is preserved. Unrecorded times and earlier turns are unavailable. The draft and all reviewer responses are private.")


def render(graph, caption):
    from html import escape
    folder=Path(__file__).parent
    css=(folder/"flow.css").read_text(encoding="utf-8-sig")
    script=(folder/"flow.js").read_text(encoding="utf-8-sig")
    payload=json.dumps(graph,ensure_ascii=True).replace("<",r"\u003c")
    return f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Intellectus · Behavioral flow</title><style>{css}
body{{background:#f2f6f4;margin:3% auto;width:94%;max-width:1500px;font:15px/1.5 "Segoe UI",sans-serif;color:#35555b}}
</style><div id="flow"></div>
<p>{escape(caption)}</p>
<script>{script}
flowViewer(document.getElementById("flow"),{payload},"saved",true);
</script></html>"""


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("review",type=Path)
    p.add_argument("output",type=Path)
    args=p.parse_args()
    if args.output.suffix.lower()!=".html" or args.output.resolve()==args.review.resolve():
        p.error("Choose a separate HTML output file")
    value=json.loads(args.review.read_text(encoding="utf8"),object_pairs_hook=strict_object)
    args.output.write_text(report(value),encoding="utf8")
