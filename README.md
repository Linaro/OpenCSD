OpenCSD - An open source CoreSight(tm) Trace Decode library        {#mainpage}
===========================================================

This library provides an API suitable for the decode of ARM(r) CoreSight(tm) trace streams.

The library will decode formatted trace in three stages:

1. *Frame Deformatting* : Removal CoreSight frame formatting from individual trace streams.
2. *Packet Processing*  : Separate individual trace streams into discrete packets.
3. *Packet Decode*      : Convert the packets into fully decoded trace describing the program flow on a core.

The library is implemented in C++ with an optional "C" API.

Library Versioning
------------------

From version 0.4, library versioning will use a semantic versioning format
(per http://semver.org) of the form _Major.minor.patch_ (M.m.p).

Internal library version calls, documentation and git repository will use this format moving forwards.
Where a patch version is not quoted, or quoted as .x then comments will apply to the entire release.

Releases will be at M.m.0, with patch version incremented for bugfixes or documentation updates.

Releases will appear on the master branch in the git repository with an appropriate version tag.

CoreSight Trace Component Support.
----------------------------------

_Current Version 1.9.0-rc3_

### Current support:

- ETE   (v1.3) instruction trace - packet processing and packet decode.
- ETMv4 (v4.6 [A/R profile] v4.4 [M profile]) instruction trace - packet processing and packet decode.
- PTM   (v1.1) instruction trace - packet processing and packet decode.
- ETMv3 (v3.5) instruction trace - packet processing and packet decode.
- ETMv3 (v3.5) data trace - packet processing.
- STM   (v1.1) software trace - packet processing and packet decode.
- ITM   (v1.0) software trace - packet processing and decode.
- External Decoders - support for addition of external / custom decoders into the library.

### Support to be added:

- ETMv4 - V8.1M - M class specific instruction support - Branch forwards
- ETMv3 data trace - packet decode.
- ETMv4 data trace - packet processing and decode.
- ELA - packet processing. (decode is implementation specific - packet process and send payload to client)
- CMN - packet processing and decode.

Note: for ITM and STM, packet decode is combining Master+Channel+Marker+Payload packets into a single generic
output packet.


Note on the Git Repository.
---------------------------

This git repository for OpenCSD contains only source for the OpenCSD decoder library.
From version 0.4, releases appear as versioned tags on the master branch.

CoreSight kernel drivers and perf suport for CoreSight trace is maintained in the latest
upstream kernel versions.

One exception is a minor patch required for autoFDO support. 
See [autofdo.md](@ref AutoFDO).

Documentation
-------------

API Documentation is provided inline in the source header files, which use the __doxygen__ standard mark-up.
Run `doxygen` on the `./doxygen_config.dox` file located in the `./docs` directory..

    doxygen ./doxygen_config.dox

This will produce the documentation in the `./docs/html` directory. The doxygen configuration also includes
the `*.md` files as part of the documentation.

Application Programming using the Library
-----------------------------------------

See the [programmers guide](@ref prog_guide) for details on usage of the library in custom applications.
(`./docs/prog_guide/prog_guide_main.md`).


Building and Installing the Library
-----------------------------------

See [build_libs.md](@ref build_lib) in the `./docs` directory for build details.

The linux build makefile now contains options to install the library for a linux environment.


How the Library is used in Linux `perf`
---------------------------------------
The library and additional infrastructure for programming CoreSight components has been integrated 
with the standard linux perfomance analysis tool `perf`.


See [HOWTO.md](@ref howto_perf) for details.

How to use the Library, perf and Trace for AutoFDO
--------------------------------------------------
Capturing trace using perf and decoding using the library can 
generate profiles for AutoFDO.

See [autofdo.md](@ref AutoFDO) for details and scripts.

(`./tests/auto-fdo/autofdo.md`).


Version and Modification Information
====================================

- _Version 0.001_:  Library development - tested with `perf` tools integration - BKK16, 8th March 2016
- _Version 0.002_:  Library development - added in PTM decoder support. Restructure header dir, replaced ARM rctdl prefix with opencsd/ocsd.
- _Version 0.003_:  Library development - added in ETMv3 instruction decoder support.
- _Version 0.4_  :  Library development - updated decode tree and C-API for generic decoder handling. Switch to semantic versioning.
- _Version 0.4.1_:  Minor Update & Bugfixes - fix to PTM decoder, ID checking on test program, adds NULL_TS support in STM packet processor.
- _Version 0.4.2_:  Minor Update - Update to documentation for perf usage in 4.8 kernel branch.
- _Version 0.5.0_:  Library Development - external decoder support. STM full decode.
- _Version 0.5.1_:  Minor Update & Bugfixes - Update HOWTO for kernel 4.9. Build fixes for parallel builds
- _Version 0.5.2_:  Minor Update & Bugfixes - Update trace info packet string o/p + Cycle count packet bugfixes.
- _Version 0.5.3_:  Doc update for using AutoFDO with ETM and additional timestamp and cycle count options.
- _Version 0.5.4_:  Updates: X-compile for arm/arm64.  Remove deprecated VS2010 builds. Bugfix: GCC inline semantics in debug build. 
- _Version 0.6.0_:  Packet printers moved from tests into the main library. C++ and C APIs updated to allow clients to use them. 
                    Update to allow perf to insert barrier packets (4xFSYNC) which the decoder can be made to use to reset the decode state.
- _Version 0.6.1_:  Bugfix: instruction follower bug on A32 branch to T32.
- _Version 0.7.0_:  Add handling for trace return stack feature to ETMv4 and PTM trace.
- _Version 0.7.1_:  Bugfix: ETMv3 packet processor.
- _Version 0.7.2_:  Bugfix: ETMv4 decoder - fix exact match packet address follower.
- _Version 0.7.3_:  Bugfix: PTM decoder - issues with initialisation and ASYNC detection.
- _Version 0.7.4_:  Notification of change of repository for perf extensions. gcc 6.x build fixes.
- _Version 0.7.5_:  Bugfix: ETMv4 decoder memory leak. Linux build update - header dependencies force rebuild.
- _Version 0.8.0_:  Header restructure and build update to enable linux version to install library and C-API headers in standard locations.
                    Library output naming changed from 'cstraced' to 'opencsd'.
- _Version 0.8.1_:  Minor updates: Use install tool to copy headers. Changes to HOWTO for perf usage.                    
- _Version 0.8.2_:  Bugfix: C++ init errors fixed for CLANG build process.
- _Version 0.8.3_:  Bugfix: ETMv4 decoder issues fixed.
- _Version 0.8.4_:  build: makefile updates and improvements to get build process compatible with Debian packaging.
- _Version 0.9.0_:  Performance improvements for perf: Additional info in instruction range output packet. Caching memory accesses. 
				    Added Programmers guide to documentation.
- _Version 0.9.1_:  Bugfix: Crash during decode when first memory access is to address where no image provided.
- _Version 0.9.2_:  Bugfix: ETMv4: Incorrect Exception number output for Genric exception packets.
                    AutoFDO: update documentation for AutoFDO usage and add in "record.sh" script
- _Version 0.9.3_:  Bugfix: Test snapshot library not handling 'offset' parameters in dump file sections.
                    Install: ocsd_if_version.h moved to opencsd/include to allow installation on OS & use in compiling client apps.
- _Version 0.10.0_: 
    - __Updates__: Add additional information about the last instruction to the generic output packet.
    - __Docs__: update docs for updated output packet.
    - __Bugfix__: typecast removed from OCSD_VER_NUM in ocsd_if_version.h to allow use in C pre-processor.
    - __Bugfix__: ETMV4: Interworking ISA change between A32-T32 occasionally missed during instruction decode.

- _Version 0.10.1_: 
    - __Updates__: Build update - allow multi-thread make (make -j<N>).
    - __Docs__: Minor update to AutoFDO documentation.

- _Version 0.11.0_: 
    - __Update__: ETM v4 decoder updated to support ETM version up to v4.4
    - __Update__: Memory access callback function - added new callback signature to provide TraceID to client when requesting memory.
    - __Update__: Created new example program to demonstrate using memory buffer in APIs.
    - __Bugfix__: Typos in docs and source.
    - __Bugfix__: Memory accessor - validate callback return values.

- _Version 0.11.1_: 
    - __Update__: build:- change -fpic to -fPIC to allow Debian build on sparc.
    - __Bugfix__: build:- remove unused variable

- _Version 0.11.2_: 
    - __Update__: docs:- HOWTO.md update to match new perf build requirements.
    - __Bugfix__: Minor spelling typos fixed.

- _Version 0.12.0_: 
    - __Update__: Frame deformatter - TPIU FSYNC and HSYNC support added.
    - __Update__: ETM v4: Bugfix & clarification on Exception trace handling. Where exception occurs at a branch target before any instructions
                  have been executed, the preferred return address is also the target address of the branch instruction. This case now includes as specific flag in
                  the packet. Additionally any context change associated with this target address was being applied incorrectly.
    - _Update__: Core / Architecture mapping to core names as used by test programs / snapshots updated to include additional recent ARM cores.
    - __Update__: Docs: Update to reflect new exception flag. Update test program example to reflect latest output.
    - __Bugfix__: ETM v4: Valid trace info packet was not handled correctly (0x01, 0x00).
    - __Bugfix__: ETM v4: Error messaging on commit stack overflow.

- _Version 0.12.1_: 
    - __Update__: build: remove -g option from release build.
    - __Update__: tests: Snapshots can now use generic arch+profile names rather than core names, e.g. ARMv8-A
    - __Bugfix__: Instruction decode - v8.3 B[L]A{A|B}[Z] instructions mis-identified.
     -__Bugfix__: Transition from A64 to A32 can be mis-decoded if the trace implementation represents the transition 
                  as an individual address packet followed by a context packet. 

- _Version 0.12.2_:
    - __Bugfix__: Clean up memory leaks.
    - __Bugfix__: ETMv4: Ensure addressing history zeroed after TINFO.
    - __Update__: Allow GCC version to be included in build output path.
    - __Bugfix__: Packet printing update when WFI/WFE is P0 element.

- _Version 0.13.x_ : Intermediate development version.

- _Version 0.14.0_: 
    - __Update__: ETMv4 - decoder update & simplification to handle advanced trace features.
    - __Update__: ETMv4 - decoder support for speculative trace.
    - __Update__: Generic Elements: Additional information in EOT, UNSYNC, ON packets to give reason.
    - __Update__: Memaccess: Add EL2 secure memory space flag.
    - __Update__: Documentation: Updated for release changes and to reflect latest kernel version support for CoreSight.
    - __Update__: Perf helper scripts updated to reflect latest build flow.
    - __Bugfix__: Fix for component operational flag inputs.

- _Version 0.14.1_: 
    - __Update__: ETMv4 - Add support for Q elements.
    - __Bugfix__: build: fix logic issue for && operator. (github issue #23, sumitted by yabinc)

- _Version 0.14.2_: 
    - __Update__: Architecture versioning. Set enum tag values to make conversion to numeric version easier.
    - __Update__: I-decode: remove global temporary decode state data and replace with local instance data
                  to make library more easily usable in multi-threaded programs.
    - __Bugfix__: I-decode: Some Thumb instructions not correctly reported as implied returns.
                  (github issue #24, submitted by kongy).

- _Version 0.14.3_:
    - __Update__: Fix makefile to be compliant with RPM base distros. (github issue #26, submitted by jlinton)
    - __Update__: Add section to autofdo document.
    - __Bugfix__: STM: fix bug that was missing ASYNC packets. (github issue #27, reported by subhasish Karmakar)

- _Version 0.14.4_:
    - __Update__: makefile: Add DESTDIR to install targets. (github issue #30)
    - __Update__: tests: add script to run single test only.
    - __Update__: docs: update to location of ARM coresight driver backports directory.
    - __Bugfix__: ETMv3: Fix missing comma in string list. (github issue #31)
    - __Bugfix__: makefile: tests: Fix build race problem (github issue #32)
    - __Bugfix__: tests: fix ignore tpiu command line options (github issue #28)

- _Version 1.0.0_:
    - __New Decode Protocol__: Support added for the ETE protocol, used by ARM PEs that implement the FEAT_ETE 
                               feature. Supports new architectural features in this trace, including FEAT_TME. 
    - __Update__: Output Elememts: New protocol defines two new output elements. 
    - __Update__: Add support for WFIT / WFET instructions traced as P0 elements.
    - __Update__: Architecture versioning. Arch v8 + PEs may add features in a flexible manner, and ARM also
                  declares future features ahead of architecture versions to allow support to be added. 
                  APIs requiring an architecture version can now use ARCH_AA64 to declare a version of v8.3 +
                  additional features. This relaxes the strict versionnig rules that the decoder uses when
                  looking for Opcodes as trace waypoints.
    - __Update__: docs: Add linux 'man' file and installation.				  
    - __Bugfix__: build: Fix clean install, and remove static lib build test from main makefile to 
                  dev makefile only. (github issue #33)

- _Version 1.1.0_:
    - __Update__: ETM v4.6 support.
    - __Update__: C-API - add API functions to get last error and convert error code to string.
    - __Bugfix__: ETMv4/ETE - fix loop problem in commit elements.
    - __Bugfix__: ETMv4/ETE - make error handling consistent.
    - __Bugfix__: Add Pull request #36 from github (Ross Burton)
    - __Bugfix__: Add Pull request #37 from github (Ian Rogers)

- _Version 1.1.1_:
    - __Bugfix__: Fix include and install for ETE decoder headers.

- _Version 1.2.0_:
    - __Update__: Add API for counting packet decode statistics, and Frame debmux statistics.
    - __Update__: Update test scripts to allow additional command line options to be passed.
    - __Bugfix__: Fix various build warnings.
    - __Bugfix__: Remove unused variable (github issue #38 from Yi Kong)
    - __Bugfix__: Remove noisy printf (James Clark)
    - __Bugfix__: Fix documentation issues (github issues #39 & #40 from rbresalier)

- _Version 1.2.1_:
   - __Bugfix__: ETM4x / ETE - output of context elements to client can in some circumstances
                 be delayed until after subsequent atoms have been processed leading to incorrect
                 memory decode access via the client callbacks.
                 Fixed to flush context elements immediately they are committed.

- _Version 1.3.0_:
    - __Admin__: Dev versions now have patch versions at least +100 from root public version
    - __Update__: Add support for conditional branch (BC.cond) introduced for v8.8 / v9.3 architecture.
    - __Update__: ETE: Add support for NSE bit - security state bit defining Root / Realm states in FEAT_RME.

- _Version 1.3.1_:
    - __Bugfix__: Add header file in snapshot parser - fix build for certain libc++ libs (github issue #43 from manojgupta)
    - __Bugfix__: Fix typo in comment (github issue #42 from nothatDinger)

- _Version 1.3.2_:
    - __Bugfix__: ETM4x / ETE - 64 bit timestamp value - MS bit incorrectly masked to 1b0 during extraction from packet.

- _Version 1.3.3_:
    - __Update__: Add build directory for VS2022 build.
    - __Update__: Add test program for Coresight Frame Demux code
    - __Bugfix__: PTM: Fix incorrect extraction of Waypoint Address packet (github issue #48)
    - __Bugfix__: Frame Demux: Fix HSYNC, FSYNC and 4xFSYNC handling that was causing out-of-bounds reads
                  on invalid data input. (issues #49, #50 and #51). Fixed error handling for incorrect 
                  number of FSYNC packets in 4xFSYNC frame reset code that was not triggering an error
                  and allowing fun with mis-aligned input data.
    - __Bugfix__: Fix silent failure if incorrect config flags set when setting up frame demux modes.

- _Version 1.4.0_:
    - __Update__: ETE: Add support for Arch v9.4 FEAT_ITE. ETE v1p3, sw trace instrumentation.
                  Adds in new generic output packet type: OCSD_GEN_TRC_ELEM_INSTRUMENTATION.
    - __Bugfix__: Fix memory leak in mispredict handling (github issue #52 from yabinc)

- _Version 1.4.1_:
    - __Update__: Test: Update test program trc_pkt_lister with option to have no logging output - final stats only.
    - __Bugfix__: ETM4x: ETE: Fix memory leak / use after free (github issues #53, #58 from yabinc)
    - __Bugfix__: C-API: Fix memory leak with output sink object. (github issue #55)

- _Version 1.4.2_:
    - __Update__: Decoder memory access - add debug features and cacheing to improve performance of decode.
                  Caching controllable by API or environment variables.
    - __Update__: Decode debug options to control potential runaway debug when incorrect memory images input
                  to decoder.
                  
        - aarch64 instruction check for invalid instruction opcode. (any opcode with 0x0000 as top 16 bits).                     
        - optional instruction range maximum run limit. Set by environment variable.
                   
    - __Update__: Remove VS2015 support.
    - __Bugfix__: Memory spaces: ensure that decoder memory requests are correctly labelled with Realm and
                  root characteristics when appropriate.
    - __Bugfix__: M class tail chained interrupts now correctly handled.    
    - __Bugfix__: STM: - fix master and channel ID initialisation (github issue #61 from MommeSherif)
    - __Bugfix__: Test: update HOWTO.md and perf-test-script.base for new paths (github issue #60 from yuxy-c)
    - __Bugfix__: build: Fix GCC version dir handling for versions of GCC > 9.


- _Version 1.5.1_:
    - __Update__: ETE: Add support for Arch 9.5 FEAT_PAUTH_LR. Add new instructions to disassembler to 
                  recognise RETA<k>SPPC variants as indirect branches. Adds new test snapshots.

- _Version 1.5.2_:
    - __Update__: docs: Update documentation for test programs.
    - __Update__: docs: Update trc_pkt_lister man file.
    - __Bugfix__: build: fix warnings building library.
    - __Bugfix__: tests: Fix typo in trc_pkt_lister help output.

- _Version 1.5.3_:
    - __Update__: tests: Add timing information to trc_pkt_lister program.
    - __Update__: memacc: Add external interface to set memacc cache parameters. Update test programs.
    - __Bugfix__: etm4x: fix packet print typo.
    - __Bugfix__: docs: Minor fixes to docs and man file.
    - __Bugfix__: build: minor fix for clang compatibility.

- _Version 1.5.4_:
    - __Update__: Add operation flags to allow clients to enable additional checking modes.
                  Checks for inconsistencies in program image and incoming trace. Adds operational flags:-
       - `OCSD_OPFLG_N_UNCOND_DIR_BR_CHK` - check for N atom on unconditional direct branches.
       - `OCSD_OPFLG_STRICT_N_UNCOND_BR_CHK` - check for N atom on all unconditional branches.
       - `OCSD_OPFLG_CHK_RANGE_CONTINUE` - Inconsistent range continuity on not taken branches.
    - __Update__: Add operational flag `ETM4_OPFLG_PKTDEC_AA64_OPCODE_CHK` to enable aa64 opcode checks.

- _Version 1.5.5_:
    - __Bugfix__: memacc: Fix for memacc objects created in decode tree not being released correctly.
    - __Update__: build: Add support for MacOS build / clang.

- _Version 1.5.6_:
    - __Bugfix__: build: Fix issue with 'make -f <path to makefile>' no longer working for linux/macos build since 1.5.5.
    - __Update__: build: later versions of clang require additional includes to compile correctly.
    - __Update__: docs: Update autofdo docs to reflect latest requirements. Other minor docs updates.

- _Version 1.6.0_:
    - __Update__: ete: add FEAT_CMPBR instructions for decode (Arch v9.6)

- _Version 1.6.1_:
    - __Bugfix__: docs: Fix name of function referenced in API document. (github pr #71 kesyog)
    - __Bugfix__: etmv4: ete: Spec trace: Fix handling of uncommitted P0 on initial sync (github issue #76)
    - __Bugfix__: etmv4: ete: Spec trace: Fix handling of periodic TINFO packets (github issue #75)
    - __Bugfix__: etmv4: ete: Spec trace: Commit elements in cycle count packets no processed (github issue #74)
    - __Update__: Thumb2: Update handling of IT blocks in thumb trace to mark subsequent instructions as Conditional (github issue #72)

- _Version 1.7.1_:
    - __Update__: ITM: Add in new ITM decoder to the library.
                  Adds in tests and support in snapshot read and trc_pkt_lister.
    - __Bugfix__: Fix compile warning on init list order. (github #77, #80)

- _Version 1.8.0_:
    - __Update__: ete: Add support for FEAT_S1POE2 - handle TEXIT as branch for trace decode.
    - __Update__: ARM64 build: Add in support for ARM64 target in windows VS2022.
    - __Update__: etm4x: Add support for V8.1M additional T32 instructions LE, LETP, WS, WSTP as branches for 
                  trace decode. (github PR #73)
    - __Update__: build: Add in #include <new> required by later versions of CLANG tools. (github PR #82)
    - __Bugfix__: Fix double run of ITM test.
    - __Bugfix__: Fix build warnings in windows builds.

- _Version 1.8.1_:
    - __Bugfix__: Fix issue with raw trace printer NULL pointer if deformatter not present.
    - __Bugfix__: Fix issue with deformatter not correctly handling FSYNC detection correctly      
                  on short 2 byte aligned buffers or split across buffer boundary.
    - __Bugfix__: etmv4: Packet description string typo fixed. (github #84)
    - __Bugfix__: stm: Issue with waitASync routine (github #85), fix freq packet handling

- _Version 1.8.2_:
    - __Update__: tests: add python test script for cross platform use - replace linux only bash scripts.
    - __Update__: opencsd: memory access - added debug to trace memory accesses by library under control of env var.
    - __Bugfix__: tests: windows test program names differ from linux ones - fix to make same
    - __Bugfix__: etmv4: ete: Fix corner case for exception packet processing - issue with exception address
                  representing the previous branch target and the exception return address, plus return stack
                  issues. (github #88)
    - __Bugfix__: Fix mac-os build for test programs.

- _Version 1.8.3_:
    - __Update__: build: Experimental cmake build files. (github #89)
    - __Update__: build: Unix build - option to create non-versioned, statically linked c-api .so for 
                  distribution as part of a larger product. Will not install (github #91)
    - __Bugfix__: opencsd: etm4: Fix issue with M profile exception return packets - handle as 
                  P0 element for all M archs. (github #90)
    - __Bugfix__: opencsd: ete: etm4: TS marker packets valid in both protocols. Ensure invalid if not
                  in use as defined by ID register.
    - __Bugfix__: opencsd: etm4: Fix handling of exception return address in middle of 
                  part executed instruction. (github #92)  
    
- _Version 1.8.4_:
    - __Update__: build: Add itm headers to installation. (github #94)
    - __Bugfix__: opencsd: etm4: Fix handling of invalid TRACE_INFO packet. (github #93)

- _Version 1.9.0-rc3_:
    - __Update__: opencsd: etm4: ete: Add "context_ts" optional decoder mode, which will lookahead       
                  after context packets or trace on packets for the first timestamp. This will then
                  emit a copy immediately before the context packet or after trace on packet.
                  For clients (linux `perf`) that require timestamps to correctly determine the code
                  image to provide on a memory access request. Out of order timestamps are marked as
                  copies and lookahead buffer depth may be adjusted by environment var.
    - __Update__: opencsd: memaccess: The decoder caches code image memory lookups to improve efficiency.
                  These caches are invalidated on context packet. Add in client invalidation for cases 
                  were memory image might change without context (e.g. instruction poking for JIT code)
    - __Bugfix__: opencsd: ete: ITE instrumention support now enabled according to TRCIDR0 rather than       
                  ETE version.
    - __Bugfix__: Multiple corner cases in instruction detection and trace sequencing fixed:- 
    
        - Some instructions incorrectly not marked as conditional when cond flags set (LE, LETP, WLS, CMPBR).
        - Q element fallthrough on conditional branch not taken mis-attributed as taken.
        - IS1 target followed by 32-bit context loses thumb indicator.
        - Mispredicted branch pushes return stack according to corrected atom rather than original value.
        - Source address on ERET fails to output exception return element.
        - Source address element missing use of return stack in some cases.
        - ITE, events and timestamps could be skopped due to discard or end of trace processing.
        - Invalid IRQ values permitted.
       
    - __Bugfix__: opencsd: etm4: Fix initialisation error in instruction decoder. (github #95) 
    - __Bugfix__: opencsd: etm4: Fix memory issue on error flow in atom resolution. (github #96)



Licence Information
===================

This library is licensed under the [BSD three clause licence.](http://directory.fsf.org/wiki/License:BSD_3Clause)

A copy of this license is in the `LICENCE` file included with the source code.

Contact
=======

Using the github site: https://github.com/Linaro/OpenCSD

Mailing list: coresight@lists.linaro.org
