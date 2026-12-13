# Postfiatd DEX Offer Lifecycle Pack

[![CI](https://github.com/araupooo/postfiatd-dex-offer-lifecycle/actions/workflows/ci.yml/badge.svg)](https://github.com/araupooo/postfiatd-dex-offer-lifecycle/actions/workflows/ci.yml)

Source-referenced assessment of postfiatd DEX offer creation, crossing,
quality ordering, passive/IOC/FOK/sell semantics, expiration and
cancellation, pinned to `0085a1ff885d6a446369cf73a4430f75af22be55`.

- [Report](dex-report.md) — findings C1-C20
- [Inventory](dex-inventory.md) — script-extracted surface
- [Claim-evidence index](claim-evidence-index.md)
- [Permalinks](PERMALINKS.md)
- [Fresh-clone reproduction](fresh-clone-repro.md)
- Logs: [extract_inventory.log](scripts/outputs/extract_inventory.log),
  [dex_harness.log](scripts/outputs/dex_harness.log),
  [SHA256SUMS](scripts/outputs/SHA256SUMS),
  [inventories.json](scripts/outputs/inventories.json)

Reproduce: `cd scripts && sh run_all.sh --verify-digests`
(183 harness cases, 0 failures, 183 distinct digests; inventory
regenerated from pinned git objects with empty diff; tamper and
shrunk-manifest negative tests rejected.)
