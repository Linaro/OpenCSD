/*
 * Copyright (c) 2026, ARM Limited. All Rights Reserved.
 *
 * Redistribution and use in source and binary forms, with or without modification,
 * are permitted provided that the following conditions are met:
 *
 * 1. Redistributions of source code must retain the above copyright notice,
 * this list of conditions and the following disclaimer.
 *
 * 2. Redistributions in binary form must reproduce the above copyright notice,
 * this list of conditions and the following disclaimer in the documentation
 * and/or other materials provided with the distribution.
 *
 * 3. Neither the name of the copyright holder nor the names of its contributors
 * may be used to endorse or promote products derived from this software without
 * specific prior written permission.
 *
 * THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS 'AS IS' AND
 * ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED
 * WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE DISCLAIMED.
 * IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT,
 * INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES
 * (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES;
 * LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND
 * ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT
 * (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS
 * SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.
 */

// Focused tests for the ETMv4 packet-input lookahead stage.
// Generated using Codex
#include <cstdlib>
#include <cstring>
#include <iostream>
#include <string>
#include <vector>
#include "opencsd/etmv4/trc_pkt_decode_etmv4i.h"

#define CHECK(x) do { if (!(x)) { progress.fail(); std::cerr << "Failed at line " << __LINE__ << "\n"; return 1; } } while (0)
class Probe : public TrcPktDecodeEtmV4I {
public:
    std::vector<EtmV4ITrcPacket> packets;
    std::vector<ocsd_trc_index_t> indexes;
    std::vector<char> operations;
    bool wait;
    size_t wait_at;
    unsigned flush_waits;
    Probe(bool enabled = true, bool timestamps = true) : wait(false), wait_at(0), flush_waits(0) {
        setComponentOpMode(enabled ? ETM4_OPFLG_PKTDEC_CONTEXT_TS : 0);
        EtmV4Config config;
        ocsd_etmv4_cfg regs = static_cast<const ocsd_etmv4_cfg &>(config);
        if (timestamps)
            regs.reg_configr |= 1U << 11;
        else
            regs.reg_configr &= ~(1U << 11);
        config = &regs;
        setProtocolConfig(&config);
        m_decode_init_ok = true;
    }
protected:
    virtual ocsd_datapath_resp_t processPacket() {
        operations.push_back('D');
        packets.push_back(*m_curr_packet_in);
        indexes.push_back(m_index_curr_pkt);
        if (wait || packets.size() == wait_at) { wait = false; return OCSD_RESP_WAIT; }
        return OCSD_RESP_CONT;
    }
    virtual ocsd_datapath_resp_t onFlush() {
        operations.push_back('F');
        if (flush_waits) { --flush_waits; return OCSD_RESP_WAIT; }
        return OCSD_RESP_CONT;
    }
    virtual ocsd_datapath_resp_t onEOT() { operations.push_back('E'); return OCSD_RESP_CONT; }
    virtual ocsd_datapath_resp_t onReset() { return OCSD_RESP_CONT; }
};
static ocsd_datapath_resp_t send(Probe &p, ocsd_etmv4_i_pkt_type type, unsigned index) {
    EtmV4ITrcPacket packet;
    packet.initStartState();
    packet.setType(type);
    if (type == ETM4_PKT_I_TIMESTAMP) { packet.setTS(1234, 64); packet.setCycleCount(42); }
    return p.PacketDataIn(OCSD_OP_DATA, index, &packet);
}
class Sink : public ITrcGenElemIn {
public:
    std::vector<OcsdTraceElement> elements;
    virtual ocsd_datapath_resp_t TraceElemIn(ocsd_trc_index_t, uint8_t,
        const OcsdTraceElement &elem) { elements.push_back(elem); return OCSD_RESP_CONT; }
};
class TestProgress {
public:
    explicit TestProgress(bool verbose) : m_verbose(verbose), m_active(false) {}
    void start(const std::string &description) {
        pass();
        if (m_verbose) {
            std::cout << description << " ... " << std::flush;
            m_active = true;
        }
    }
    void pass() {
        if (m_active) std::cout << "PASS" << std::endl;
        m_active = false;
    }
    void fail() {
        if (m_active) std::cout << "FAIL" << std::endl;
        m_active = false;
    }
private:
    bool m_verbose;
    bool m_active;
};

int main(int argc, char *argv[]) {
    bool verbose = false;
    for (int i = 1; i < argc; ++i) {
        if (std::strcmp(argv[i], "-v") == 0)
            verbose = true;
        else {
            std::cerr << "Usage: " << argv[0] << " [-v]\n";
            return 2;
        }
    }
    TestProgress progress(verbose);
    const auto describe = [&progress](const std::string &text) {
        progress.start(text);
    };
    std::cout << "*** context_ts_test: Testing Timestamp buffering and copy reorder option ***\n\n";
#ifdef _WIN32
    _putenv_s("OPENCSD_CONTEXT_TS_BUFFER_SIZE", "");
#else
    unsetenv("OPENCSD_CONTEXT_TS_BUFFER_SIZE");
#endif
    const ocsd_etmv4_i_pkt_type triggers[] = { ETM4_PKT_I_CTXT, ETM4_PKT_I_TRACE_ON };
    const ocsd_etmv4_i_pkt_type context_triggers[] = {
        ETM4_PKT_I_CTXT, ETM4_PKT_I_ADDR_CTXT_L_32IS0,
        ETM4_PKT_I_ADDR_CTXT_L_32IS1, ETM4_PKT_I_ADDR_CTXT_L_64IS0,
        ETM4_PKT_I_ADDR_CTXT_L_64IS1, ETM4_PKT_I_TRACE_ON
    };
    const char *trigger_names[] = {
        "Context", "Address + context (32-bit IS0)", "Address + context (32-bit IS1)",
        "Address + context (64-bit IS0)", "Address + context (64-bit IS1)", "Trace On"
    };
    for (unsigned trigger = 0; trigger < sizeof(context_triggers) / sizeof(context_triggers[0]); ++trigger) {
        for (size_t wait_at = 1; wait_at <= 4; ++wait_at) {
            describe(std::string(trigger_names[trigger]) + ": timestamp copy order, indexes and cycle count; " +
                     "WAIT at output " + std::to_string(wait_at) + ", then repeated FLUSH recovery");
            Probe p;
            const ocsd_etmv4_i_pkt_type type = context_triggers[trigger];
            const size_t copy_at = type == ETM4_PKT_I_TRACE_ON ? 1 : 0;
            const size_t trigger_at = type == ETM4_PKT_I_TRACE_ON ? 0 : 1;
            send(p, type, 0);
            send(p, ETM4_PKT_I_EVENT, 1);
            CHECK(p.packets.empty());
            // Exercise WAIT on every output, including the last buffered packet.
            p.wait_at = wait_at;
            CHECK(send(p, ETM4_PKT_I_TIMESTAMP, 2) == OCSD_RESP_WAIT);
            CHECK(p.packets.size() == wait_at);
            p.flush_waits = 1;
            CHECK(p.PacketDataIn(OCSD_OP_FLUSH, 0, 0) == OCSD_RESP_WAIT);
            CHECK(p.packets.size() == wait_at);
            CHECK(p.PacketDataIn(OCSD_OP_FLUSH, 0, 0) == OCSD_RESP_CONT);
            CHECK(p.packets.size() == 4);
            CHECK(p.packets[trigger_at].getType() == type);
            CHECK(p.packets[copy_at].getType() == ETM4_PKT_I_TIMESTAMP);
            CHECK(p.packets[2].getType() == ETM4_PKT_I_EVENT);
            CHECK(p.packets[3].getType() == ETM4_PKT_I_TIMESTAMP);
            CHECK(p.packets[copy_at].getTS() == 1234 && p.packets[copy_at].getCC() == 0);
            CHECK(!p.packets[copy_at].pkt_valid.bits.cc_valid);
            CHECK(p.packets[copy_at].pkt_valid.bits.timestamp_copied);
            CHECK(!p.packets[3].pkt_valid.bits.timestamp_copied);
            EtmV4ITrcPacket reused = p.packets[copy_at];
            reused.initNextPacket();
            CHECK(!reused.pkt_valid.bits.timestamp_copied);
            CHECK(p.packets[3].getCC() == 42 && p.indexes[copy_at] == 0 && p.indexes[3] == 2);
            CHECK(p.indexes[trigger_at] == 0 && p.indexes[2] == 1);
        }
    }
    describe("Copied timestamp WAIT recovery and rearming for a later context");
    Probe copy_wait;
    copy_wait.wait_at = 1;
    send(copy_wait, ETM4_PKT_I_CTXT, 0);
    CHECK(send(copy_wait, ETM4_PKT_I_TIMESTAMP, 1) == OCSD_RESP_WAIT);
    CHECK(copy_wait.packets.size() == 1);
    CHECK(copy_wait.packets[0].pkt_valid.bits.timestamp_copied);
    CHECK(copy_wait.PacketDataIn(OCSD_OP_FLUSH, 0, 0) == OCSD_RESP_CONT);
    CHECK(copy_wait.packets.size() == 3);
    send(copy_wait, ETM4_PKT_I_EVENT, 2);
    CHECK(copy_wait.packets.size() == 4);
    send(copy_wait, ETM4_PKT_I_CTXT, 3);
    CHECK(copy_wait.packets.size() == 4);
    send(copy_wait, ETM4_PKT_I_TIMESTAMP, 4);
    CHECK(copy_wait.packets.size() == 7);
    describe("Timestamp at the buffer limit still produces an early copy");
    Probe boundary;
    send(boundary, ETM4_PKT_I_CTXT, 0);
    for (unsigned i = 1; i < 99; ++i) send(boundary, ETM4_PKT_I_EVENT, i);
    CHECK(boundary.packets.empty());
    send(boundary, ETM4_PKT_I_TIMESTAMP, 99);
    CHECK(boundary.packets.size() == 101 && boundary.packets[0].getTS() == 1234);
    CHECK(boundary.packets[0].pkt_valid.bits.timestamp_copied);
    CHECK(boundary.packets[1].getType() == ETM4_PKT_I_CTXT);
    describe("Buffer limit reached without timestamp: drain without a copy");
    Probe beyond;
    send(beyond, ETM4_PKT_I_CTXT, 0);
    for (unsigned i = 1; i <= 100; ++i) send(beyond, ETM4_PKT_I_EVENT, i);
    send(beyond, ETM4_PKT_I_TIMESTAMP, 101);
    CHECK(beyond.packets.size() == 102 && beyond.packets[1].getType() == ETM4_PKT_I_EVENT);
    describe("Multiple contexts in one batch retain their order and share one timestamp copy");
    Probe multiple;
    send(multiple, ETM4_PKT_I_CTXT, 0);
    send(multiple, ETM4_PKT_I_ADDR_CTXT_L_64IS0, 1);
    send(multiple, ETM4_PKT_I_TIMESTAMP, 2);
    CHECK(multiple.packets.size() == 4 && multiple.indexes[2] == 1);
    CHECK(multiple.packets[0].getType() == ETM4_PKT_I_TIMESTAMP);
    CHECK(multiple.packets[0].pkt_valid.bits.timestamp_copied);
    CHECK(multiple.packets[1].getType() == ETM4_PKT_I_CTXT);
    CHECK(multiple.packets[2].getType() == ETM4_PKT_I_ADDR_CTXT_L_64IS0);
    CHECK(multiple.packets[3].getType() == ETM4_PKT_I_TIMESTAMP);
    CHECK(!multiple.packets[3].pkt_valid.bits.timestamp_copied);
    describe("Trace On followed by context: copy follows Trace On and precedes context");
    Probe trace_on_context;
    send(trace_on_context, ETM4_PKT_I_TRACE_ON, 0);
    send(trace_on_context, ETM4_PKT_I_CTXT, 1);
    CHECK(trace_on_context.packets.empty());
    send(trace_on_context, ETM4_PKT_I_TIMESTAMP, 2);
    CHECK(trace_on_context.packets.size() == 4);
    CHECK(trace_on_context.packets[0].getType() == ETM4_PKT_I_TRACE_ON);
    CHECK(trace_on_context.packets[1].getType() == ETM4_PKT_I_TIMESTAMP);
    CHECK(trace_on_context.packets[1].pkt_valid.bits.timestamp_copied);
    CHECK(trace_on_context.packets[2].getType() == ETM4_PKT_I_CTXT);
    CHECK(trace_on_context.packets[3].getType() == ETM4_PKT_I_TIMESTAMP);
    CHECK(!trace_on_context.packets[3].pkt_valid.bits.timestamp_copied);
    describe("Ignored FLUSH, exact buffer limit and subsequent buffering batches");
    Probe batch;
    send(batch, ETM4_PKT_I_EVENT, 0);
    CHECK(batch.packets.size() == 1);
    send(batch, ETM4_PKT_I_CTXT, 1);
    for (unsigned i = 1; i < 99; ++i)
        send(batch, i == 98 ? ETM4_PKT_I_CTXT : ETM4_PKT_I_EVENT, i + 1);
    CHECK(batch.packets.size() == 1);
    CHECK(batch.PacketDataIn(OCSD_OP_FLUSH, 0, 0) == OCSD_RESP_CONT);
    CHECK(batch.packets.size() == 1);
    CHECK(batch.operations.size() == 1 && batch.operations.back() == 'D');
    send(batch, ETM4_PKT_I_EVENT, 101);
    CHECK(batch.packets.size() == 101);
    send(batch, ETM4_PKT_I_TIMESTAMP, 102);
    CHECK(batch.packets.size() == 102);
    send(batch, ETM4_PKT_I_CTXT, 103);
    send(batch, ETM4_PKT_I_TIMESTAMP, 104);
    CHECK(batch.packets.size() == 105);
    describe("EOT releases lookahead after an ignored FLUSH");
    Probe eot;
    send(eot, ETM4_PKT_I_CTXT, 0);
    CHECK(eot.PacketDataIn(OCSD_OP_FLUSH, 0, 0) == OCSD_RESP_CONT);
    CHECK(eot.packets.empty());
    eot.operations.clear();
    eot.PacketDataIn(OCSD_OP_EOT, 0, 0);
    CHECK(eot.packets.size() == 1);
    CHECK(eot.operations.size() == 2 && eot.operations[0] == 'D' && eot.operations[1] == 'E');
    // Broadcast FLUSH must not abort lookahead for any trigger packet type.
    for (unsigned trigger = 0; trigger < sizeof(context_triggers) / sizeof(context_triggers[0]); ++trigger) {
        describe(std::string(trigger_names[trigger]) + ": FLUSH returns CONT without forwarding; " +
                 "later input still produces an early timestamp copy");
        Probe flush;
        send(flush, context_triggers[trigger], 10);
        send(flush, ETM4_PKT_I_EVENT, 11);
        CHECK(flush.packets.empty());
        for (unsigned i = 0; i < 3; ++i) {
            CHECK(flush.PacketDataIn(OCSD_OP_FLUSH, 0, 0) == OCSD_RESP_CONT);
            CHECK(flush.packets.empty() && flush.operations.empty());
        }
        // BUFFERING must not call the base, even if its flush would return WAIT.
        flush.flush_waits = 1;
        CHECK(flush.PacketDataIn(OCSD_OP_FLUSH, 0, 0) == OCSD_RESP_CONT);
        CHECK(flush.flush_waits == 1 && flush.operations.empty());
        flush.flush_waits = 0;
        CHECK(flush.packets.empty());
        send(flush, ETM4_PKT_I_EVENT, 12);
        CHECK(flush.packets.empty());
        CHECK(send(flush, ETM4_PKT_I_TIMESTAMP, 13) == OCSD_RESP_CONT);
        CHECK(flush.packets.size() == 5);
        const size_t copy_at = context_triggers[trigger] == ETM4_PKT_I_TRACE_ON ? 1 : 0;
        CHECK(flush.packets[copy_at].pkt_valid.bits.timestamp_copied);
        CHECK(flush.packets[copy_at].getTS() == 1234 && !flush.packets[copy_at].pkt_valid.bits.cc_valid);
        CHECK(flush.indexes[copy_at] == 10);
        CHECK(flush.packets[2].getType() == ETM4_PKT_I_EVENT && flush.indexes[2] == 11);
        CHECK(flush.packets[3].getType() == ETM4_PKT_I_EVENT && flush.indexes[3] == 12);
        CHECK(!flush.packets[4].pkt_valid.bits.timestamp_copied && flush.indexes[4] == 13);
        CHECK(flush.packets[4].getCC() == 42);
    }
    // EOT must terminate lookahead and remain pending even if the last packet waits.
    for (size_t wait_at = 1; wait_at <= 2; ++wait_at) {
        describe("EOT during lookahead: WAIT at output " + std::to_string(wait_at) +
                 "; resume drain and deliver EOT exactly once");
        Probe stalled;
        send(stalled, ETM4_PKT_I_CTXT, 0);
        send(stalled, ETM4_PKT_I_EVENT, 1);
        stalled.wait_at = wait_at;
        CHECK(stalled.PacketDataIn(OCSD_OP_EOT, 0, 0) == OCSD_RESP_WAIT);
        CHECK(stalled.packets.size() == wait_at && stalled.operations.back() == 'D');
        CHECK(stalled.PacketDataIn(OCSD_OP_FLUSH, 0, 0) == OCSD_RESP_CONT);
        CHECK(stalled.packets.size() == 2 && stalled.operations.back() == 'E');
        unsigned ends = 0;
        for (size_t i = 0; i < stalled.operations.size(); ++i)
            if (stalled.operations[i] == 'E') ++ends;
        CHECK(ends == 1);
        CHECK(stalled.PacketDataIn(OCSD_OP_FLUSH, 0, 0) == OCSD_RESP_CONT);
        CHECK(stalled.operations.back() == 'F');
    }
    describe("Idle FLUSH and EOT pass through to the base decoder");
    Probe idle;
    CHECK(idle.PacketDataIn(OCSD_OP_FLUSH, 0, 0) == OCSD_RESP_CONT);
    CHECK(idle.PacketDataIn(OCSD_OP_EOT, 0, 0) == OCSD_RESP_CONT);
    CHECK(idle.operations.size() == 2 && idle.operations[0] == 'F' && idle.operations[1] == 'E');
    describe("RESET discards active lookahead and permits subsequent input");
    Probe reset;
    send(reset, ETM4_PKT_I_CTXT, 0);
    CHECK(reset.PacketDataIn(OCSD_OP_FLUSH, 0, 0) == OCSD_RESP_CONT);
    CHECK(reset.packets.empty());
    reset.PacketDataIn(OCSD_OP_RESET, 0, 0);
    send(reset, ETM4_PKT_I_TIMESTAMP, 1);
    CHECK(reset.packets.size() == 1);
    describe("RESET discards a stalled drain without replaying buffered packets");
    Probe reset_drain;
    send(reset_drain, ETM4_PKT_I_CTXT, 0);
    reset_drain.wait_at = 1;
    CHECK(send(reset_drain, ETM4_PKT_I_TIMESTAMP, 1) == OCSD_RESP_WAIT);
    CHECK(reset_drain.PacketDataIn(OCSD_OP_RESET, 0, 0) == OCSD_RESP_CONT);
    CHECK(send(reset_drain, ETM4_PKT_I_EVENT, 2) == OCSD_RESP_CONT);
    CHECK(reset_drain.packets.size() == 2);
    CHECK(reset_drain.packets.back().getType() == ETM4_PKT_I_EVENT);
    describe("Disabled context timestamp mode passes packets through immediately");
    Probe disabled(false);
    send(disabled, ETM4_PKT_I_CTXT, 0);
    CHECK(disabled.packets.size() == 1);
    describe("Trace without timestamps bypasses lookahead");
    Probe no_timestamps(true, false);
    send(no_timestamps, ETM4_PKT_I_CTXT, 0);
    CHECK(no_timestamps.packets.size() == 1);
    send(no_timestamps, ETM4_PKT_I_TIMESTAMP, 1);
    CHECK(no_timestamps.packets.size() == 2);
#ifdef _WIN32
    _putenv_s("OPENCSD_CONTEXT_TS_BUFFER_SIZE", "10");
#else
    setenv("OPENCSD_CONTEXT_TS_BUFFER_SIZE", "10", 1);
#endif
    describe("Configured 10-packet limit drains at the exact boundary");
    Probe configured;
    send(configured, ETM4_PKT_I_CTXT, 0);
    for (unsigned i = 1; i < 9; ++i)
        send(configured, ETM4_PKT_I_EVENT, i);
    CHECK(configured.packets.empty());
    send(configured, ETM4_PKT_I_EVENT, 9);
    CHECK(configured.packets.size() == 10);
#ifdef _WIN32
    _putenv_s("OPENCSD_CONTEXT_TS_BUFFER_SIZE", "10");
#else
    setenv("OPENCSD_CONTEXT_TS_BUFFER_SIZE", "10", 1);
#endif
    for (unsigned trigger = 0; trigger < 2; ++trigger) {
        describe(std::string(trigger == 0 ? "Context" : "Trace On") +
                 ": real decoder emits copied timestamp before original; " +
                 "only original retains its cycle count");
        Sink sink;
        TrcPktDecodeEtmV4I actual;
        actual.setComponentOpMode(ETM4_OPFLG_PKTDEC_CONTEXT_TS);
        actual.setUsesMemAccess(false);
        actual.setUsesIDecode(false);
        actual.getTraceElemOutAttachPt()->attach(&sink);
        EtmV4Config config;
        ocsd_etmv4_cfg regs = static_cast<const ocsd_etmv4_cfg &>(config);
        regs.reg_configr |= (1U << 4) | (1U << 11);
        regs.reg_idr1 = (regs.reg_idr1 & ~0xFF0U) | 0x460U;
        regs.reg_idr0 |= 0x800000U; // timestamp marker support
        config = &regs;
        CHECK(actual.setProtocolConfig(&config) == OCSD_OK);
        EtmV4ITrcPacket packet;
        packet.initStartState();
        packet.setType(ETM4_PKT_I_ASYNC);
        actual.PacketDataIn(OCSD_OP_DATA, 0, &packet);
        packet.initNextPacket(); packet.setType(ETM4_PKT_I_TRACE_INFO);
        packet.setTraceInfo(0);
        actual.PacketDataIn(OCSD_OP_DATA, 1, &packet);
        packet.initNextPacket(); packet.setType(triggers[trigger]);
        if (triggers[trigger] == ETM4_PKT_I_CTXT)
            packet.setContextInfo(true);
        actual.PacketDataIn(OCSD_OP_DATA, 2, &packet);
        packet.initNextPacket(); packet.setType(ETM4_PKT_I_TS_MARKER);
        actual.PacketDataIn(OCSD_OP_DATA, 3, &packet);
        packet.initNextPacket(); packet.setType(ETM4_PKT_I_TIMESTAMP);
        packet.setTS(1234, 64); packet.setCycleCount(42);
        actual.PacketDataIn(OCSD_OP_DATA, 4, &packet);
        CHECK(actual.PacketDataIn(OCSD_OP_EOT, 4, 0) == OCSD_RESP_CONT);
        unsigned copied = 0, original = 0;
        for (size_t i = 0; i < sink.elements.size(); ++i) {
            const OcsdTraceElement &elem = sink.elements[i];
            if (elem.elem_type != OCSD_GEN_TRC_ELEM_TIMESTAMP) continue;
            CHECK(elem.timestamp == 1234);
            if (elem.timestamp_out_of_order) { ++copied; CHECK(!elem.has_cc && original == 0); }
            else { ++original; CHECK(elem.has_cc && elem.cycle_count == 42); }
        }
        CHECK(copied == 1 && original == 1);
    }
    progress.pass();
    std::cout << "\n*** All context timestamp buffer checks PASSED ***\n";
}
