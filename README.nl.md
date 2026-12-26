# Cisco SPA112 — OVH SIP-lijn (België)

[![Dial plan tests](https://github.com/manuc66/cisco-spa112-ovh-belgium/actions/workflows/test.yml/badge.svg)](https://github.com/manuc66/cisco-spa112-ovh-belgium/actions/workflows/test.yml)

[English](README.md) | [Français](README.fr.md) | **Nederlands**

*Laatst bijgewerkt: 26 december 2026*

Configuratie van een OVH SIP-lijn (`sip.ovh.be`) op een Cisco SPA112, met
instellingen aangepast voor België. Getest op firmware 1.4.1SR1(002); nieuwste
beschikbare versie: 1.4.1 SR5.

Toegang tot de webinterface: `https://<spa112-ip>/` (IP-adres via de IVR:
neem de telefoon op en toets `****110#`). Standaard admin-inloggegevens:
`admin` / `admin` — wijzig deze.

## 1. Voice > Line 1

| Veld | Waarde |
|---|---|
| Line Enable | `yes` |
| Proxy | `sip.ovh.be` (of degene die in het OVH-klantengedeelte staat, bv. `sip3.ovh.be`) |
| Register | `yes` |
| Register Expires | `1800` |
| Use Outbound Proxy | `yes` |
| Outbound Proxy | `sip.ovh.be:5962` |
| Display Name | `<phoneNumber>` |
| User ID | `<phoneNumber>` |
| Password | `<wachtwoord van de OVH-lijn>` |
| Use Auth ID | `yes` |
| Auth ID | `<phoneNumber>` |
| **SIP URI** | `<phoneNumber>` **(verplicht)** |
| Dial Plan | zie hieronder |

### Dial Plan

```
(112S0|100S0|101S0|04[5-9]xxxxxxxS0|0[12356789]xxxxxxxS0|04[01234]xxxxxxS0|00[123459]xxxxxxxxx.)
```

- `112S0`, `100S0`, `101S0`: Belgische noodnummers, onmiddellijk verzonden.
- `04[5-9]xxxxxxxS0`: Belgische mobiele nummers 045x t/m 049x (10 cijfers), onmiddellijk verzonden.
- `0[12356789]xxxxxxxS0`: vaste nummers 01, 02, 03, 05, 06, 07, 08, 09 (9 cijfers).
- `04[01234]xxxxxxS0`: vaste nummers 04 (regio Luik, 9 cijfers); de 3e cijfers
  5 t/m 9 zijn voorbehouden voor mobiele nummers, dus geen overlap met het mobiele patroon.
- `00[123459]xxxxxxxxx.`: internationaal (landcodes die beginnen met 1, 2, 3, 4, 5 of 9).
  Voor alle landen: `00[1-9]xxxxxxxxx.`.

Opmerking: het oude dial plan dekte de recente mobiele prefixen niet (0451,
0455, 0456, 0458, 0460, 0461, 0465–0469, 0480, 0481) en wachtte op de
interdigit-timer (~3 s) voor het verzenden.

## 2. Audio Configuration (Voice > Line 1)

| Veld | Waarde |
|---|---|
| Preferred Codec | `G729a` |
| Second Preferred Codec | `G711u` (of `G711a` afhankelijk van de codecs toegestaan in het OVH-klantengedeelte) |
| DTMF Tx Method | `Auto` |

Controleer in het OVH-klantengedeelte (Telefonie > Lijn > Codecs) of de
gekozen codecs toegestaan zijn.

## 3. Voice > Regional

### Call Progress Tones (Belgische standaard, 425 Hz)

| Veld | Waarde |
|---|---|
| Dial Tone | `425@-10;10(*/0/1)` |
| Busy Tone | `425@-10;10(.5/.5/1)` |
| Reorder Tone | `425@-10;10(.167/.167/1)` |
| Ring Back Tone | `425@-10;*(1/3/1)` |

Optioneel: `Second Dial Tone`, `Outside Dial Tone`, `Prompt Tone` kunnen op
`425@-10;10(*/0/1)` worden gezet.

### Distinctive Ring Patterns

| Veld | Waarde |
|---|---|
| Ring1 Cadence | `60(1/3)` (1 s bellen / 3 s stilte) |

### Ring and Call Waiting Tone Spec

| Veld | Waarde |
|---|---|
| Ring Waveform | `Sinusoid` |
| Ring Frequency | `50` |
| Ring Voltage | `60` (zet `70` als de bel van de telefoon te zwak is) |
| Synchronized Ring | `no` |

### Miscellaneous

| Veld | Waarde |
|---|---|
| FXS Port Impedance | `270+750\|\|150nF` |
| FXS Port Input Gain | `0` |
| FXS Port Output Gain | `0` |
| DTMF Playback Level | `-16` |
| Caller ID Method | `Bellcore(N.Amer,China)` (huidige waarde; als de nummerweergave op de telefoon niet werkt: probeer `ETSI DTMF`, of `ETSI FSK` met FSK-standaard `v.23`) |
| Caller ID FSK Standard | `bell 202` (of `v.23` bij `ETSI FSK`) |

## 4. Network Setup > Basic Setup > Time Settings

| Veld | Waarde |
|---|---|
| Time Zone | `(GMT+01:00) France, Germany, Italy` (of Brussel) |
| Adjust Clock for Daylight Saving Changes | aangevinkt (automatisch) |
| NTP Server | `0.ciscosb.pool.ntp.org` (standaardwaarde) |

De Time Zone staat niet in het tabblad Voice > Regional maar in Network Setup.

## 5. Notities en probleemoplossing

- **Registratie**: het veld *SIP URI* moet het nummer van de lijn bevatten,
  anders mislukt de registratie.
- **Proxy / codecs**: als de registratie mislukt, controleer dan in het
  OVH-klantengedeelte de werkelijke registratieserver (bv. `sip3.ovh.be`) en
  de toegestane codecs (`G729`, `G711`).
- **Volgorde van bewerkingen**: na een wijziging in Voice > Line 1 of Regional
  op Submit klikken; de voice-module herstart (~30–60 s). Controleer daarna
  in Voice > Information of `Registration State` op `Registered` staat.
- **Beveiliging**:
  - wijzig het admin-wachtwoord (standaard `admin/admin`);
  - schakel webtoegang vanaf de WAN uit (Administration > Management > Web
    Access Management, "Web Utility Access") als je die niet nodig hebt;
  - houd de SPA112 alleen op het LAN.
- **Firmware**: nieuwste versie **1.4.1 SR5** (2019), die RCE-kwetsbaarheden
  uit 2019 verhelpt. Het product is end-of-life: de niet-gepatchte
  kwetsbaarheid CVE-2023-20126 (firmware-update zonder authenticatie) blijft
  aanwezig, dus stel de interface nooit bloot aan het internet.
- **Back-up**: Administration > Config Management > Backup Configuration vóór
  elke update. Het terugzetten van de configuratie is wisselvallig op firmware
  1.4.1 SR3 tot SR5.

## 6. FAQ

### Waarom registreert mijn SPA112 niet op OVH?
Controleer in deze volgorde: het veld **SIP URI** = nummer van de lijn; de
**Proxy** uit het OVH-klantengedeelte (bijvoorbeeld `sip.ovh.be` of
`sip3.ovh.be`); de **Outbound Proxy** `sip.ovh.be:5962`; **Use Auth ID = yes**
met **Auth ID** = nummer; het **wachtwoord** van de OVH-lijn (niet dat van het
OVH-account); en de **codecs** die OVH toestaat (G729, G711). Wacht na een
wijziging tot de voice-module opnieuw is gestart en controleer
`Registration State: Registered` in *Voice > Information*.

### Welk dial plan gebruiken op een SPA112 in België?
```
(112S0|100S0|101S0|04[5-9]xxxxxxxS0|0[12356789]xxxxxxxS0|04[01234]xxxxxxS0|00[123459]xxxxxxxxx.)
```
Het dekt de noodnummers 112/100/101, de Belgische mobiele nummers 045x t/m 049x
(10 cijfers), de vaste nummers 01/02/03/05-09 en 04 (9 cijfers), en
internationaal `00…`.

### Mijn SPA112 belt geen Belgische mobiele nummers (047x, 048x, 049x, 046x, 045x)
Een te oud Belgisch dial plan (dat alleen `047x`, `0482-0489`, `049x` vermeldt)
weigert recente mobiele prefixen zoals `0451`, `0455`, `0456`, `0458`, `0460`,
`0461`, `0465-0469`, `0480` of `0481`. Gebruik het dial plan hierboven.

### Welke kiestoon gebruikt België op de SPA112?
Belgische standaard: continue kiestoon op **425 Hz**; bezettoon 425 Hz
0,5 s aan / 0,5 s uit; congestietoon 425 Hz ongeveer 0,167 s / 0,167 s;
terugbeltoon 425 Hz 1 s aan / 3 s uit; belcadans 1 s / 3 s. Zie het gedeelte
*Voice > Regional*.

### Hoe vind ik het IP-adres van de SPA112?
Neem de telefoon op die op een FXS-poort is aangesloten en toets `****110#`:
het toestel kondigt zijn IP-adres. Het staat ook in de DHCP-leases van de box.

### Hoe wijzig ik de tijd / tijdzone van de SPA112?
In *Network Setup > Basic Setup > Time Settings* (niet in Regional):
`(GMT+01:00) France, Germany, Italy` voor België, automatische zomertijd,
NTP `0.ciscosb.pool.ntp.org`.

## 7. Goed om te weten: Belgische Bel-me-niet-meer-lijst

In België kun je je telefoonnummer laten opnemen in de officiële
**Do Not Call Me**-lijst ("Ne m'appelez plus" / Bel-me-niet-meer) om minder
reclame-oproepen te ontvangen: <https://www.donotcallme.be/>. Inschrijven is
gratis en gebeurt **alleen telefonisch** op het nummer `02 882 19 75` (via de
website kun je je niet online inschrijven).

## Tests en bijdragen

Het dial plan hierboven wordt automatisch gecontroleerd door
[`tests/test_dialplan.py`](tests/test_dialplan.py) bij elke push en pull
request (GitHub Actions): het script controleert de lengte en de syntaxe van
het plan, zorgt ervoor dat geen enkel `S0`-patroon belt vóór het laatste
cijfer (de valkuil van overlap tussen vaste en mobiele nummers), en dat
noodnummers, vaste, mobiele en internationale nummers gedekt zijn. De controle
loopt over alle vertalingen (`README*.md`) zodat de dial plans gelijk blijven.

Correcties en verbeteringen zijn welkom via issues en pull requests. Vermeld
graag de geteste firmwareversie en werk indien mogelijk de testgevallen bij
wanneer het dial plan verandert.

## Français / English

Zie [README.fr.md](README.fr.md) voor de volledige Franse versie en
[README.md](README.md) voor de Engelse versie.
