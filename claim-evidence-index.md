# Claim-Evidence Index

| Claim | Source permalink | Evidence |
|---|---|---|
| C1 | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/include/xrpl/protocol/detail/transactions.macro#L147 | inventory tx/entries |
| C2 | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/include/xrpl/protocol/TxFlags.h#L98 | placed_offer_flags |
| C3 | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/CreateOffer.cpp#L76 | offer_preflight |
| C4 | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/include/xrpl/protocol/Quality.h#L102 | quality_rate, quality_ordering |
| C5 | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/CreateOffer.cpp#L370 | passive_threshold |
| C6 | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/CreateOffer.cpp#L653 | tick_round_mantissa, tick_size_min, tick_rounded_side |
| C7 | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/CreateOffer.cpp#L486 | cross_remainder_buy, cross_remainder_sell |
| C8 | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/CreateOffer.cpp#L765 | cross_outcome |
| C9 | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/CreateOffer.cpp#L798 | fok_ioc_remainder, fok_sandbox |
| C10 | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/libxrpl/ledger/View.cpp#L180 | offer_expiry |
| C11 | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/CreateOffer.cpp#L613 | create_cancel_before_expiry |
| C12 | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/CreateOffer.cpp#L182 | offer_preclaim |
| C13 | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/CreateOffer.cpp#L340 | flowcross_unfunded_recheck, cross_exhausted |
| C14 | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/CreateOffer.cpp#L351 | transfer_rate_sendmax |
| C15 | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/CreateOffer.cpp#L397 | sell_deliver_cap, partial_payment_arg, cross_paths |
| C16 | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/CreateOffer.cpp#L823 | reserve_gate |
| C17 | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/CreateOffer.cpp#L878 | book_original_rate, owner_count_delta |
| C18 | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/CancelOffer.cpp#L33 | offer_cancel |
| C19 | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/CreateOffer.cpp#L50 | domain_feature_gate, hybrid_flag_mask, hybrid_books |
| C20 | https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/CreateOffer.cpp#L426 | removable_offers; inventory rpc |

All harness cases in scripts/outputs/dex_harness.log with full 64-char SHA-256; inventory anchors in dex-inventory.md.
