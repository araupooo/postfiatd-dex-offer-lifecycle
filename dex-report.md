# Postfiatd DEX Offer Lifecycle Report

Pinned to postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`. Exact-rational model; not bit-exact
STAmount/Quality encoding (see Limitations). Harness: 183 cases,
0 failures, 183 distinct digests/vectors.

## Findings

### C1
OfferCreate code 7 (TakerPays/TakerGets required; Expiration/OfferSequence/DomainID optional), OfferCancel code 8 (OfferSequence required); ltOFFER 0x006f 12 offer-specific fields, ltDIR_NODE 0x0064.
Source: https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/include/xrpl/protocol/detail/transactions.macro#L147 · Cases: inventory tx/entries

### C2
Flags tfPassive 0x10000, tfImmediateOrCancel 0x20000, tfFillOrKill 0x40000, tfSell 0x80000, tfHybrid 0x100000; placed lsfPassive 0x10000, lsfSell 0x20000, lsfHybrid 0x40000 — tfSell and lsfSell differ.
Source: https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/include/xrpl/protocol/TxFlags.h#L98 · Cases: placed_offer_flags

### C3
Preflight order: hybrid-without-domain and IOC+FOK temINVALID_FLAG, expiration 0 temBAD_EXPIRATION, cancel-seq 0 temBAD_SEQUENCE, illegal-net amounts temBAD_AMOUNT, XRP/XRP and non-positive temBAD_OFFER, same-issue temREDUNDANT, bad currency/issuer.
Source: https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/CreateOffer.cpp#L76 · Cases: offer_preflight

### C4
Logical quality = TakerGets/TakerPays, but getRate(TakerGets,TakerPays) encodes decoded rate TakerPays/TakerGets (STAmount.cpp:500-516); stored value lower = better for taker; QUALITY_ONE=1e9; operator++ decrements stored value (Quality.cpp:41-46).
Source: https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/include/xrpl/protocol/Quality.h#L102 · Cases: quality_rate, quality_ordering

### C5
Passive threshold incremented one quality step: equal-quality counter offers do not cross a passive offer, strictly better do.
Source: https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/CreateOffer.cpp#L370 · Cases: passive_threshold

### C6
Tick size = min(16, both issuers' TickSize), applied only if <16; Quality::round ceils mantissa to tick modulus; sell rounds TakerPays, buy rounds TakerGets; rounding to zero returns success with nothing placed.
Source: https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/CreateOffer.cpp#L653 · Cases: tick_round_mantissa, tick_size_min, tick_rounded_side

### C7
Buy remainder: out reduced by actual out, in recomputed at original rate; sell remainder: in reduced by non-gateway in, out recomputed; harness whole-unit floor (fixReducedOffersV1) / ceil vectors are native-drops only, IOU rounding is issue-dependent.
Source: https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/CreateOffer.cpp#L486 · Cases: cross_remainder_buy, cross_remainder_sell

### C8
Fully crossed when either post-cross remainder is zero; negative post-cross remainder is tefINTERNAL (intermediate negatives are clamped inside flowCross).
Source: https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/CreateOffer.cpp#L765 · Cases: cross_outcome

### C9
FOK remainder: tecKILLED under fix1578, else tesSUCCESS unplaced, and only cancel-sandbox (fees/removable deletions) is applied. IOC remainder cancelled; tecKILLED only if nothing crossed and ImmediateOfferKilled enabled.
Source: https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/CreateOffer.cpp#L798 · Cases: fok_ioc_remainder, fok_sandbox

### C10
Expiry is parentCloseTime >= Expiration; expired create returns tecEXPIRED only under DepositPreauth (borrowed amendment), else tesSUCCESS no-op.
Source: https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/libxrpl/ledger/View.cpp#L180 · Cases: offer_expiry

### C11
Without DepositPreauth, create's cancel-sequence is processed before apply's expiry check, so an expired OfferCreate still deletes the named offer; with DepositPreauth, preclaim returns tecEXPIRED and apply/cancel is never reached.
Source: https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/CreateOffer.cpp#L613 · Cases: create_cancel_before_expiry

### C12
Preclaim order: global freeze tecFROZEN, TakerGets funds <=0 tecUNFUNDED_OFFER, cancel-seq >= account sequence temBAD_SEQUENCE, expiry, receive-asset acceptance, then domain membership tecNO_PERMISSION.
Source: https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/CreateOffer.cpp#L182 · Cases: offer_preclaim

### C13
Crossing rechecks taker balance (fee may unfund): <=0 tecUNFUNDED_OFFER; exhausted after crossing clears both remainder sides.
Source: https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/CreateOffer.cpp#L340 · Cases: flowcross_unfunded_recheck, cross_exhausted

### C14
Transfer rate: sendMax = in * issuer rate (non-native, account not issuer), threshold quality computed on sendMax, sendMax capped at balance.
Source: https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/CreateOffer.cpp#L351 · Cases: transfer_rate_sendmax

### C15
Sell deliver cap is cMaxNative for XRP, cMaxValue/2 for IOU (transfer rate <=200% assumption in comment); partial payment disabled only for FOK; non-XRP pair adds XRP intermediate path.
Source: https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/CreateOffer.cpp#L397 · Cases: sell_deliver_cap, partial_payment_arg, cross_paths

### C16
Reserve gate uses prior balance vs reserve(ownerCount+1): insufficient and not crossed tecINSUF_RESERVE_OFFER; insufficient but crossed returns tesSUCCESS and remainder is silently not placed.
Source: https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/CreateOffer.cpp#L823 · Cases: reserve_gate

### C17
Placed offer goes in book directory at original pre-cross rate; owner count +1 on place, -1 on delete.
Source: https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/CreateOffer.cpp#L878 · Cases: book_original_rate, owner_count_delta

### C18
OfferCancel: sequence 0 or >= account sequence temBAD_SEQUENCE; missing offer is tesSUCCESS; found offer deleted.
Source: https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/CancelOffer.cpp#L33 · Cases: offer_cancel

### C19
DomainID without PermissionedDEX rejected in checkExtraFeatures; tfHybrid masked invalid without the feature; hybrid offers sit in domain book plus open book via AdditionalBooks.
Source: https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/CreateOffer.cpp#L50 · Cases: domain_feature_gate, hybrid_flag_mask, hybrid_books

### C20
Stale/removable counter offers encountered in crossing are deleted in both sandboxes; RPC account_offers and book_offers are USER role.
Source: https://github.com/postfiatorg/postfiatd/blob/0085a1ff885d6a446369cf73a4430f75af22be55/src/xrpld/app/tx/detail/CreateOffer.cpp#L426 · Cases: removable_offers; inventory rpc

## Limitations
Exact-rational amounts/quality, not bit-exact STAmount rounding or
Quality mantissa/exponent encoding except tick-round mantissa model;
payment-engine flow internals, trustline/freeze state and domain
membership are predicate-modelled; SHA256SUMS covers four deterministic
outputs only; offline mode prints PARTIAL VERIFICATION ONLY.
