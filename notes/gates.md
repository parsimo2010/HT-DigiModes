# Safety/recovery gates

The operator confirmed basic FM/DMR operation before any change and separately approved the DM-1701 codeplug read and the one Radioddity V02.03 CSV application write recorded in the arrival log. Those approvals do not carry over to a future write or RF operation. For every hardware operation, record:

| Gate | DM-1701 | DM-1801 | Evidence / date / approval |
|---|---|---|---|
| Exact model and interface verified | USB/DFU VERIFIED | PRO IDENTIFIED | DM-1701 native USB and factory update mode were used successfully. Board revisions and DM-1801 Pro cable remain unverified |
| Stock codeplug saved and hash recorded | PASS | OPEN | DM-1701 dmrconf binary read succeeded. Offline decode passed and SHA-256 was verified in the private manifest |
| Bootable stock recovery image | PASS | OPEN | Radioddity V02.03 CSV written and operator verified normal boot and operation, menu `V002.003`. Original `D012.006` was not dumped |
| Factory calibration preservation | PASS | OPEN | Three complete factory security registers saved privately after first boot and verified again after the station-specific update |
| Bootloader/update route identified | PASS | OPEN | Factory USB DFU and `radio_tool` 0.5.1 application-only write tested on DM-1701 |
| Stock FM/DMR smoke tests documented | PASS (pre-update) | PASS | Operator reported analog FM and DMR TX/RX before the update. After V02.03, operator confirmed general operation but no separate mode-by-mode or instrumented results were recorded |
| Conducted RF fixture | OPEN | OPEN | First M17 measurement used separate stub antennas in the operator-selected radiated setup |
| Specific flash / TX operation | COMPLETED | OPEN | Operator authorized the DM-1701 install and performed both physical PTT tests on 425.525 MHz |

Apply open gates to their corresponding operations. The operator may explicitly defer the stock RF baseline and choose a radiated test. Record application installation, factory readback and RF evidence separately.

## DM-1701 host evidence | 2026-11-24

LAB-004, M17-001 and the local LAB-009 build passed on the computer. UHD is installed. LAB-003 device inventory, LAB-006 fixture verification, LAB-007 instrumented stock captures, factory calibration readback and LAB-008 on-radio validation remain open. The [exact offline erase/write preview and bench worksheet](dm1701-bench.md) cover the plain comparison build. The tested stock fallback is still installed. NOT RUN ON HARDWARE.

The [M17 frame-generator test build](dm1701-m17-frame-build.md) has its own private DMR-codec-merged image, reproducible checksum and nine-sector offline write preview. Its read-only diagnostic passed in CPU emulation. Hardware gates remain open.

## LibreSDR receive path | 2026-11-25

LAB-003 passed for the connected LibreSDR on USB 3 with the qualified FPGA image: channel 0 sustained 960 ksample/s for five seconds with zero drops, overruns and RX timeouts. [Image selection, exact hashes, commands and results](../hardware/libresdr/qualification.md). LAB-006 fixture verification and LAB-007 instrumented stock-radio captures remain open. The DM-1701 firmware and RF gates are unchanged.

The [physical PTT test image and its sector-by-sector preview](dm1701-m17-ptt.md) passed the host radio-core and independent GNU Radio decoder tests. The DM-1701 to LibreSDR RF result is pending. The stock firmware is still installed.

## Proposed 425.525 MHz simplex test

The operator reports that the DM-1701 is in DFU and that the DM-1701 and LibreSDR each have a stub antenna a few feet apart in open air. There is no coupler or attenuator. LAB-006 remains open. The separation and burst duration do not establish a maximum peak input level for the SDR. The instrumented stock baseline is also outstanding.

The private candidate’s SHA-256 matched the build record. The pinned writer completed an offline DM-1701 dry run using the model key verified from the private stock package. The plan covers 976 blocks in MCU sectors 3–11, from 0x0800C000 up to 0x08100000 exclusive. The bootloader and external calibration registers are outside the write plan. No USB, flash or RF operation was performed. The factory calibration backup is pending first boot.

## Completed DM-1701 radiated test

The operator deferred the instrumented stock baseline. The handheld booted the M17 test firmware, the factory calibration was saved privately, and the SDR independently decoded six correct data frames over RF. The prior open-air proposal and host-only notes above are historical. [Install, measurements and capture replay](dm1701-m17-first-rf.md).

## DM-1701 receive candidate, 2026-11-29

The operator authorized the exact receive image and one reverse-link test, and confirmed the earlier radiated setup. The AnyRoad loader and application range matched the preview. Application and codec write completed. The candidate booted, and two reads of all 768 factory security-register bytes matched the private backup. The receive-window attempt failed before RF: the watchdog reset the handheld during software sync search, before USB reported increasing samples. Neither device transmitted. [Receive candidate and bench evidence](dm1701-m17-rx.md).

The operator then authorized revised image `84bdcdfc` and the bench test. The write completed and both readbacks again matched the factory backup. With no reboot, the handheld collected 119,552 samples in its full 15-second window, but the decoder reported 934 gaps. The RF preflight was not met, so neither device transmitted. The handheld was left on `84bdcdfc` after that trial.

The operator authorized timestamp image `a1b6fc4c` and one LibreSDR burst with the same antennas, spacing, station identification and frequency. The application write completed and two readbacks matched the factory backup. The quiet check passed at about 8 ksample/s and the only gap was the expected startup gap. UHD completed one 0.382 s transmit operation at minimum gain, but the handheld decoded no valid link setup or payloads. That trial ended with `a1b6fc4c` installed. [Test evidence](dm1701-m17-rx.md#timestamp-corrected-build-a1b6fc4c).

The operator authorized the receive-tap image `7202cbfd`. Its verified application-only write completed and two factory calibration readbacks matched. Each of five finite RF tests captured 111,616 uninterrupted samples from the handheld. With the radios about a foot apart the operator selected one +10 dB LibreSDR burst. Frontend B decoded all six exact payloads. The handheld input yielded no valid link or payload on replay. The radio finished on `7202cbfd`, idle at 425.525 MHz. [Capture and SDR verification](dm1701-m17-rx.md#raw-receive-capture-and-rf-verification-7202cbfd).


## Standalone M17 on the DM-1701

On 2026-11-29 revision `1d27b1a3` passed bidirectional voice and six-frame data testing on the operator’s radiated 425.525 MHz bench. The radio’s speaker and physical PTT were verified with the programming cable removed. All 976 application blocks were written, the factory calibration matched twice after reboot, and a clean build reproduced the private image. [Operating details and measurements](dm1701-m17-voice.md).

## WPSD receive fix on the DM-1701

The operator keyed the DroidStar test calls and authorized receive-only LibreSDR capture. The RF header showed the literal `ALL` address that the previous firmware rejected. The operator then installed the plain `3f24247a` application personally, confirmed the receive fix, and reported an on-air contact. This is not a new calibration readback or a full hardware regression. [v0.1.3 build and evidence](dm1701-m17-rx-policy.md)
