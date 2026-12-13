#!/usr/bin/env python3
"""Deterministic model of pinned DEX offer rules.
Expected values are explicit tables traced to source in report/index.
Exact-rational model; not bit-exact STAmount/Quality encoding.
SPDX-License-Identifier: MIT
"""
import hashlib, math
from fractions import Fraction
cases = []
def add(cat, inputs, result, expected):
    cases.append((cat, inputs, str(result), str(expected)))

# Preflight (CreateOffer.cpp:69-145): order hybrid-domain, IOC+FOK,
# expiration==0, cancelSeq==0, legal amounts, XRP/XRP, non-positive,
# same issue redundant, bad currency, bad issuer.
def preflight(hybrid, domain, ioc, fok, exp, cancel, pays, gets,
              pays_native, gets_native, same_issue, bad_cur, bad_iss, legal=1):
    if hybrid and not domain: return "temINVALID_FLAG"
    if ioc and fok: return "temINVALID_FLAG"
    if exp == 0: return "temBAD_EXPIRATION"
    if cancel == 0: return "temBAD_SEQUENCE"
    if not legal: return "temBAD_AMOUNT"
    if pays_native and gets_native: return "temBAD_OFFER"
    if pays <= 0 or gets <= 0: return "temBAD_OFFER"
    if same_issue: return "temREDUNDANT"
    if bad_cur: return "temBAD_CURRENCY"
    if bad_iss: return "temBAD_ISSUER"
    return "tesSUCCESS"
# hybrid,domain,ioc,fok,exp,cancel,pays,gets,pn,gn,same,badcur,badiss,expct
for row in [
 (0,0,0,0,None,None,100,50,0,1,0,0,0,"tesSUCCESS"),
 (1,0,0,0,None,None,100,50,0,1,0,0,0,"temINVALID_FLAG"),
 (1,1,0,0,None,None,100,50,0,1,0,0,0,"tesSUCCESS"),
 (0,0,1,1,None,None,100,50,0,1,0,0,0,"temINVALID_FLAG"),
 (0,0,1,0,None,None,100,50,0,1,0,0,0,"tesSUCCESS"),
 (0,0,0,1,None,None,100,50,0,1,0,0,0,"tesSUCCESS"),
 (0,0,0,0,0,None,100,50,0,1,0,0,0,"temBAD_EXPIRATION"),
 (0,0,0,0,1,None,100,50,0,1,0,0,0,"tesSUCCESS"),
 (0,0,0,0,None,0,100,50,0,1,0,0,0,"temBAD_SEQUENCE"),
 (0,0,0,0,None,1,100,50,0,1,0,0,0,"tesSUCCESS"),
 (0,0,0,0,None,None,100,50,1,1,0,0,0,"temBAD_OFFER"),
 (0,0,0,0,None,None,0,50,0,1,0,0,0,"temBAD_OFFER"),
 (0,0,0,0,None,None,100,0,0,1,0,0,0,"temBAD_OFFER"),
 (0,0,0,0,None,None,-1,50,0,1,0,0,0,"temBAD_OFFER"),
 (0,0,0,0,None,None,100,-1,0,1,0,0,0,"temBAD_OFFER"),
 (0,0,0,0,None,None,100,50,0,0,1,0,0,"temREDUNDANT"),
 (0,0,0,0,None,None,100,50,0,0,0,1,0,"temBAD_CURRENCY"),
 (0,0,0,0,None,None,100,50,0,0,0,0,1,"temBAD_ISSUER"),
 # order: hybrid beats IOC+FOK; expiration beats amounts; XRP/XRP beats zero
 (1,0,1,1,0,0,0,0,1,1,1,1,1,"temINVALID_FLAG"),
 (0,0,0,0,0,None,0,0,1,1,0,0,0,"temBAD_EXPIRATION"),
 (0,0,0,0,None,None,0,0,1,1,0,0,0,"temBAD_OFFER"),
 (0,0,0,0,None,None,1,1,0,1,0,0,0,"tesSUCCESS"),
]:
    add("offer_preflight", f"hybrid={row[0]} domain={row[1]} ioc={row[2]} fok={row[3]} exp={row[4]} cancel={row[5]} pays={row[6]} gets={row[7]} paysNative={row[8]} getsNative={row[9]} same={row[10]} badCur={row[11]} badIss={row[12]}",
        preflight(*row[:13]), row[13])

for legal,pn,gn,exp in [(0,1,1,"temBAD_AMOUNT"),(0,0,1,"temBAD_AMOUNT"),(1,0,1,"tesSUCCESS")]:
    add("offer_preflight_legalnet", f"legalNet={legal} paysNative={pn} getsNative={gn}",
        preflight(0,0,0,0,None,None,100,50,pn,gn,0,0,0,legal), exp)
# Quality rate: uRate=getRate(TakerGets,TakerPays); rate=gets/pays
# (CreateOffer.cpp:612; Quality.h:104-117 inverse stored value).
for pays, gets, exp in [(100,50,Fraction(1,2)),(50,100,Fraction(2,1)),
 (3,1,Fraction(1,3)),(1,3,Fraction(3,1)),(1000,1,Fraction(1,1000)),
 (7,7,Fraction(1,1)),(200,150,Fraction(3,4)),(9,6,Fraction(2,3))]:
    add("quality_logical", f"pays={pays} gets={gets}",
        f"logical={Fraction(gets,pays)} decodedRate={Fraction(pays,gets)}",
        f"logical={exp} decodedRate={1/exp}")
# Ordering: higher rate = better quality = lower stored value; sort desc rate.
for rates, exp in [([Fraction(1,2),Fraction(2,1),Fraction(1,1)],[Fraction(2,1),Fraction(1,1),Fraction(1,2)]),
 ([Fraction(1,3),Fraction(1,2)],[Fraction(1,2),Fraction(1,3)]),
 ([Fraction(5,1),Fraction(5,1)],[Fraction(5,1),Fraction(5,1)]),
 ([Fraction(1,100),Fraction(1,10),Fraction(1,1000)],[Fraction(1,10),Fraction(1,100),Fraction(1,1000)])]:
    add("quality_ordering", f"rates={rates}", sorted(rates, reverse=True), exp)
# operator++ decrements stored value (Quality.cpp:41-46): passive threshold
# one step better, so equal-quality counter does not cross, better does.
for passive, counter, thresh, exp in [
 (0,Fraction(1,1),Fraction(1,1),"cross"),(1,Fraction(1,1),Fraction(1,1),"no_cross"),
 (1,Fraction(2,1),Fraction(1,1),"cross"),(1,Fraction(1,2),Fraction(1,1),"no_cross"),
 (0,Fraction(1,2),Fraction(1,1),"no_cross"),(0,Fraction(3,2),Fraction(1,1),"cross")]:
    r = "cross" if (counter > thresh if passive else counter >= thresh) else "no_cross"
    add("passive_threshold", f"passive={passive} counterRate={counter} thresholdRate={thresh}", r, exp)

# Tick rounding Quality::round (Quality.cpp:183-214): mantissa ceil to mod.
MOD = [10**(16-d) for d in range(17)]
def tick_round(mantissa, digits):
    m = mantissa + MOD[digits] - 1
    return m - (m % MOD[digits])
for mant, dig, exp in [(1234567890123456,16,1234567890123456),
 (1234567890123456,15,1234567890123460),(1234567890123456,3,1240000000000000),
 (1000000000000000,3,1000000000000000),(1000000000000001,3,1010000000000000),
 (9999999999999999,3,10000000000000000),(1500000000000000,4,1500000000000000),
 (1500000000000001,4,1501000000000000),(1234567890123456,8,1234567900000000)]:
    add("tick_round_mantissa", f"mantissa={mant} digits={dig}", tick_round(mant,dig), exp)
# Tick size = min(maxTickSize=16, pays issuer tick, gets issuer tick);
# only applied if <16 (CreateOffer.cpp:654-693).
for pays_tick, gets_tick, exp in [(None,None,16),(5,None,5),(None,7,7),(5,7,5),
 (7,5,5),(16,16,16),(3,16,3),(16,3,3)]:
    u = 16
    if pays_tick is not None: u = min(u, pays_tick)
    if gets_tick is not None: u = min(u, gets_tick)
    add("tick_size_min", f"paysTick={pays_tick} getsTick={gets_tick}", u, exp)
# Rounded side: sell rounds pays=gets*rate; buy rounds gets=pays/rate;
# zero either side -> return success, nothing placed (but cancel applied).
for sell, gets, pays, rate, exp in [
 (1,100,None,Fraction(1,2),Fraction(50,1)),(1,100,None,Fraction(1,3),Fraction(100,3)),
 (0,None,50,Fraction(1,2),Fraction(100,1)),(0,None,50,Fraction(3,1),Fraction(50,3))]:
    r = gets*rate if sell else pays/rate
    add("tick_rounded_side", f"sell={sell} gets={gets} pays={pays} rate={rate}", r, exp)

# Crossing remainder buy (not sell): out -= actualOut; in = ceil(out*rate)
# exact rational here (CreateOffer.cpp:500-509).
for out, actual, rate, exp_out, exp_in in [
 (100,40,Fraction(1,2),60,Fraction(30,1)),(100,100,Fraction(1,2),0,Fraction(0,1)),
 (100,0,Fraction(1,2),100,Fraction(50,1)),(90,30,Fraction(1,3),60,Fraction(20,1)),
 (10,9,Fraction(3,1),1,Fraction(3,1)),(7,2,Fraction(2,7),5,Fraction(10,7))]:
    ro = out-actual
    add("cross_remainder_buy", f"out={out} actualOut={actual} rate={rate}",
        f"remOut={ro} remIn={ro*rate}", f"remOut={exp_out} remIn={exp_in}")
# Sell remainder: in -= nonGatewayIn; out = in/rate floor if fixReducedOffersV1
# else ceil (divRoundStrict false / divRound true), exact rational bounds.
for inn, actual, rate, fix, exp in [
 (100,40,Fraction(1,2),1,Fraction(120,1)),(100,40,Fraction(1,2),0,Fraction(120,1)),
 (10,9,Fraction(3,1),1,Fraction(0,1)),(10,9,Fraction(3,1),0,Fraction(1,1)),
 (7,2,Fraction(2,7),1,Fraction(17,1)),(7,2,Fraction(2,7),0,Fraction(18,1)),
 (100,100,Fraction(1,2),1,Fraction(0,1))]:
    rem = inn-actual; q = rem/rate
    r = math.floor(q) if fix else math.ceil(q)
    add("cross_remainder_sell_native", f"in={inn} actualIn={actual} rate={rate} fixReducedV1={fix} outNative=1",
        Fraction(r,1), exp)
# Fully crossed if either remainder zero; negative -> tefINTERNAL.
for rin, rout, exp in [(0,5,"fully_crossed"),(5,0,"fully_crossed"),(0,0,"fully_crossed"),
 (5,5,"place"),(-1,5,"tefINTERNAL"),(5,-1,"tefINTERNAL")]:
    r = "tefINTERNAL" if rin<0 or rout<0 else ("fully_crossed" if rin==0 or rout==0 else "place")
    add("cross_outcome", f"remIn={rin} remOut={rout}", r, exp)

# FOK/IOC remainder outcomes (CreateOffer.cpp:790-812).
def fok_ioc(fok, ioc, crossed, fix1578, imm_killed):
    if fok: return "tecKILLED" if fix1578 else "tesSUCCESS_killed_unplaced"
    if ioc:
        if not crossed and imm_killed: return "tecKILLED"
        return "tesSUCCESS_remainder_cancelled"
    return "place_remainder"
for fok,ioc,crossed,fix,imm,exp in [
 (1,0,1,1,1,"tecKILLED"),(1,0,0,1,1,"tecKILLED"),(1,0,1,0,1,"tesSUCCESS_killed_unplaced"),
 (0,1,0,1,1,"tecKILLED"),(0,1,1,1,1,"tesSUCCESS_remainder_cancelled"),
 (0,1,0,1,0,"tesSUCCESS_remainder_cancelled"),(0,0,0,1,1,"place_remainder"),
 (0,0,1,0,0,"place_remainder")]:
    add("fok_ioc_remainder", f"fok={fok} ioc={ioc} crossed={crossed} fix1578={fix} immKilled={imm}",
        fok_ioc(fok,ioc,crossed,fix,imm), exp)
# FOK sandbox: not fully crossed -> sbCancel applied (fees + removable
# deletions only), crossing itself discarded (doApply 940-958).
for fok, fully, exp in [(1,1,"apply_cross"),(1,0,"apply_cancel_sandbox_only"),
 (0,0,"apply_cross_and_place"),(0,1,"apply_cross")]:
    r = "apply_cancel_sandbox_only" if fok and not fully else ("apply_cross" if fully else "apply_cross_and_place")
    add("fok_sandbox", f"fok={fok} fullyCrossed={fully}", r, exp)

# Expiry: hasExpired parentClose >= exp (View.cpp:175-182);
# result tecEXPIRED if DepositPreauth else tesSUCCESS no-op.
for close, exp_t, dep, exp in [(9,10,1,"not_expired"),(10,10,1,"tecEXPIRED"),
 (11,10,1,"tecEXPIRED"),(10,10,0,"tesSUCCESS_noop"),(11,10,0,"tesSUCCESS_noop"),
 (100,None,1,"not_expired"),(0,1,1,"not_expired")]:
    r = "not_expired" if exp_t is None or close < exp_t else ("tecEXPIRED" if dep else "tesSUCCESS_noop")
    add("offer_expiry", f"parentClose={close} expiration={exp_t} depositPreauth={dep}", r, exp)
# Cancel-sequence in create processed BEFORE expiry check: expired create
# still deletes named offer, then returns expired result.
for expired, cancel_found, dep, exp in [(1,1,0,"cancel_deleted_then_expired"),
 (1,0,0,"expired_no_cancel"),(0,1,0,"cancel_deleted_then_cross"),
 (0,0,0,"cross_no_cancel"),(1,1,1,"tecEXPIRED_preclaim_cancel_not_reached"),
 (1,0,1,"tecEXPIRED_preclaim")]:
    if expired and dep:
        r = "tecEXPIRED_preclaim_cancel_not_reached" if cancel_found else "tecEXPIRED_preclaim"
    else:
        r = ("cancel_deleted_then_expired" if expired and cancel_found else
             "expired_no_cancel" if expired else
             "cancel_deleted_then_cross" if cancel_found else "cross_no_cancel")
    add("create_cancel_before_expiry", f"expired={expired} cancelFound={cancel_found} depositPreauth={dep}", r, exp)

# Preclaim: frozen, funds(gets)<=0 unfunded, cancel seq >= account seq,
# domain membership (CreateOffer.cpp:148-230) order as listed.
def preclaim(frozen, funds, acct_seq, cancel, domain_ok, expired=0, dep=1, accept_ok=1):
    if frozen: return "tecFROZEN"
    if funds <= 0: return "tecUNFUNDED_OFFER"
    if cancel is not None and acct_seq <= cancel: return "temBAD_SEQUENCE"
    if expired: return "tecEXPIRED" if dep else "tesSUCCESS_expired_noop_preclaim"
    if not accept_ok: return "checkAcceptAsset_result"
    if not domain_ok: return "tecNO_PERMISSION"
    return "tesSUCCESS"
for fr,fu,seq,can,dom,exp in [(1,100,10,None,1,"tecFROZEN"),(0,0,10,None,1,"tecUNFUNDED_OFFER"),
 (0,-5,10,None,1,"tecUNFUNDED_OFFER"),(0,1,10,None,1,"tesSUCCESS"),
 (0,100,10,10,1,"temBAD_SEQUENCE"),(0,100,10,11,1,"temBAD_SEQUENCE"),
 (0,100,10,9,1,"tesSUCCESS"),(0,100,10,None,0,"tecNO_PERMISSION"),
 (1,0,10,99,0,"tecFROZEN")]:
    add("offer_preclaim", f"frozen={fr} fundsGets={fu} acctSeq={seq} cancel={can} domainOk={dom}",
        preclaim(fr,fu,seq,can,dom), exp)
for expired,dep,accept,dom,exp in [(1,1,0,0,"tecEXPIRED"),(1,0,0,0,"tesSUCCESS_expired_noop_preclaim"),
 (0,1,0,0,"checkAcceptAsset_result"),(0,1,1,0,"tecNO_PERMISSION"),(0,1,1,1,"tesSUCCESS")]:
    add("offer_preclaim_order", f"expired={expired} depositPreauth={dep} acceptOk={accept} domainOk={dom}",
        preclaim(0,100,10,None,dom,expired,dep,accept), exp)
# flowCross recheck: balance after fee <=0 -> tecUNFUNDED_OFFER even if
# preclaim passed (CreateOffer.cpp:332-342).
for bal, exp in [(0,"tecUNFUNDED_OFFER"),(-1,"tecUNFUNDED_OFFER"),(1,"cross"),(100,"cross")]:
    add("flowcross_unfunded_recheck", f"inBalance={bal}",
        "tecUNFUNDED_OFFER" if bal<=0 else "cross", exp)
# Exhausted after crossing: taker balance <=0 -> remainder cleared both sides.
for bal, exp in [(0,"remainder_cleared"),(-1,"remainder_cleared"),(1,"remainder_kept")]:
    add("cross_exhausted", f"takerBalanceAfter={bal}",
        "remainder_cleared" if bal<=0 else "remainder_kept", exp)

# Transfer rate: sendMax=in*rate if non-native and account != issuer;
# threshold quality uses sendMax; sendMax capped at balance (344-378).
for inn, rate, native, is_issuer, bal, exp_send, exp_thresh_out in [
 (100,Fraction(11,10),0,0,1000,Fraction(110,1),None),
 (100,Fraction(11,10),0,1,1000,Fraction(100,1),None),
 (100,Fraction(11,10),1,0,1000,Fraction(100,1),None),
 (100,Fraction(1,1),0,0,1000,Fraction(100,1),None),
 (100,Fraction(2,1),0,0,150,Fraction(150,1),None),
 (100,Fraction(2,1),0,0,250,Fraction(200,1),None)]:
    send = inn*rate if (not native and not is_issuer) else Fraction(inn,1)
    if send > bal: send = Fraction(bal,1)
    add("transfer_rate_sendmax", f"in={inn} rate={rate} native={native} isIssuer={is_issuer} balance={bal}",
        send, exp_send)
# Threshold quality from uncapped sendMax, passive step, then cap balance.
for out,send_uncapped,bal,passive,exp in [(50,200,150,0,Fraction(1,4)),
 (50,200,150,1,"better_than_1/4"),(50,100,1000,0,Fraction(1,2))]:
    thr = Fraction(out,send_uncapped)
    r = f"better_than_{thr}" if passive else thr
    add("threshold_uncapped_sendmax", f"out={out} sendMaxUncapped={send_uncapped} balance={bal} passive={passive}", r, exp)
# Sell deliver cap: native cMaxNative, IOU cMaxValue/2 (predicate labels).
for sell, native, exp in [(1,1,"cMaxNative"),(1,0,"cMaxValue/2"),(0,1,"takerOut"),(0,0,"takerOut")]:
    r = ("cMaxNative" if native else "cMaxValue/2") if sell else "takerOut"
    add("sell_deliver_cap", f"sell={sell} outNative={native}", r, exp)
# Partial payment allowed unless FOK (flow arg).
for fok, exp in [(1,"no_partial"),(0,"partial_allowed")]:
    add("partial_payment_arg", f"fok={fok}", "no_partial" if fok else "partial_allowed", exp)
# Non-XRP both sides adds XRP intermediate path; else default only.
for in_nat, out_nat, exp in [(0,0,"default+xrp_intermediate"),(1,0,"default_only"),
 (0,1,"default_only")]:
    add("cross_paths", f"inNative={in_nat} outNative={out_nat}",
        "default+xrp_intermediate" if not in_nat and not out_nat else "default_only", exp)

# Reserve: prior < reserve(ownerCount+1): not crossed -> tecINSUF_RESERVE_OFFER;
# crossed -> tesSUCCESS but remainder NOT placed (return inside block).
for prior, reserve, crossed, exp in [(50,100,0,"tecINSUF_RESERVE_OFFER"),
 (50,100,1,"tesSUCCESS_remainder_not_placed"),(100,100,0,"place"),
 (150,100,0,"place"),(99,100,1,"tesSUCCESS_remainder_not_placed")]:
    r = "place" if prior>=reserve else ("tesSUCCESS_remainder_not_placed" if crossed else "tecINSUF_RESERVE_OFFER")
    add("reserve_gate", f"priorBalance={prior} reserve={reserve} crossed={crossed}", r, exp)
# Owner count: place +1, delete/cancel -1, fully crossed 0.
for action, exp in [("place",1),("cancel_delete",-1),("fully_crossed",0),
 ("ioc_remainder",0),("fok_killed",0),("expired_noop",0)]:
    delta = {"place":1,"cancel_delete":-1}.get(action,0)
    add("owner_count_delta", f"action={action}", delta, exp)

# CancelOffer: seq0 tem; acctSeq<=offerSeq tem; missing tesSUCCESS;
# found delete (CancelOffer.cpp:36-83).
def cancel(seq, acct_seq, found):
    if seq == 0: return "temBAD_SEQUENCE"
    if acct_seq <= seq: return "temBAD_SEQUENCE"
    return "offer_deleted" if found else "tesSUCCESS_missing"
for seq, acct, found, exp in [(0,10,1,"temBAD_SEQUENCE"),(10,10,1,"temBAD_SEQUENCE"),
 (11,10,0,"temBAD_SEQUENCE"),(9,10,1,"offer_deleted"),(9,10,0,"tesSUCCESS_missing"),
 (1,2,0,"tesSUCCESS_missing")]:
    add("offer_cancel", f"offerSeq={seq} acctSeq={acct} found={found}",
        cancel(seq,acct,found), exp)
# Domain/hybrid gates: domain field without PermissionedDEX -> extra-features
# reject; tfHybrid masked out without feature; hybrid placed in both books.
for domain_field, feature, exp in [(1,0,"reject_extra_features"),(1,1,"allowed"),
 (0,0,"allowed"),(0,1,"allowed")]:
    add("domain_feature_gate", f"domainField={domain_field} permissionedDEX={feature}",
        "reject_extra_features" if domain_field and not feature else "allowed", exp)
for feature, exp in [(1,"tfHybrid_allowed"),(0,"tfHybrid_masked_invalid")]:
    add("hybrid_flag_mask", f"permissionedDEX={feature}",
        "tfHybrid_allowed" if feature else "tfHybrid_masked_invalid", exp)
for hybrid, exp in [(1,"domain_book+open_book_additional"),(0,"single_book")]:
    add("hybrid_books", f"hybrid={hybrid}",
        "domain_book+open_book_additional" if hybrid else "single_book", exp)
# Placed flags: lsfPassive 0x10000, lsfSell 0x20000 (note tfSell 0x80000
# differs), lsfHybrid 0x40000.
for passive, sell, hybrid, exp in [(0,0,0,0),(1,0,0,0x10000),(0,1,0,0x20000),
 (0,0,1,0x40000),(1,1,1,0x70000),(1,1,0,0x30000)]:
    v = (0x10000 if passive else 0)|(0x20000 if sell else 0)|(0x40000 if hybrid else 0)
    add("placed_offer_flags", f"passive={passive} sell={sell} hybrid={hybrid}",
        f"0x{v:05x}", f"0x{exp:05x}")
# Book rate uses original pre-cross rate even after partial cross.
for orig, after, exp in [(Fraction(1,2),Fraction(1,3),Fraction(1,2)),
 (Fraction(2,1),Fraction(2,1),Fraction(2,1))]:
    add("book_original_rate", f"originalRate={orig} remainderRate={after}", orig, exp)
# Removable (stale/unfunded/expired counter) offers deleted in both
# sandboxes during crossing.
for stale, exp in [(0,"none_deleted"),(1,"deleted_both_sandboxes"),(3,"deleted_both_sandboxes")]:
    add("removable_offers", f"staleCount={stale}",
        "deleted_both_sandboxes" if stale else "none_deleted", exp)

# Emit
fails = 0; digests = []; vectors = []
for i, (cat, inputs, result, expected) in enumerate(cases, 1):
    ok = result == expected
    if not ok: fails += 1
    digest = hashlib.sha256(f"{i:03d}|{cat}|{inputs}|{result}".encode()).hexdigest()
    digests.append(digest); vectors.append((cat, inputs))
    print(f"case {i:03d} {cat} inputs={inputs} result={result} expected={expected} "
          f"{'PASS' if ok else 'FAIL'} sha256={digest}")
print(f"dex_harness: cases={len(cases)} failures={fails} distinct_digests={len(set(digests))}")
print(f"dex_harness: distinct_vectors={len(set(vectors))}")
assert len(set(digests)) == len(cases), "digest collision"
assert len(set(vectors)) == len(cases), "semantic duplicate"
assert fails == 0, f"{fails} failures"
print("dex_harness: ALL CHECKS PASSED")
