# Cisco SPA112 — OVH SIP line (Belgium)

[![Dial plan tests](https://github.com/manuc66/cisco-spa112-ovh-belgium/actions/workflows/test.yml/badge.svg)](https://github.com/manuc66/cisco-spa112-ovh-belgium/actions/workflows/test.yml)

**English** | [Français](README.fr.md) | [Nederlands](README.nl.md)

*Last updated: 26 December 2026*

Configuration of an OVH SIP line (`sip.ovh.be`) on a Cisco SPA112, with
settings adapted for Belgium. Tested on firmware 1.4.1SR1(002); latest
available version: 1.4.1 SR5.

Web UI access: `https://<spa112-ip>/` (IP announced by the IVR: pick up the
phone and dial `****110#`). Default admin credentials: `admin` / `admin` —
change them.

## 1. Voice > Line 1

| Field | Value |
|---|---|
| Line Enable | `yes` |
| Proxy | `sip.ovh.be` (or the one shown in the OVH customer area, e.g. `sip3.ovh.be`) |
| Register | `yes` |
| Register Expires | `1800` |
| Use Outbound Proxy | `yes` |
| Outbound Proxy | `sip.ovh.be:5962` |
| Display Name | `<phoneNumber>` |
| User ID | `<phoneNumber>` |
| Password | `<OVH line password>` |
| Use Auth ID | `yes` |
| Auth ID | `<phoneNumber>` |
| **SIP URI** | `<phoneNumber>` **(required)** |
| Dial Plan | see below |

### Dial Plan

```
(112S0|100S0|101S0|04[5-9]xxxxxxxS0|0[12356789]xxxxxxxS0|04[01234]xxxxxxS0|00[123459]xxxxxxxxx.)
```

- `112S0`, `100S0`, `101S0`: Belgian emergency numbers, dialled immediately.
- `04[5-9]xxxxxxxS0`: Belgian mobile numbers 045x to 049x (10 digits), dialled immediately.
- `0[12356789]xxxxxxxS0`: fixed lines 01, 02, 03, 05, 06, 07, 08, 09 (9 digits).
- `04[01234]xxxxxxS0`: fixed lines 04 (Liège area, 9 digits); the 3rd digits 5 to 9
  are reserved for mobiles, so there is no overlap with the mobile pattern.
- `00[123459]xxxxxxxxx.`: international (country codes starting with 1, 2, 3, 4, 5 or 9).
  To allow all countries: `00[1-9]xxxxxxxxx.`.

Note: the old dial plan did not cover recent mobile prefixes (0451, 0455, 0456,
0458, 0460, 0461, 0465–0469, 0480, 0481) and waited for the interdigit timer
(~3 s) before dialling.

## 2. Audio Configuration (Voice > Line 1)

| Field | Value |
|---|---|
| Preferred Codec | `G729a` |
| Second Preferred Codec | `G711u` (or `G711a` depending on the codecs allowed in the OVH customer area) |
| DTMF Tx Method | `Auto` |

Check in the OVH customer area (Telephony > Line > Codecs) that the selected
codecs are allowed.

## 3. Voice > Regional

### Call Progress Tones (Belgian standard, 425 Hz)

| Field | Value |
|---|---|
| Dial Tone | `425@-10;10(*/0/1)` |
| Busy Tone | `425@-10;10(.5/.5/1)` |
| Reorder Tone | `425@-10;10(.167/.167/1)` |
| Ring Back Tone | `425@-10;*(1/3/1)` |

Optional: `Second Dial Tone`, `Outside Dial Tone`, `Prompt Tone` can be set to
`425@-10;10(*/0/1)`.

### Distinctive Ring Patterns

| Field | Value |
|---|---|
| Ring1 Cadence | `60(1/3)` (1 s ringing / 3 s silence) |

### Ring and Call Waiting Tone Spec

| Field | Value |
|---|---|
| Ring Waveform | `Sinusoid` |
| Ring Frequency | `50` |
| Ring Voltage | `60` (use `70` if the phone ringer is too weak) |
| Synchronized Ring | `no` |

### Miscellaneous

| Field | Value |
|---|---|
| FXS Port Impedance | `270+750\|\|150nF` |
| FXS Port Input Gain | `0` |
| FXS Port Output Gain | `0` |
| DTMF Playback Level | `-16` |
| Caller ID Method | `Bellcore(N.Amer,China)` (current value; if the phone's caller ID display does not work: try `ETSI DTMF`, or `ETSI FSK` with FSK standard `v.23`) |
| Caller ID FSK Standard | `bell 202` (or `v.23` with `ETSI FSK`) |

## 4. Network Setup > Basic Setup > Time Settings

| Field | Value |
|---|---|
| Time Zone | `(GMT+01:00) France, Germany, Italy` (or Brussels) |
| Adjust Clock for Daylight Saving Changes | checked (automatic) |
| NTP Server | `0.ciscosb.pool.ntp.org` (default value) |

The Time Zone is not in the Voice > Regional tab but in Network Setup.

## 5. Notes and troubleshooting

- **Registration**: the *SIP URI* field must contain the line number, otherwise
  registration fails.
- **Proxy / codecs**: if registration fails, check the actual registration
  server in the OVH customer area (e.g. `sip3.ovh.be`) and the allowed codecs
  (`G729`, `G711`).
- **Order of operations**: after changing settings in Voice > Line 1 or
  Regional, click Submit; the voice module restarts (~30–60 s). Then check in
  Voice > Information that `Registration State` is `Registered`.
- **Security**:
  - change the admin password (default `admin/admin`);
  - disable web access from the WAN (Administration > Management > Web Access
    Management, "Web Utility Access") if not needed;
  - keep the SPA112 on the LAN only.
- **Firmware**: latest version **1.4.1 SR5** (2019), which fixes 2019 RCE
  vulnerabilities. The product is end-of-life: the unpatched CVE-2023-20126
  (unauthenticated firmware update) remains, so never expose the interface to
  the Internet.
- **Backup**: Administration > Config Management > Backup Configuration before
  any update. Restoring the configuration is unreliable on firmware 1.4.1 SR3
  to SR5.

## 6. FAQ

### Why does my SPA112 not register on OVH?
Check in this order: the **SIP URI** field = line number; the **Proxy** shown in
the OVH customer area (for example `sip.ovh.be` or `sip3.ovh.be`); the
**Outbound Proxy** `sip.ovh.be:5962`; **Use Auth ID = yes** with **Auth ID** =
number; the **password** of the OVH line (not the OVH account password); and
the **codecs** allowed by OVH (G729, G711). After a change, wait for the voice
module to restart and check `Registration State: Registered` in
*Voice > Information*.

### Which dial plan should I use on a SPA112 in Belgium?
```
(112S0|100S0|101S0|04[5-9]xxxxxxxS0|0[12356789]xxxxxxxS0|04[01234]xxxxxxS0|00[123459]xxxxxxxxx.)
```
It covers emergency numbers 112/100/101, Belgian mobiles 045x to 049x (10 digits),
Belgian fixed lines 01/02/03/05-09 and 04 (9 digits), and international `00…`.

### My SPA112 does not dial Belgian mobile numbers (047x, 048x, 049x, 046x, 045x)
An outdated Belgian dial plan (listing only `047x`, `0482-0489`, `049x`) rejects
recent mobile prefixes such as `0451`, `0455`, `0456`, `0458`, `0460`, `0461`,
`0465-0469`, `0480` or `0481`. Use the dial plan above.

### Which call progress tones should I use for Belgium on the SPA112?
Belgian standard: continuous dial tone at **425 Hz**; busy tone 425 Hz
0.5 s on / 0.5 s off; congestion tone 425 Hz about 0.167 s / 0.167 s; ringback
425 Hz 1 s on / 3 s off; ring cadence 1 s / 3 s. See the *Voice > Regional*
section.

### How do I find the IP address of the SPA112?
Pick up the phone connected to an FXS port and dial `****110#`: the adapter
announces its IP address. It is also listed in the box's DHCP leases.

### How do I change the time / time zone of the SPA112?
In *Network Setup > Basic Setup > Time Settings* (not in Regional):
`(GMT+01:00) France, Germany, Italy` for Belgium, automatic daylight saving
time, NTP `0.ciscosb.pool.ntp.org`.

## 7. Good to know: Belgian Do Not Call list

In Belgium, to reduce unsolicited telemarketing calls, you can register your
phone number on the official **Do Not Call Me** ("Ne m'appelez plus") list:
<https://www.donotcallme.be/en/>. Registration is free and is done **by phone
only**, at `02 882 19 75` (the website does not allow signing up online).

## Tests and contributions

The dial plan above is checked automatically by
[`tests/test_dialplan.py`](tests/test_dialplan.py) on every push and pull
request (GitHub Actions): it checks the length and syntax of the plan, makes
sure no `S0` pattern dials before the last digit (the fixed/mobile overlap
trap), and that emergency, fixed, mobile and international numbers are covered.
The check runs against every translation (`README*.md`) so the dial plans stay
in sync.

Corrections and improvements are welcome through issues and pull requests.
Please mention the firmware version tested and, if possible, update the test
cases when the dial plan changes.

## Nederlandse samenvatting

Zie [README.nl.md](README.nl.md) voor de volledige Nederlandse versie, en
[README.fr.md](README.fr.md) pour la version française.
