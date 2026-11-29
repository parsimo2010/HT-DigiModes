# DM-1701 M17 operator guide

M17 is a digital voice mode. You choose a frequency as you would for analog FM, but an M17 call also carries your callsign, a destination, and a Channel Access Number (CAN). This guide is for the **HT DigiModes DM-1701 menu build**, not stock Baofeng firmware or the earlier M17 bench image.

## Make your first simplex call

1. From Home, press green **OK**, then **4** for **Zones**. Select **VFO** at the top and press **OK**. VFO is the screen where you tune a frequency directly, without making a saved channel.
2. Enter the agreed M17 simplex frequency and press **OK**. Press **\*** for Quick Settings, then **4 Mode** until the screen says **M17**. Each press of **4** while Quick Settings is open steps to the next mode. Press red **Back** to return Home.
3. Open **\*** → **2 Setup**. You can also get there from **OK** → **Settings** → **M17**, even when you are in FM or DMR.
4. Enter your own **Callsign**. Leave **Destination** at **All**, **CAN** at **0**, and **CAN RX check** **Off** for an initial simplex test, unless the other operator has specified a different CAN. On Home check the receive frequency and destination, and make sure the transmit frequency has no split.
5. Set the transmit power with **\*** → **1 Power**, or use **SK3** at the bottom of the side keys. Hold the handset's **PTT**, speak into the microphone, then release it to listen. The radio receives M17 automatically. Turn up the volume to hear the other station.

![Simulated DM-1701 Quick Settings with M17 selected](https://raw.githubusercontent.com/parsimo2010/HT-DigiModes/main/docs/wiki/images/dm1701-m17-quick.png)

## What each setting does

| On the radio | What it means | How to use it |
| --- | --- | --- |
| **Callsign** | Your station's identity. Every M17 transmission includes it so the other radio knows who sent the call. It is separate from a numeric **DMR ID**. | Press **OK** to edit and **OK** to save. If this field is **Not set**, M17 can receive broadcasts but won't transmit. |
| **Destination** | Who the transmission is meant for. **All** is a broadcast. A callsign addresses a particular station. A compatible repeater or gateway may give you a specific destination to enter. Addressing is not encryption. | Use **All** for a general call or first simplex check. From M17 Home, press **#** to edit this field directly. To return to **All**, erase the whole field and press **OK**. |
| **CAN** | A number from **0–15** sent with every call. It lets a receiver tell apart stations or systems using the same frequency. It is not a channel number or a privacy setting. | Press **OK**, use **Up/Down** or the channel knob, then **OK** to save. **Back** cancels. If using a repeater, match its published CAN. |
| **CAN RX check** | Controls whether the radio ignores calls with a different CAN. It does not change the CAN you transmit or the destination a call is addressed to. | Press **OK** to toggle. **Off** is useful when listening for a first test. **On** lets through only calls whose CAN matches yours. With either setting, the radio normally plays broadcasts and calls to your own callsign. Hold **SK1** (above PTT) to monitor the next supported call regardless of destination or CAN. |
| Quick **1 Power** | The transmit power preset. It changes output power, not the M17 waveform. | Each press steps through the radio's full list of presets. The lowest side key (**SK3**) does the same. The VFO saves your selection. |
| **TX timeout** | The maximum length of a voice transmission while you hold PTT. | Go to **Settings → Talk & listen → TX timeout**. Select the desired limit or **Off**. **Off** keeps transmitting while you hold PTT, until you let go or a normal radio protection intervenes. |
| Quick **6 VOX** | Voice-operated transmit. When enabled, microphone audio can start a transmission without pressing PTT. | M17 VOX starts off and is independent of FM VOX. Switch it on when you want voice activation. The radio ends the transmission after the quiet tail. Use physical PTT for the initial bench check. |
| Quick **5 TX freq** | The frequency your radio transmits on. Simplex uses the same frequency to talk and listen. A conventional repeater usually has a different input and output. | For simplex, leave the split **Off**. For a repeater, tune its output on Home and use **5 TX freq** to set its input. Split tuning is in the test build, but repeater interoperability has not been bench verified. |

![Simulated M17 settings screen with default values](https://raw.githubusercontent.com/parsimo2010/HT-DigiModes/main/docs/wiki/images/dm1701-m17-setup.png)

**Typing an address.** Tap a number repeatedly to pick its letter, then pause before using that same key for the next character. Hold a number key to type its digit. **#** switches between letter and digit entry. In letter mode, repeated taps on **0** cycle through zero, space, hyphen, slash, and period. **\*** or **Back** deletes the last character. **OK** saves. Hold **Back** to return Home without saving. Addresses can be up to nine characters. Use spaces only inside an address, such as when the system specifies a separate module letter.

## Switching modes and checking the radio

- **FM, DMR, and NXDN stay separate.** In the VFO, **\*** → **4 Mode** cycles **FM → DMR → NXDN → M17 → FM** on this build. FM means analog voice, including on a simplex frequency. **DMR ID and name** remains under **Settings → My radio**. The private test image includes the locally merged voice codec needed for DMR and NXDN.
- **M17 uses one VFO.** Selecting M17 stops dual watch and band scan. Quick **7 Dual watch** and **Tools → Scan** are unavailable in M17. Holding **SK2**, the key just below PTT, won't restart it. An M17 VFO cannot be watched as the other pane from a non-M17 mode either. To use dual watch again, select an eligible non-M17 mode and turn it back on.
- **Some controls are fixed or unavailable.** M17 uses the fixed narrow radio profile required for its waveform. The FM bandwidth and tone controls do not change it. Use CAN RX check or hold SK1 for M17 receive filtering. This build saves M17 settings and the VFO mode across restarts, but it does not store M17 as a codeplug channel. It sends plain Codec2 3200 voice. The monitor-plus-PTT data burst is a bench diagnostic, not a messaging feature.

## If you hear nothing

Check that both radios are on the intended transmit and receive frequencies, both say **M17**, and the speaker volume is up. Start with **All** and **CAN RX check Off** on both ends. If that works, try a directed call to the receiving radio's exact callsign. Turn **CAN RX check On** last, and check that the transmitting and receiving CAN settings match. If the radio reports **No M17 callsign** when you press PTT, set **Callsign** in M17 settings.

The earlier build passed live two-way M17 voice and data. This menu build is a test candidate. The new controls have been tested on a computer. Transmit power, VOX, and duration still need an on-air or conducted check on the DM-1701. The lab radio booted the installed image with matching factory calibration. On-radio keypad acceptance and over-the-air tests are still pending. The programming accessory's PTT input is disabled in this image. Use the radio's own PTT button. For the image, test checklist and fallback, see the [current build and bench record](https://github.com/parsimo2010/HT-DigiModes/blob/main/notes/dm1701-m17-operating.md). The [main README TODO list](https://github.com/parsimo2010/HT-DigiModes#todo--m17-firmware-and-bench-verification) separates features still to implement from bench checks.

### Further reading

- [Connect Systems CS7000 M17 operating manual](https://www.connectsystems.com/products/top/radios/CS7000_M17/Using%20the%20CS7000%20M17%20Radio.pdf) for examples of Callsign, Destination, CAN, and CAN receive checking on another radio.
- [OpenRTX user guide](https://github.com/OpenRTX/openrtx.github.io/blob/master/user_guide.md) for the precedent for **#** as the destination shortcut.
- [M17 Protocol Specification](https://spec.m17project.org/files/M17_spec.pdf) for the over-the-air address and CAN fields.
