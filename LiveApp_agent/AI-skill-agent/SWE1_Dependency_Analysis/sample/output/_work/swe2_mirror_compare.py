# Compare the mirror inside dep_scan (graph --format json --swe2-view) with the real SWE.2 tool output (JSON files).
import json, sys
W = "sample/output/_work/"
mine = json.load(open(W + "graph_tool_output.json", encoding="utf-8"))
views = {v["file"]: v for v in mine["swe2_view"] + mine["swe2_view_merged"]}
pairs = [("LD_SWE1_LiveGuardian_SRS.md", "swe2_LD_SWE1_LiveGuardian_SRS.json"),
         ("LD_SWE1_LiveSessionLifecycle_SRS.md", "swe2_LD_SWE1_LiveSessionLifecycle_SRS.json"),
         ("ALL FILES (hypothetical merge)", "swe2_merged_all_in_one.json")]
ok = True
for name, jf in pairs:
    real = json.load(open(W + jf, encoding="utf-8"))
    v = views[name]
    order = [u["usecase_id"] for u in real["processing_order"]]
    g_eq = {k: sorted(x) for k, x in real["dependency_graph"].items()} == {k: sorted(x) for k, x in v["graph"].items()}
    o_eq = order == v["uc_order"]
    c_eq = sorted(sorted(set(c)) for c in real["cycles_detected"]) == sorted(sorted(set(c)) for c in v["cycles"])
    print(f"{name}: graph equal={g_eq}; UC order equal={o_eq}; cycles equal (as node sets)={c_eq}; real cycles={len(real['cycles_detected'])}")
    ok = ok and g_eq and o_eq and c_eq
print("ALL EQUAL" if ok else "MISMATCH")
sys.exit(0 if ok else 1)
