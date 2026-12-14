from extraction.table_candidates import candidates
from scripts.compare_native_tables import compare


def fixture():
    items = {}
    def item(key, kind, text="", x=1, y=1, page=1):
        items[key] = dict(kind=kind, page=page, container="body", text=text, held=False,
                          parent=None, path=[], box=dict(l=x, r=x+5, t=y, coord_origin="TOPLEFT"))

    item("h1", "section_header", "Band 1")
    item("g", "table")
    item("h2", "section_header", "Band 2")
    item("a", "text", "Item")
    item("b", "text", "Group", 20)
    item("c", "text", "Key", 40)
    item("one", "text", "Outer ring", y=10)
    item("two", "text", "Plain -", 20, 10)
    item("three", "text", "Inner ring", y=20)
    item("four", "text", "Round", 20, 20)
    item("five", "text", "-", 40, 20)
    g = dict(entries=[dict(row=1, cells=[0,1,2])], signature=["Item", "Group", "Key"],
             cells=[dict(text=s) for s in ("Ring", "Plain", "-")], heading="h1")
    return dict(items=items, tables={"g": g}, pages={1: list(items)})


def test_literal_fused_suffix_and_adjacent_row_remain_separate():
    data = fixture()
    data["table_candidates"] = candidates(data)
    rows = data["table_candidates"]["h2"]["rows"]
    assert rows[0][-2:] == [("two", 0, 5), ("two", 6, 7)]
    assert rows[1][0] == ("three", 0, 10)
    inventory = {"1": [dict(owner="Band 2", headers=["Item", "Group", "Key"],
                            rows=[["Inner ring", "Round", "-"]])]}
    result = compare(data, inventory)["1"]
    assert result["direct"] == 0 and result["candidate"] == 1


def test_unknown_suffix_and_misaligned_column_are_held():
    data = fixture()
    data["items"]["two"]["text"] = "Unseen -"
    data["items"]["four"]["box"]["l"] = 38
    found = candidates(data)["h2"]
    assert not found["rows"] and len(found["held"]) == 2


def test_page_carryover_needs_adjacent_numbered_siblings():
    data = fixture()
    data["pages"] = {1: ["h1", "g"], 2: ["next", "h2"]}
    data["items"]["h2"]["page"] = 2
    data["items"]["next"] = dict(data["items"]["g"], page=2)
    data["tables"]["next"] = dict(
        entries=[], issues=["unresolved_heading"], signature=["Item", "Group", "Key"],
        holes=[], cells=[dict(text=str(n), start_row_offset_idx=n//3, start_col_offset_idx=n%3)
                         for n in range(6)])
    assert candidates(data)["next"]["heading"] == "h1"
    assert not data["tables"]["next"]["entries"]
    data["items"]["h2"]["text"] = "Different 2"
    assert "next" not in candidates(data)


def test_neighboring_panel_and_intervening_prose():
    data = fixture()
    data["items"]["five"]["box"]["l"] = 400
    assert candidates(data)["h2"]["held"] == [["three", "four", "five"]]
    data["items"]["grid"] = dict(data["items"]["g"], parent="h2")
    data["tables"]["grid"] = dict(
        entries=[], issues=["unresolved_heading"], signature=["Item", "Group", "Key"],
        holes=[], heading=None, cells=[dict(text=str(n), start_row_offset_idx=n//3,
                                          start_col_offset_idx=n%3) for n in range(6)])
    data["pages"][1].append("grid")
    assert "grid" not in candidates(data)
    data["items"]["five"]["box"]["l"] = 40
    data["items"]["prose"] = dict(data["items"]["five"], text="unrelated",
                                    box=dict(l=1, r=10, t=90, coord_origin="TOPLEFT"))
    data["pages"][1].insert(-1, "prose")
    assert "grid" not in candidates(data)


def test_numeric_token_boundary():
    data = fixture()
    data["table_candidates"] = {}
    data["tables"]["g"]["cells"][2]["text"] = "11/2"
    inventory = {"1": [dict(owner="Band 1", headers=["Item", "Group", "Key"],
                            rows=[["Ring", "Plain", "1 1/2"]])]}
    result = compare(data, inventory)["1"]
    assert result["missing"] == result["unmatched"] == 1
