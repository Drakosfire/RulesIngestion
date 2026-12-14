import pytest

from extraction.native_grid import project
from extraction.native_source import build


def cell(y, x, text, header=False, width=1, height=1, group=False):
    return dict(start_row_offset_idx=y, end_row_offset_idx=y+height,
                start_col_offset_idx=x, end_col_offset_idx=x+width, text=text,
                column_header=header, row_section=group)


def table(cells=None):
    if cells is None:
        cells = [cell(0, 0, "A", True), cell(0, 1, "B", True),
                 cell(1, 0, "one"), cell(1, 1, "-")]
    return dict(label="table", data=dict(table_cells=cells,
                num_rows=max(c["end_row_offset_idx"] for c in cells),
                num_cols=max(c["end_col_offset_idx"] for c in cells)))


def doc(*items):
    refs = []
    result = dict(pages={"1": {}, "2": {}}, body=dict(children=refs), texts=[], tables=[])
    for i, item in enumerate(items):
        family = "tables" if item["label"] == "table" else "texts"
        item["self_ref"] = f"#/{family}/{i}"
        item["parent"] = {"$ref": "#/body"}
        item.setdefault("prov", [dict(page_no=1, charspan=[0, len(item.get("text", ""))],
                                      bbox={"l": 0, "r": 10})])
        refs.append({"$ref": item["self_ref"]})
        result[family].append(item)
    return result


def index(document):
    return build(document, "Book", "v1", "digest", {"1": "iii"})


def test_sparse_header_band_and_printed_marker():
    g = project(table([cell(0, 1, "Group", True, 2),
                       cell(1, 0, "Key", True), cell(1, 1, "Min", True),
                       cell(1, 2, "Max", True), cell(2, 0, "a"),
                       cell(2, 1, "1"), cell(2, 2, "-")]))
    assert g["holes"] == [(0, 0)]
    assert g["headers"] == [[1], [0, 2], [0, 3]]
    assert g["cells"][g["entries"][0]["cells"][2]]["text"] == "-"


def test_side_by_side_repeated_fields_and_wrapped_value():
    cells = [cell(0, i, s, True) for i, s in enumerate(["A", "B"] * 2)]
    cells.extend(cell(1, i, s) for i, s in enumerate(["a", "two\nlines", "b", "-"]))
    g = project(table(cells))
    assert [r["cells"] for r in g["entries"]] == [[4, 5], [6, 7]]
    assert g["cells"][5]["text"] == "two\nlines"


def test_subgroup_and_shared_row_key():
    g = project(table(table()["data"]["table_cells"][:2] + [
        cell(1, 0, "Part", width=2, group=True), cell(2, 0, "a", height=2),
        cell(2, 1, "b"), cell(3, 1, "c")]))
    assert [(r["group"], r["cells"]) for r in g["entries"]] == [(2, [3, 4]), (2, [3, 5])]


def test_hold_incomplete_and_conflicting_cells():
    for change in ("missing", "overlap", "width"):
        t = table()
        cells = t["data"]["table_cells"]
        if change == "missing":
            cells.pop()
        elif change == "overlap":
            cells.append(cells[-1])
        else:
            cells[-1]["col_span"] = 2
        g = project(t)
        assert g["issues"] and not g["entries"]


def test_repeated_header_and_explicit_attachment():
    first, second = table(), table()
    first["captions"] = [{"$ref": "#/texts/0"}]
    for c in second["data"]["table_cells"]:
        c["column_header"] = False
    src = index(doc(dict(label="section_header", text="Goods"), first, second))
    left, right = src["tables"].values()
    assert left["attachments"]["captions"] == ["#/texts/0@0"]
    assert right["borrowed"] == left["source"]
    assert right["heading"] == left["heading"] and right["entries"]


@pytest.mark.parametrize("change", ["page", "column", "other", "duplicate"])
def test_do_not_guess_table_parent(change):
    t = table()
    data = doc(dict(label="section_header", text="Goods"), t)
    if change == "page":
        t["prov"][0]["page_no"] = 2
    if change == "column":
        t["prov"][0]["bbox"] = {"l": 12, "r": 20}
    if change == "other":
        t["parent"]["$ref"] = "#/box"
    if change == "duplicate":
        t["prov"] *= 2
    assert all(g["issues"] and not g["entries"] for g in index(data)["tables"].values())


def test_hold_transformed_split_even_when_first_piece_fits():
    item = dict(label="text", text="abc", orig="abbc",
                prov=[dict(page_no=1, charspan=[0, 2]), dict(page_no=2, charspan=[2, 4])])
    assert all(x["held"] for x in index(doc(item))["items"].values())


@pytest.mark.parametrize("kind", ["footnote", "section_header"])
def test_reject_expanded_split_witness(kind):
    witness = dict(label=kind, text="fix", orig="ﬁx",
                   prov=[dict(page_no=1, charspan=[0, 1], bbox=dict(l=0, r=1)),
                         dict(page_no=1, charspan=[1, 2], bbox=dict(l=0, r=1))])
    t = table()
    if kind == "footnote":
        t["footnotes"] = [{"$ref": "#/texts/0"}]
        data = doc(witness, dict(label="section_header", text="Stock"), t)
    else:
        data = doc(witness, t)
    src = index(data)
    assert src["items"]["#/texts/0@0"]["held"]
    assert not next(iter(src["tables"].values()))["entries"]


def test_no_heading_transfer_by_partial_header_or_blank():
    t = table()
    t["data"]["table_cells"].extend([cell(2, 0, "X"), cell(2, 1, "Y")])
    t["data"]["num_rows"] = 3
    for c in t["data"]["table_cells"][:4]:
        c["column_header"] = True
    one, two = index(doc(dict(label="section_header", text="Stock"), table(), t))["tables"].values()
    assert one["entries"] and not two["entries"]
    assert not next(iter(index(doc(dict(label="section_header", text=" "), table()))["tables"].values()))["entries"]


def test_full_original_heading_span_expands_with_its_text():
    h = dict(label="section_header", orig="ﬁx", text="fix",
             prov=[dict(page_no=1, charspan=[0, 2], bbox=dict(l=0, r=10))])
    s = index(doc(h, table()))
    assert s["items"]["#/texts/0@0"]["text"] == "fix"
    assert s["tables"]["#/tables/1@0"]["entries"]
