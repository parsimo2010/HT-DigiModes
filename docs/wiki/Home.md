# DM-1701 M17 operator guide

M17 is a digital voice mode. You choose a frequency as you would for analog FM, but an M17 call also carries your callsign, a destination, and a Channel Access Number (CAN). This guide is for the **HT DigiModes DM-1701 menu build**, not stock Baofeng firmware or the earlier M17 bench image.

## Install experimental v0.1.3

Download `rfoundry_dm1701_m17_3f24247a.bin` from the [v0.1.3 release](https://github.com/parsimo2010/HT-DigiModes/releases/tag/v0.1.3). Use the [RadioFoundry online flasher](https://radiofoundry.org/flash/) with the Baofeng DM-1701 USB programming cable. If you're still on factory firmware, install regular RadioFoundry first and keep the full backup privately.

For the experimental build, choose **Install**, select **Baofeng DM-1701**, and on the **Build** step expand **Use my own firmware build** to select the **.bin**. Connect the radio powered on normally and choose **RadioFoundry** under **Current Firmware**. The browser handled update mode automatically in the tested install and produced a full backup. Follow its instructions if it asks for manual entry.

Confirm build `3f24247a` in **Settings → My radio → About**. The operator confirmed the receive fix and reported an on-air contact on this build. Broader testing is still in progress. [Release notes](https://github.com/parsimo2010/HT-DigiModes/releases/tag/v0.1.3)

## Make your first simplex call

1. From Home, press **\*** to open Quick Settings. Press **4 Mode** until the screen says **M17**, then press red **Back**. Mode opens the VFO if you were on a saved channel. The VFO lets you tune directly without changing that memory.
2. Enter the agreed M17 simplex frequency and press **OK**. Confirm Quick **5 TX freq** has no split for a simplex call.
3. Open **\*** → **2 Setup**. You can also get there from **OK** → **Settings** → **M17**, even when you are in FM or DMR.
4. Enter your own **Callsign**. Leave **Destination** at **All** and **Hear all** and **CAN RX check** **Off** for an initial simplex test. Start with **CAN 0** unless the other operator specifies a different CAN. On Home check the receive frequency and destination, and make sure the transmit frequency has no split.
5. Set the transmit power with **\*** → **1 Power**, or use **SK3** at the bottom of the side keys. Hold the handset's **PTT**, speak into the microphone, then release it to listen. The radio receives M17 automatically. Turn up the volume to hear the other station.

![Simulated DM-1701 Quick Settings with M17 selected](https://raw.githubusercontent.com/parsimo2010/HT-DigiModes/main/docs/wiki/images/dm1701-m17-quick.png)

## What each setting does

| On the radio | What it means | How to use it |
| --- | --- | --- |
| **Callsign** | Your station's identity. Every M17 transmission includes it so the other radio knows who sent the call. It is separate from a numeric **DMR ID**. | Press **OK** to edit and **OK** to save. If this field is **Not set**, M17 can receive broadcasts and reflector calls but won't transmit. |
| **Destination** | Who your transmission is meant for. This setting does not filter incoming calls. **All** is a broadcast. A callsign addresses a particular station. A compatible repeater or gateway may give you a specific destination to enter. Addressing is not encryption. | Use **All** for a general call or first simplex check. From M17 Home, press **#** to edit this field directly. To return to **All**, erase the whole field and press **OK**. |
| **CAN** | A number from **0–15** sent with every call. It lets a receiver tell apart stations or systems using the same frequency. It is not a channel number or a privacy setting. | Press **OK**, use **Up/Down** or the channel knob, then **OK** to save. **Back** cancels. If using a repeater, match its published CAN. |
| **CAN RX check** | Controls whether the radio ignores calls with a different CAN. It is independent of **Hear all**. | Press **OK** to toggle. **Off** is the default. **On** admits only calls whose CAN matches yours, even when **Hear all** is on. |
| **Hear all** | A saved receive option. When on, the radio also plays supported calls to other stations and custom gateway destinations. It does not change what you transmit. | Press **OK** to toggle. Leave it **Off** for normal filtering. Hold **SK1** above PTT to bypass both destination and CAN filters temporarily. |
| Quick **1 Power** | The transmit power preset. It changes output power, not the M17 waveform. | Each press steps through the radio's full list of presets. The lowest side key (**SK3**) does the same. The VFO saves your selection. |
| **TX timeout** | The maximum length of a voice transmission while you hold PTT. | Go to **Settings → Talk & listen → TX timeout**. Select the desired limit or **Off**. **Off** keeps transmitting while you hold PTT, until you let go or a normal radio protection intervenes. |
| Quick **6 VOX** | Voice-operated transmit. When enabled, microphone audio can start a transmission without pressing PTT. | M17 VOX starts off and is independent of FM VOX. Switch it on when you want voice activation. The radio ends the transmission after the quiet tail. Use physical PTT for the initial bench check. |
| Quick **5 TX freq** | The frequency your radio transmits on. Simplex uses the same frequency to talk and listen. A conventional repeater usually has a different input and output. | For simplex, leave the split **Off**. For a repeater, tune its output on Home and use **5 TX freq** to set its input. Split tuning is in the test build, but repeater interoperability has not been bench verified. |

**What plays with Hear all off.** Normal receive accepts both standard broadcast and the literal `ALL` used by some hotspots, calls addressed to your callsign, `ECHO` and `INFO` gateway replies, and recognized M17, XLX and URF reflector modules.

![Simulated M17 settings screen with Hear all off](https://raw.githubusercontent.com/parsimo2010/HT-DigiModes/main/docs/wiki/images/dm1701-m17-setup.png)

**Typing an address.** Tap a number repeatedly to pick its letter, then pause before using that same key for the next character. Hold a number key to type its digit. **#** switches between letter and digit entry. In letter mode, repeated taps on **0** cycle through zero, space, hyphen, slash, and period. **\*** or **Back** deletes the last character. **OK** saves. Hold **Back** to return Home without saving. Addresses can be up to nine characters. Use spaces only inside an address, such as when the system specifies a separate module letter.

## Switching modes and checking the radio

- **Quick 4 is always Mode.** Press **\*** → **4 Mode** to cycle **FM → DMR → NXDN → M17 → FM**. From a saved channel, the radio opens its VFO in the next mode without copying or editing the memory. If the VFO already has a frequency and split, it keeps them. Check both frequencies before transmitting. **DMR ID and name** remains under **Settings → My radio**. DMR and NXDN voice require the existing or locally installed voice codec.
- **M17 uses one VFO.** Selecting M17 stops dual watch and band scan. Quick **7 Dual watch** and **Tools → Scan** are unavailable in M17. Holding **SK2**, the key just below PTT, won't restart it. An M17 VFO cannot be watched as the other pane from a non-M17 mode either. To use dual watch again, select an eligible non-M17 mode and turn it back on.
- **Some controls are fixed or unavailable.** M17 uses the fixed narrow radio profile required for its waveform. The FM bandwidth and tone controls do not change it. The firmware saves M17 settings and VFO mode separately from the codeplug. It does not store M17 as a codeplug channel. It sends plain Codec2 3200 voice. The monitor-plus-PTT data burst is a bench diagnostic, not a messaging feature.

## If you hear nothing

Check that both radios are on the intended transmit and receive frequencies, both say **M17**, and the speaker volume is up. Start with **All** and **CAN RX check Off** on both ends. If that works, try a directed call to the receiving radio's exact callsign. Turn **CAN RX check On** last, and check that the transmitting and receiving CAN settings match. If the radio reports **No M17 callsign** when you press PTT, set **Callsign** in M17 settings.

If DroidStar or an **ECHO** reply plays only with **SK1** held on an older build, install v0.1.3. Leave **Hear all Off** and **CAN RX check Off** for the first test. If your hotspot supports **ECHO**, try a short call to it and release SK1 before the reply starts. Then clear the transmit destination back to **All** and try a new DroidStar **3200 Voice** transmission. For an unusual destination, try **Hear all On** before another new call. The firmware needs to hear the start of a call. Unplug the programming cable when checking the speaker. [Build and test record](https://github.com/parsimo2010/HT-DigiModes/blob/main/notes/dm1701-m17-rx-policy.md)

After flashing, save your M17 setup, turn the knob off and back on, and recheck the settings and mode before trying RF. The programming accessory's PTT input is disabled in this image. Use the radio's own PTT button. The [main README TODO list](https://github.com/parsimo2010/HT-DigiModes#todo--m17-firmware-and-bench-verification) separates features still to implement from bench checks.

### Further reading

- [Connect Systems CS7000 M17 operating manual](https://www.connectsystems.com/products/top/radios/CS7000_M17/Using%20the%20CS7000%20M17%20Radio.pdf) for examples of Callsign, Destination, CAN, and CAN receive checking on another radio.
- [OpenRTX user guide](https://github.com/OpenRTX/openrtx.github.io/blob/master/user_guide.md) for the precedent for **#** as the destination shortcut.
- [M17 Protocol Specification](https://spec.m17project.org/files/M17_spec.pdf) for the over-the-air address and CAN fields.
