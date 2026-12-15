# Q element lifetime and P0 stack preservation

Four session cases exercising `TrcPktDecodeEtmV4I::processQElement()`
and `TrcPktDecodeEtmV4I::commitElements()` on both ETMv4 and ETE. All
four sources share an identical configuration (`TRCIDR8=8`) so the
snapshot can be decoded with `-multi_session`:

1. `Q(0xAC)` + `CTXT(EL2)` + `ADDR_L_32IS0(0x1004)` + `COMMIT(1)` +
   `ATOM(E)` + `COMMIT(1)`: verifies no heap use-after-free on
   `pCtxtElem`/`pQElem` (under sanitizer builds) and that the re-pushed
   `P0_CTXT` element is not deleted by `commitElements()`.
2. `Q(0xA0)` + `ATOM(E)` + `COMMIT(1)` + `COMMIT(1)`: verifies
   `commitElements()` does not delete the queued `P0_ATOM` or
   desynchronize `m_curr_spec_depth` after an address-bearing Q element.
3. `Q(0xAC)` + `COMMIT(1)`: verifies malformed address-less Q committed
   on an empty stack reports `OCSD_ERR_BAD_PACKET_SEQ` and resets to
   `NO_SYNC`.
4. `Q(0xAC)` + `CTXT(EL2)` + `COMMIT(1)`: verifies malformed address-less
   Q followed only by `P0_CTXT` reports `OCSD_ERR_BAD_PACKET_SEQ` and
   resets to `NO_SYNC`.

The standalone `q_elem_stack_test.py` validates all four sessions on ETMv4
and ETE using `-multi_session`.
