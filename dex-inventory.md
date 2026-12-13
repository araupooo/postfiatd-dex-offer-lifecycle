# DEX Offer Inventory (pinned 0085a1ff885d6a446369cf73a4430f75af22be55)

Script-extracted from pinned git objects; regenerated in CI with empty diff.

## Constants

- QUALITY_ONE = 1000000000
- maxTickSize = 16
- minTickSize = 3

## Transactions

- ttOFFER_CREATE code 7 OfferCreate: sfTakerPays soeREQUIRED, sfTakerGets soeREQUIRED, sfExpiration soeOPTIONAL, sfOfferSequence soeOPTIONAL, sfDomainID soeOPTIONAL
- ttOFFER_CANCEL code 8 OfferCancel: sfOfferSequence soeREQUIRED

## Ledger entries

- ltDIR_NODE 0x0064 DirectoryNode: sfOwner soeOPTIONAL, sfTakerPaysCurrency soeOPTIONAL, sfTakerPaysIssuer soeOPTIONAL, sfTakerGetsCurrency soeOPTIONAL, sfTakerGetsIssuer soeOPTIONAL, sfExchangeRate soeOPTIONAL, sfIndexes soeREQUIRED, sfRootIndex soeREQUIRED, sfIndexNext soeOPTIONAL, sfIndexPrevious soeOPTIONAL, sfNFTokenID soeOPTIONAL, sfPreviousTxnID soeOPTIONAL, sfPreviousTxnLgrSeq soeOPTIONAL, sfDomainID soeOPTIONAL
- ltOFFER 0x006f Offer: sfAccount soeREQUIRED, sfSequence soeREQUIRED, sfTakerPays soeREQUIRED, sfTakerGets soeREQUIRED, sfBookDirectory soeREQUIRED, sfBookNode soeREQUIRED, sfOwnerNode soeREQUIRED, sfPreviousTxnID soeREQUIRED, sfPreviousTxnLgrSeq soeREQUIRED, sfExpiration soeOPTIONAL, sfDomainID soeOPTIONAL, sfAdditionalBooks soeOPTIONAL

## Features

- FEATURE PermissionedDEX supported=yes vote=DefaultNo
- FIX ReducedOffersV2 supported=yes vote=DefaultYes
- FIX ReducedOffersV1 supported=yes vote=DefaultYes
- FEATURE ImmediateOfferKilled supported=yes vote=DefaultYes
- FIX 1578 supported=yes vote=DefaultYes
- FEATURE DepositPreauth supported=yes vote=DefaultYes

## Flags

- lsfHybrid = 0x00040000
- lsfPassive = 0x00010000
- lsfSell = 0x00020000
- tfFillOrKill = 0x00040000
- tfHybrid = 0x00100000
- tfImmediateOrCancel = 0x00020000
- tfPassive = 0x00010000
- tfSell = 0x00080000

## Result codes

temINVALID_FLAG, temBAD_EXPIRATION, temBAD_SEQUENCE, temBAD_AMOUNT, temBAD_OFFER, temREDUNDANT, temBAD_CURRENCY, temBAD_ISSUER, tecFROZEN, tecUNFUNDED_OFFER, tecEXPIRED, tecNO_PERMISSION, tecKILLED, tecINSUF_RESERVE_OFFER, tecDIR_FULL, tefINTERNAL

## RPC

account_offers, book_offers

## Anchors

- offer create tx: include/xrpl/protocol/detail/transactions.macro:147
- offer cancel tx: include/xrpl/protocol/detail/transactions.macro:163
- ltOFFER: include/xrpl/protocol/detail/ledger_entries.macro:245
- ltDIR_NODE: include/xrpl/protocol/detail/ledger_entries.macro:180
- tfPassive: include/xrpl/protocol/TxFlags.h:98
- tfImmediateOrCancel: include/xrpl/protocol/TxFlags.h:99
- tfFillOrKill: include/xrpl/protocol/TxFlags.h:100
- tfSell: include/xrpl/protocol/TxFlags.h:101
- tfHybrid: include/xrpl/protocol/TxFlags.h:102
- offer mask: include/xrpl/protocol/TxFlags.h:103
- lsfPassive: include/xrpl/protocol/LedgerFormats.h:154
- lsfSell: include/xrpl/protocol/LedgerFormats.h:155
- lsfHybrid: include/xrpl/protocol/LedgerFormats.h:156
- QUALITY_ONE: include/xrpl/protocol/Quality.h:102
- minTickSize: include/xrpl/protocol/Quality.h:116
- maxTickSize: include/xrpl/protocol/Quality.h:117
- quality inverse comment: include/xrpl/protocol/Quality.h:105
- quality increment decrements: src/libxrpl/protocol/Quality.cpp:44
- quality round mod: src/libxrpl/protocol/Quality.cpp:208
- hasExpired boundary: src/libxrpl/ledger/View.cpp:180
- offerDelete owner count: src/libxrpl/ledger/View.cpp:1975
- domain gate: src/xrpld/app/tx/detail/CreateOffer.cpp:50
- hybrid mask gate: src/xrpld/app/tx/detail/CreateOffer.cpp:65
- hybrid needs domain: src/xrpld/app/tx/detail/CreateOffer.cpp:76
- ioc fok both: src/xrpld/app/tx/detail/CreateOffer.cpp:84
- expiration zero: src/xrpld/app/tx/detail/CreateOffer.cpp:90
- cancel seq zero: src/xrpld/app/tx/detail/CreateOffer.cpp:97
- xrp xrp redundant: src/xrpld/app/tx/detail/CreateOffer.cpp:111
- iou iou redundant: src/xrpld/app/tx/detail/CreateOffer.cpp:129
- bad currency: src/xrpld/app/tx/detail/CreateOffer.cpp:135
- bad issuer: src/xrpld/app/tx/detail/CreateOffer.cpp:142
- preclaim unfunded: src/xrpld/app/tx/detail/CreateOffer.cpp:182
- preclaim cancel seq: src/xrpld/app/tx/detail/CreateOffer.cpp:188
- expired depositpreauth gate: src/xrpld/app/tx/detail/CreateOffer.cpp:203
- domain membership: src/xrpld/app/tx/detail/CreateOffer.cpp:225
- flowcross unfunded recheck: src/xrpld/app/tx/detail/CreateOffer.cpp:340
- transfer rate sendmax: src/xrpld/app/tx/detail/CreateOffer.cpp:351
- passive threshold increment: src/xrpld/app/tx/detail/CreateOffer.cpp:370
- sell deliver native max: src/xrpld/app/tx/detail/CreateOffer.cpp:397
- sell deliver iou half max: src/xrpld/app/tx/detail/CreateOffer.cpp:405
- partial payment not fok: src/xrpld/app/tx/detail/CreateOffer.cpp:417
- removable offers delete: src/xrpld/app/tx/detail/CreateOffer.cpp:426
- reduced offers fix: src/xrpld/app/tx/detail/CreateOffer.cpp:486
- cancel before expiry: src/xrpld/app/tx/detail/CreateOffer.cpp:613
- tick size init max: src/xrpld/app/tx/detail/CreateOffer.cpp:653
- tick rounded zero: src/xrpld/app/tx/detail/CreateOffer.cpp:686
- fully crossed: src/xrpld/app/tx/detail/CreateOffer.cpp:765
- fok killed fix1578: src/xrpld/app/tx/detail/CreateOffer.cpp:798
- ioc killed feature: src/xrpld/app/tx/detail/CreateOffer.cpp:808
- reserve owner plus one: src/xrpld/app/tx/detail/CreateOffer.cpp:823
- insuf reserve: src/xrpld/app/tx/detail/CreateOffer.cpp:831
- original rate book: src/xrpld/app/tx/detail/CreateOffer.cpp:878
- owner count increment: src/xrpld/app/tx/detail/CreateOffer.cpp:859
- cancel missing sequence: src/xrpld/app/tx/detail/CancelOffer.cpp:33
- cancel seq invalid: src/xrpld/app/tx/detail/CancelOffer.cpp:52
- cancel missing offer success: src/xrpld/app/tx/detail/CancelOffer.cpp:79
- account_offers rpc: src/xrpld/rpc/detail/Handler.cpp:95
- book_offers rpc: src/xrpld/rpc/detail/Handler.cpp:100
- PermissionedDEX feature: include/xrpl/protocol/detail/features.macro:50
- ImmediateOfferKilled feature: include/xrpl/protocol/detail/features.macro:93
- fix1578 feature: include/xrpl/protocol/detail/features.macro:116
