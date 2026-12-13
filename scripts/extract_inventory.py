#!/usr/bin/env python3
"""Extract DEX offer inventory from pinned postfiatd.
SPDX-License-Identifier: MIT
"""
import argparse, json, re, sys
from pathlib import Path
PIN = "0085a1ff885d6a446369cf73a4430f75af22be55"
INPUT_FILES = [
 "include/xrpl/protocol/detail/transactions.macro",
 "include/xrpl/protocol/detail/ledger_entries.macro",
 "include/xrpl/protocol/detail/features.macro",
 "include/xrpl/protocol/TxFlags.h",
 "include/xrpl/protocol/LedgerFormats.h",
 "include/xrpl/protocol/Quality.h",
 "include/xrpl/protocol/TER.h",
 "src/libxrpl/protocol/Quality.cpp",
 "src/libxrpl/ledger/View.cpp",
 "src/xrpld/app/tx/detail/CreateOffer.cpp",
 "src/xrpld/app/tx/detail/CancelOffer.cpp",
 "src/xrpld/rpc/detail/Handler.cpp",
]
TX = "include/xrpl/protocol/detail/transactions.macro"
LE = "include/xrpl/protocol/detail/ledger_entries.macro"
FE = "include/xrpl/protocol/detail/features.macro"
TF = "include/xrpl/protocol/TxFlags.h"
LF = "include/xrpl/protocol/LedgerFormats.h"
QH = "include/xrpl/protocol/Quality.h"
QC = "src/libxrpl/protocol/Quality.cpp"
VW = "src/libxrpl/ledger/View.cpp"
CO = "src/xrpld/app/tx/detail/CreateOffer.cpp"
CA = "src/xrpld/app/tx/detail/CancelOffer.cpp"
HA = "src/xrpld/rpc/detail/Handler.cpp"
ANCHORS = [
 ("offer create tx", TX, r"TRANSACTION\(ttOFFER_CREATE, 7,"),
 ("offer cancel tx", TX, r"TRANSACTION\(ttOFFER_CANCEL, 8,"),
 ("ltOFFER", LE, r"LEDGER_ENTRY\(ltOFFER, 0x006f,"),
 ("ltDIR_NODE", LE, r"LEDGER_ENTRY\(ltDIR_NODE, 0x0064,"),
 ("tfPassive", TF, r"tfPassive\s+= 0x00010000"),
 ("tfImmediateOrCancel", TF, r"tfImmediateOrCancel\s+= 0x00020000"),
 ("tfFillOrKill", TF, r"tfFillOrKill\s+= 0x00040000"),
 ("tfSell", TF, r"tfSell\s+= 0x00080000;"),
 ("tfHybrid", TF, r"tfHybrid\s+= 0x00100000"),
 ("offer mask", TF, r"tfOfferCreateMask ="),
 ("lsfPassive", LF, r"lsfPassive = 0x00010000"),
 ("lsfSell", LF, r"lsfSell = 0x00020000"),
 ("lsfHybrid", LF, r"lsfHybrid = 0x00040000"),
 ("QUALITY_ONE", QH, r"#define QUALITY_ONE 1'000'000'000"),
 ("minTickSize", QH, r"minTickSize = 3"),
 ("maxTickSize", QH, r"maxTickSize = 16"),
 ("quality inverse comment", QH, r"stored using a custom floating point representation,"),
 ("quality increment decrements", QC, r"--m_value;"),
 ("quality round mod", QC, r"mantissa \+= mod\[digits\] - 1;"),
 ("hasExpired boundary", VW, r"view\.parentCloseTime\(\) >= tp\{d\{\*exp\}\}"),
 ("offerDelete owner count", VW, r"adjustOwnerCount\(view, view\.peek\(keylet::account\(owner\)\), -1, j\);"),
 ("domain gate", CO, r"!ctx\.rules\.enabled\(featurePermissionedDEX\)\)"),
 ("hybrid mask gate", CO, r"return tfOfferCreateMask \| tfHybrid;"),
 ("hybrid needs domain", CO, r"tx\.isFlag\(tfHybrid\) && !tx\.isFieldPresent\(sfDomainID\)"),
 ("ioc fok both", CO, r"both IoC and FoK set"),
 ("expiration zero", CO, r"tx\.getFieldU32\(sfExpiration\) == 0"),
 ("cancel seq zero", CO, r"cancelSequence && \*cancelSequence == 0"),
 ("xrp xrp redundant", CO, r"redundant \(XRP for XRP\)"),
 ("iou iou redundant", CO, r"return temREDUNDANT;"),
 ("bad currency", CO, r"return temBAD_CURRENCY;"),
 ("bad issuer", CO, r"return temBAD_ISSUER;"),
 ("preclaim unfunded", CO, r"Offers must be at least partially funded"),
 ("preclaim cancel seq", CO, r"uAccountSequence <= \*cancelSequence"),
 ("expired depositpreauth gate", CO, r"featureDepositPreauth\)\n\s+\? TER\{tecEXPIRED\}"),
 ("domain membership", CO, r"permissioned_dex::accountInDomain\("),
 ("flowcross unfunded recheck", CO, r"Not crossing: taker is unfunded"),
 ("transfer rate sendmax", CO, r"gatewayXferRate = transferRate\(psb, sendMax\.getIssuer\(\)\);"),
 ("passive threshold increment", CO, r"\+\+threshold;"),
 ("sell deliver native max", CO, r"deliver = STAmount\{STAmount::cMaxNative\};"),
 ("sell deliver iou half max", CO, r"STAmount::cMaxValue / 2,"),
 ("partial payment not fok", CO, r"!\(txFlags & tfFillOrKill\),  // partial payment"),
 ("removable offers delete", CO, r"for \(auto const& toRemove : result\.removableOffers\)"),
 ("reduced offers fix", CO, r"psb\.rules\(\)\.enabled\(fixReducedOffersV1\)"),
 ("cancel before expiry", CO, r"Process a cancellation request that's passed along with an offer"),
 ("tick size init max", CO, r"std::uint8_t uTickSize = Quality::maxTickSize;"),
 ("tick rounded zero", CO, r"Offer rounded to zero"),
 ("fully crossed", CO, r"Offer fully crossed!"),
 ("fok killed fix1578", CO, r"sb\.rules\(\)\.enabled\(fix1578\)"),
 ("ioc killed feature", CO, r"featureImmediateOfferKilled\)"),
 ("reserve owner plus one", CO, r"accountReserve\(sleCreator->getFieldU32\(sfOwnerCount\) \+ 1\)"),
 ("insuf reserve", CO, r"result = tecINSUF_RESERVE_OFFER;"),
 ("original rate book", CO, r"keylet::quality\(keylet::book\(book\), uRate\)"),
 ("owner count increment", CO, r"adjustOwnerCount\(sb, sleCreator, 1, viewJ\);"),
 ("cancel missing sequence", CA, r"missing sequence"),
 ("cancel seq invalid", CA, r"\(\*sle\)\[sfSequence\] <= offerSequence"),
 ("cancel missing offer success", CA, r"can't be found\."),
 ("account_offers rpc", HA, r'\{"account_offers"'),
 ("book_offers rpc", HA, r'\{"book_offers"'),
 ("PermissionedDEX feature", FE, r"XRPL_FEATURE\(PermissionedDEX,"),
 ("ImmediateOfferKilled feature", FE, r"XRPL_FEATURE\(ImmediateOfferKilled,"),
 ("fix1578 feature", FE, r"XRPL_FIX\s+\(1578,"),
]
def fail(m):
    print(f"extract_inventory: FAIL: {m}", file=sys.stderr); sys.exit(1)
def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--source", required=True); ap.add_argument("--out", required=True)
    a = ap.parse_args(); src, out = Path(a.source), Path(a.out); texts = {}
    for rel in INPUT_FILES:
        p = src / rel
        if not p.is_file(): fail(f"missing input {rel}")
        texts[rel] = p.read_text()
    constants = {}
    for name, rel, pat in [
        ("QUALITY_ONE", QH, r"#define QUALITY_ONE ([\d']+)"),
        ("minTickSize", QH, r"minTickSize = (\d+)"),
        ("maxTickSize", QH, r"maxTickSize = (\d+)")]:
        m = re.search(pat, texts[rel])
        if not m: fail(name)
        constants[name] = int(m.group(1).replace("'", ""))
    if constants != {"QUALITY_ONE": 1000000000, "minTickSize": 3, "maxTickSize": 16}:
        fail(f"constants {constants}")
    txs = []
    for m in re.finditer(r"TRANSACTION\((ttOFFER_\w+),\s*(\d+),\s*(\w+),.*?\(\{(.*?)\}\)\)", texts[TX], re.S):
        fields = re.findall(r"\{(sf\w+),\s*(soe\w+)", m.group(4))
        txs.append({"type": m.group(1), "code": int(m.group(2)), "name": m.group(3),
                    "fields": [{"field": f, "requirement": r} for f, r in fields]})
    if [t["code"] for t in txs] != [7, 8]: fail(f"tx {txs}")
    entries = []
    for m in re.finditer(r"LEDGER_ENTRY\((lt(?:OFFER|DIR_NODE)),\s*(0x[0-9A-Fa-f]+),\s*(\w+),\s*\w+,\s*\(\{(.*?)\}\)\)", texts[LE], re.S):
        fields = re.findall(r"\{(sf\w+),\s*(soe\w+)", m.group(4))
        entries.append({"type": m.group(1), "code": m.group(2), "name": m.group(3),
                        "fields": [{"field": f, "requirement": r} for f, r in fields]})
    if [e["type"] for e in entries] != ["ltDIR_NODE", "ltOFFER"]: fail(f"entries {entries}")
    want_feats = ["PermissionedDEX", "ImmediateOfferKilled", "DepositPreauth",
                  "ReducedOffersV1", "ReducedOffersV2", "1578"]
    feats = []
    for m in re.finditer(r"XRPL_(FEATURE|FIX)\s*\(\s*(\w+),\s*Supported::(\w+),\s*VoteBehavior::(\w+)\)", texts[FE]):
        if m.group(2) in want_feats:
            feats.append({"kind": m.group(1), "name": m.group(2),
                          "supported": m.group(3), "vote": m.group(4)})
    if sorted(f["name"] for f in feats) != sorted(want_feats): fail(f"feats {feats}")
    flags = {}
    for name, rel in [("tfPassive", TF), ("tfImmediateOrCancel", TF), ("tfFillOrKill", TF),
                      ("tfSell", TF), ("tfHybrid", TF),
                      ("lsfPassive", LF), ("lsfSell", LF), ("lsfHybrid", LF)]:
        m = re.search(rf"{name}\s+= (0x[0-9A-Fa-f]+)", texts[rel])
        if not m: fail(name)
        flags[name] = int(m.group(1), 16)
    code_names = ["temINVALID_FLAG", "temBAD_EXPIRATION", "temBAD_SEQUENCE", "temBAD_AMOUNT",
                  "temBAD_OFFER", "temREDUNDANT", "temBAD_CURRENCY", "temBAD_ISSUER",
                  "tecFROZEN", "tecUNFUNDED_OFFER", "tecEXPIRED", "tecNO_PERMISSION",
                  "tecKILLED", "tecINSUF_RESERVE_OFFER", "tecDIR_FULL", "tefINTERNAL"]
    codes = [c for c in code_names if re.search(rf"\b{c}\b", texts["include/xrpl/protocol/TER.h"])]
    if codes != code_names: fail(f"codes {codes}")
    rpc = [r for r in ["account_offers", "book_offers"] if f'{{"{r}"' in texts[HA]]
    if len(rpc) != 2: fail(f"rpc {rpc}")
    anchors = []
    for label, rel, pat in ANCHORS:
        hits = [i + 1 for i, ln in enumerate(texts[rel].splitlines()) if re.search(pat, ln)]
        # multi-line pattern fallback
        if not hits and "\\n" in pat:
            m = re.search(pat, texts[rel])
            if m: hits = [texts[rel][:m.start()].count("\n") + 1]
        if len(hits) != 1: fail(f"anchor {label} hits {hits}")
        anchors.append({"label": label, "file": rel, "line": hits[0]})
    inv = {"pin": PIN, "input_files": INPUT_FILES, "constants": constants,
           "transactions": txs, "ledger_entries": entries, "features": feats,
           "flags": flags, "result_codes": codes, "rpc": rpc, "anchors": anchors}
    (out / "scripts" / "outputs").mkdir(parents=True, exist_ok=True)
    (out / "scripts" / "outputs" / "inventories.json").write_text(
        json.dumps(inv, indent=2, sort_keys=True) + "\n")
    lines = [f"# DEX Offer Inventory (pinned {PIN})", "",
             "Script-extracted from pinned git objects; regenerated in CI with empty diff.", "",
             "## Constants", ""]
    for k in sorted(constants): lines.append(f"- {k} = {constants[k]}")
    lines += ["", "## Transactions", ""]
    for t in txs:
        lines.append(f"- {t['type']} code {t['code']} {t['name']}: " +
                     ", ".join(f"{f['field']} {f['requirement']}" for f in t["fields"]))
    lines += ["", "## Ledger entries", ""]
    for e in entries:
        lines.append(f"- {e['type']} {e['code']} {e['name']}: " +
                     ", ".join(f"{f['field']} {f['requirement']}" for f in e["fields"]))
    lines += ["", "## Features", ""]
    for f in feats: lines.append(f"- {f['kind']} {f['name']} supported={f['supported']} vote={f['vote']}")
    lines += ["", "## Flags", ""]
    for k in sorted(flags): lines.append(f"- {k} = 0x{flags[k]:08x}")
    lines += ["", "## Result codes", "", ", ".join(codes), "", "## RPC", "", ", ".join(rpc),
              "", "## Anchors", ""]
    for an in anchors: lines.append(f"- {an['label']}: {an['file']}:{an['line']}")
    (out / "dex-inventory.md").write_text("\n".join(lines) + "\n")
    print(f"extract_inventory: pinned commit {PIN}")
    print(f"extract_inventory: input files {len(INPUT_FILES)}")
    print(f"extract_inventory: constants {len(constants)} asserted")
    for k in sorted(constants): print(f"extract_inventory: constant {k}={constants[k]}")
    print(f"extract_inventory: transactions {len(txs)} codes {[t['code'] for t in txs]}")
    print(f"extract_inventory: ledger entries {len(entries)} {[e['type'] for e in entries]}")
    print(f"extract_inventory: feature rows {len(feats)}")
    print(f"extract_inventory: flags {len(flags)}")
    print(f"extract_inventory: result codes {len(codes)} {codes}")
    print(f"extract_inventory: rpc {rpc}")
    print(f"extract_inventory: anchors {len(anchors)} resolved")
    print("extract_inventory: ALL CHECKS PASSED")
if __name__ == "__main__":
    main()
