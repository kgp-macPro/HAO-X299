# Ethernet-to-Wi-Fi Internet Sharing on the physical X299

**December 12, 2026 · macOS Golden Gate 27.2.1 (`26B131`) · ASUS WS X299 Sage/10G**

The physical X299 shared its wired Internet connection over Wi-Fi to an iPhone 18 Pro. With cellular data switched off, the iPhone joined the Mac's “Mac Pro” network and loaded the public HAO-X299 GitHub page in Safari. The owner confirmed the cellular-data condition after the test. This is a completed physical browsing test for one client; it is not a new HAO patch or a claim about sustained throughput.

## Components and configuration

- **Source:** The motherboard's Intel X550-AT2 `Ethernet 1` connection, driven by IntelLucy. The connected `en0` port had independently negotiated 10GBASE-T and passed an interface-bound HTTPS/TLS test. 10GBASE-T describes the wired link negotiation, not measured Internet Sharing throughput.
- **Destination:** Broadcom BCM943602CDP Wi-Fi, bound to `AirPort_BrcmNIC` as `en5` with laobamac's SimpleBCM.
- **macOS controls:** System Settings → General → Sharing → Internet Sharing. Set **Share your connection from** to `Ethernet 1`; under **To devices using**, enable **Wi-Fi only**. Configure **Wi-Fi Options** with network name `Mac Pro`, channel `11`, WPA2-Personal and a password of at least eight characters. The password itself is neither recorded nor published. Turn Internet Sharing on after selecting the source and destination.

These are the settings used for this specific physical test. The built-in macOS feature and the already working Ethernet/Wi-Fi drivers supplied the data path. No binary, EFI, snapshot or HAO runtime change was made for Internet Sharing.

## What happened

1. The owner set `Ethernet 1` as the source and **Wi-Fi as the only destination**, configured the “Mac Pro” network, then enabled Internet Sharing. The macOS panel showed the sharing service on with only Wi-Fi selected.
2. The iPhone's Wi-Fi settings showed it connected to “Mac Pro.”
3. With cellular data disabled, iPhone Safari loaded the public HAO-X299 GitHub repository. The owner described this result as “jetzt ist es perfekt!” and separately confirmed that cellular data was off. The screenshot records the loaded page and active Wi-Fi; the owner's confirmation establishes the cellular-data condition, which is not visible in the screenshot.

## Evidence and limits

| Wi-Fi Options | Sharing enabled |
| --- | --- |
| [SSID and security](../screenshots/images/december-12-internet-sharing/wifi-options-ssid.png) | [Ethernet 1 → Wi-Fi](../screenshots/images/december-12-internet-sharing/ethernet-to-wifi-sharing-on.png) |

| iPhone association | Internet access |
| --- | --- |
| [Connected to “Mac Pro”](../screenshots/images/december-12-internet-sharing/iphone-joined-mac-pro.png) | [Safari opened the GitHub repository](../screenshots/images/december-12-internet-sharing/iphone-safari-over-shared-wifi.png) |

The [gallery](../screenshots/README.md#december-12-ethernet-to-wi-fi-internet-sharing) contains compact previews and original-resolution PNGs with SHA-256 checksums. The four public copies are byte-for-byte copies of the owner's approved screenshots. No password is revealed.

Only one iPhone and one browsing session were observed. Throughput, additional clients, range, reconnection, long-term stability and sharing after a reboot were not tested. This Ethernet-to-Wi-Fi path is distinct from the earlier **Personal Hotspot** test, where the X299 joined the iPhone's hotspot.
