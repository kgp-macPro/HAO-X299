# X299 evidence gallery

Open a section to see the evidence and its test conditions. Each image links to its full-resolution public copy.

<details>
<summary>Physical X299 boot and Radeon VII</summary>

**Environment** ASUS WS X299 Sage/10G, Core i9-7980XE, Radeon VII and macOS Golden Gate 27.2.1 (`26B131`), booted from the dedicated 970 PRO.

[![About This Hack on physical X299, showing Golden Gate 27.2.1 and Radeon VII Metal 3](images/physical-x299/about-this-hack-metal-3.png)](images/physical-x299/about-this-hack-metal-3.png)

About This Hack (Glass) shows the physical desktop, the Golden Gate build and the Radeon VII with 16 GB and Metal 3. The app masks the serial in this capture. The independent Metal test compared 256 rendered RGBA pixels and 64 compute words. [Metal readback excerpt](../evidence/physical-x299-metal-readback.txt)

[![Hackintool lists PCI, Ethernet, Bluetooth and Radeon devices](images/physical-x299/hackintool-peripherals.png)](images/physical-x299/hackintool-peripherals.png)

Hackintool lists the X550 Ethernet ports, Bluetooth controller and Radeon VII graphics driver on the same physical build. This is device inventory. Ethernet activity was verified separately in the host test described in the [README](../README.md#physical-hardware-results).

[![Golden Gate display settings for the LG HDR 5K monitor](images/physical-x299/lg-hdr-display.png)](images/physical-x299/lg-hdr-display.png)

Golden Gate's Displays pane lists the connected LG HDR 5K monitor on the physical X299. The HDR toggle is shown enabled. HDR output quality and video decoder support were outside this display check.

</details>

## Intel build and installation in QEMU

<details>
<summary>Intel Recovery assembly, FileVault choice and post-restart desktop</summary>

[![Intel Tahoe Recovery terminal reporting assembly result zero](images/intel-recovery-shell-build/assembly-completed.png)](images/intel-recovery-shell-build/assembly-completed.png)

Intel Tahoe Recovery 26.7.3 (`25G342`), QEMU/HVF on the X299. The terminal reports `RESULT rc=0` after assembling the Golden Gate `26B131` image. Identifying volume fields are masked in the public copy. [Assembly log excerpt](../evidence/intel-assembly.txt)

| Milestone | Verified English evidence |
| --- | --- |
| Setup Assistant FileVault choice | The operator selected **Later** in the offline `26B131` guest. The [test record](../evidence/vm-filevault-status.json) records that setup completed with an opt-out. The [post-restart terminal excerpt](../evidence/vm-filevault-terminal-excerpt.txt) reports `FileVault is Off.` and `FileVault: No` for both APFS roles. |
| Post-restart desktop | The restarted `26B131` guest reached Finder using QEMU/HVF Standard VGA. The [serial trace excerpt](../evidence/vm-restart-finder.txt) records Finder in the GUI session. The guest terminal confirmed FileVault remained off. |

</details>

<details>
<summary>Additional physical hardware checks</summary>

**Environment** Physical X299, Golden Gate 27.2.1 (`26B131`) on the 970 PRO.

[![Bluetooth settings shows both Magic Keyboard and Magic Mouse connected](images/physical-x299/bluetooth-connected.png)](images/physical-x299/bluetooth-connected.png)

Bluetooth settings reports both peripherals connected. This public crop omits the computer name and the nearby-device list.

[![Golden Gate About pane in System Settings](images/physical-x299/system-settings-about.png)](images/physical-x299/system-settings-about.png)

The **About** pane within System Settings shows the Golden Gate version, Radeon VII and LG display. The separate Apple-menu **About This Mac** command failed in the live test.

[![Hackintool System view reports decoder failure](images/physical-x299/hackintool-video-decoder.png)](images/physical-x299/hackintool-video-decoder.png)

Hackintool shows `Decoder Failed`. This check concerns hardware video decoding. The separate Radeon VII render and compute readback passed.

</details>
