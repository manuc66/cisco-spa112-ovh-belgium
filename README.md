# Cisco SPA112 — ligne SIP OVH (Belgique)

[![Dial plan tests](https://github.com/manuc66/cisco-spa112-ovh-belgium/actions/workflows/test.yml/badge.svg)](https://github.com/manuc66/cisco-spa112-ovh-belgium/actions/workflows/test.yml)

*Dernière mise à jour : 26 décembre 2026*

Configuration d'une ligne OVH (sip.ovh.be) sur un Cisco SPA112, réglages
adaptés à la Belgique. Testé sur firmware 1.4.1SR1(002) ; dernière version
disponible : 1.4.1 SR5.

Accès à l'interface : `https://<ip-du-spa112>/` (IP annoncée par l'IVR :
décrocher et composer `****110#`). Identifiants admin par défaut : `admin` /
`admin` — à changer.

## 1. Voice > Line 1

| Champ | Valeur |
|---|---|
| Line Enable | `yes` |
| Proxy | `sip.ovh.be` (ou celui indiqué dans l'espace client OVH, p. ex. `sip3.ovh.be`) |
| Register | `yes` |
| Register Expires | `1800` |
| Use Outbound Proxy | `yes` |
| Outbound Proxy | `sip.ovh.be:5962` |
| Display Name | `<phoneNumber>` |
| User ID | `<phoneNumber>` |
| Password | `<mot de passe de la ligne OVH>` |
| Use Auth ID | `yes` |
| Auth ID | `<phoneNumber>` |
| **SIP URI** | `<phoneNumber>` **(indispensable)** |
| Dial Plan | voir ci-dessous |

### Dial Plan

```
(112S0|100S0|101S0|04[5-9]xxxxxxxS0|0[12356789]xxxxxxxS0|04[01234]xxxxxxS0|00[123459]xxxxxxxxx.)
```

- `112S0`, `100S0`, `101S0` : numéros d'urgence belges, envoi immédiat.
- `04[5-9]xxxxxxxS0` : mobiles belges 045x à 049x (10 chiffres), envoi immédiat.
- `0[12356789]xxxxxxxS0` : fixes 01, 02, 03, 05, 06, 07, 08, 09 (9 chiffres).
- `04[01234]xxxxxxS0` : fixes 04 (région de Liège, 9 chiffres) ; les 3es chiffres
  5 à 9 sont réservés aux mobiles, donc aucun chevauchement avec le motif mobile.
- `00[123459]xxxxxxxxx.` : international (indicatifs commençant par 1, 2, 3, 4, 5 ou 9).
  Pour autoriser tous les pays : `00[1-9]xxxxxxxxx.`.

Remarque : l'ancien dial plan ne couvrait pas les préfixes mobiles récents
(0451, 0455, 0456, 0458, 0460, 0461, 0465–0469, 0480, 0481) et attendait le
timer interdigit (~3 s) avant d'envoyer.

## 2. Audio Configuration (Voice > Line 1)

| Champ | Valeur |
|---|---|
| Preferred Codec | `G729a` |
| Second Preferred Codec | `G711u` (ou `G711a` selon les codecs autorisés dans l'espace client OVH) |
| DTMF Tx Method | `Auto` |

Vérifier dans l'espace client OVH (Téléphonie > Ligne > Codecs) que les codecs
choisis sont bien autorisés.

## 3. Voice > Regional

### Call Progress Tones (standard belge, 425 Hz)

| Champ | Valeur |
|---|---|
| Dial Tone | `425@-10;10(*/0/1)` |
| Busy Tone | `425@-10;10(.5/.5/1)` |
| Reorder Tone | `425@-10;10(.167/.167/1)` |
| Ring Back Tone | `425@-10;*(1/3/1)` |

Optionnel : `Second Dial Tone`, `Outside Dial Tone`, `Prompt Tone` peuvent être
mis à `425@-10;10(*/0/1)`.

### Distinctive Ring Patterns

| Champ | Valeur |
|---|---|
| Ring1 Cadence | `60(1/3)` (1 s de sonnerie / 3 s de silence) |

### Ring and Call Waiting Tone Spec

| Champ | Valeur |
|---|---|
| Ring Waveform | `Sinusoid` |
| Ring Frequency | `50` |
| Ring Voltage | `60` (mettre `70` si la sonnerie du téléphone est trop faible) |
| Synchronized Ring | `no` |

### Miscellaneous

| Champ | Valeur |
|---|---|
| FXS Port Impedance | `270+750\|\|150nF` |
| FXS Port Input Gain | `0` |
| FXS Port Output Gain | `0` |
| DTMF Playback Level | `-16` |
| Caller ID Method | `Bellcore(N.Amer,China)` (valeur actuelle ; si l'afficheur du téléphone ne fonctionne pas : essayer `ETSI DTMF`, ou `ETSI FSK` avec FSK standard `v.23`) |
| Caller ID FSK Standard | `bell 202` (ou `v.23` avec `ETSI FSK`) |

## 4. Network Setup > Basic Setup > Time Settings

| Champ | Valeur |
|---|---|
| Time Zone | `(GMT+01:00) France, Germany, Italy` (ou Bruxelles) |
| Adjust Clock for Daylight Saving Changes | coché (automatique) |
| NTP Server | `0.ciscosb.pool.ntp.org` (valeur par défaut) |

La Time Zone n'est pas dans l'onglet Voice > Regional mais dans Network Setup.

## 5. Notes et dépannage

- **Enregistrement** : le champ *SIP URI* doit être renseigné avec le numéro de
  la ligne, sinon l'enregistrement échoue.
- **Proxy / codecs** : si l'enregistrement échoue, vérifier dans l'espace client
  OVH le serveur d'enregistrement réel (p. ex. `sip3.ovh.be`) et les codecs
  autorisés (`G729`, `G711`).
- **Ordre des opérations** : après modification dans Voice > Line 1 ou
  Regional, cliquer Submit ; le module voix redémarre (~30–60 s). Vérifier
  ensuite dans Voice > Information que `Registration State` est `Registered`.
- **Sécurité** :
  - changer le mot de passe admin (par défaut `admin/admin`) ;
  - désactiver l'accès web depuis le WAN (Administration > Management > Web
    Access Management, « Web Utility Access ») si inutile ;
  - garder le SPA112 sur le LAN uniquement.
- **Firmware** : dernière version **1.4.1 SR5** (2019), qui corrige des
  vulnérabilités RCE de 2019. Le produit est en fin de vie : la faille non
  corrigée CVE-2023-20126 (mise à jour de firmware sans authentification)
  reste présente, donc ne jamais exposer l'interface sur Internet.
- **Sauvegarde** : Administration > Config Management > Backup Configuration
  avant toute mise à jour. La restauration de config est capricieuse sur les
  firmwares 1.4.1 SR3 à SR5.

## 6. FAQ

### Pourquoi mon SPA112 ne s'enregistre pas sur OVH ?
Vérifier dans l'ordre : le champ **SIP URI** = numéro de la ligne ; le **proxy**
indiqué dans l'espace client OVH (par exemple `sip.ovh.be` ou `sip3.ovh.be`) ;
l'**Outbound Proxy** `sip.ovh.be:5962` ; **Use Auth ID = yes** avec **Auth ID** =
numéro ; le **mot de passe** de la ligne OVH (pas celui du compte OVH) ; et les
**codecs** autorisés côté OVH (G729, G711). Après modification, attendre le
redémarrage du module voix et vérifier `Registration State: Registered` dans
*Voice > Information*.

### Quel dial plan utiliser sur un SPA112 en Belgique ?
```
(112S0|100S0|101S0|04[5-9]xxxxxxxS0|0[12356789]xxxxxxxS0|04[01234]xxxxxxS0|00[123459]xxxxxxxxx.)
```
Il couvre les urgences 112/100/101, les mobiles belges 045x à 049x (10 chiffres),
les fixes 01/02/03/05-09 et 04 (9 chiffres), et l'international `00…`.

### Mon SPA112 ne compose pas les mobiles belges (047x, 048x, 049x, 046x, 045x)
Un dial plan belge trop ancien (qui ne liste que `047x`, `0482-0489`, `049x`)
refuse les préfixes mobiles récents comme `0451`, `0455`, `0456`, `0458`,
`0460`, `0461`, `0465-0469`, `0480` ou `0481`. Utiliser le dial plan ci-dessus.

### Quelle tonalité pour la Belgique sur le SPA112 ?
Norme belge : tonalité de numérotation continue à **425 Hz** ; occupé 425 Hz
0,5 s on / 0,5 s off ; encombrement 425 Hz environ 0,167 s / 0,167 s ; retour
d'appel 425 Hz 1 s on / 3 s off ; cadence de sonnerie 1 s / 3 s. Voir la section
*Voice > Regional*.

### Comment trouver l'adresse IP du SPA112 ?
Décrocher le téléphone branché sur un port FXS et composer `****110#` : le
boîtier annonce son adresse IP. Elle est aussi visible dans la liste des baux
DHCP de la box.

### Comment changer l'heure / le fuseau horaire du SPA112 ?
Dans *Network Setup > Basic Setup > Time Settings* (pas dans Regional) :
`(GMT+01:00) France, Germany, Italy` pour la Belgique, heure d'été en
automatique, NTP `0.ciscosb.pool.ntp.org`.

## Tests et contributions

Le dial plan publié ci-dessus est vérifié automatiquement par
[`tests/test_dialplan.py`](tests/test_dialplan.py) à chaque push et pull request
(GitHub Actions) : il contrôle la longueur et la syntaxe du plan, vérifie
qu'aucun motif `S0` ne déclenche l'appel avant le dernier chiffre (le piège du
chevauchement entre fixes et mobiles), et que les urgences, fixes, mobiles et
numéros internationaux sont bien couverts.

Les corrections et améliorations sont bienvenues via les issues et pull
requests. Merci d'indiquer le firmware testé et, si possible, de mettre à jour
les cas de test quand le dial plan change.

## English summary (Cisco SPA112 + OVH Belgium)

Configuration of an **OVH SIP line** (`sip.ovh.be`) on a **Cisco SPA112** for
**Belgium**: Line 1 proxy/registration settings (outbound proxy
`sip.ovh.be:5962`, Register Expires 1800, Auth ID and SIP URI = phone number),
codecs G729a/G711u, DTMF Auto, the Belgian Dial Plan covering emergency numbers
112/100/101, Belgian mobile numbers 045x–049x and fixed lines 01–09, Belgian
call progress tones at **425 Hz** (continuous dial tone, busy 0.5/0.5 s,
congestion 0.167/0.167 s, ringback 1/3 s), ring cadence `60(1/3)`, FXS impedance
`270+750||150nF`, time zone Brussels/Paris, and troubleshooting notes
(registration failure, firmware 1.4.1 SR5, CVE-2023-20126, SIP URI required).

## Nederlandse samenvatting (Cisco SPA112 + OVH België)

Configuratie van een **OVH SIP-lijn** (`sip.ovh.be`) op een **Cisco SPA112**
voor **België**: proxy en registratie (outbound proxy `sip.ovh.be:5962`,
Register Expires 1800, Auth ID en SIP URI = telefoonnummer), codecs G729a/G711u,
DTMF Auto, een **Belgisch dial plan** (noodnummers 112/100/101, mobiele nummers
045x–049x, vaste nummers 01–09), Belgische **kiestoon 425 Hz** (continue
kiestoon, bezettoon 0,5/0,5 s, congestie 0,167/0,167 s, terugbeltoon 1/3 s),
belcadans `60(1/3)`, FXS-impedantie `270+750||150nF`, tijdzone Brussel/Parijs en
tips bij registratieproblemen (SIP URI verplicht, firmware 1.4.1 SR5,
CVE-2023-20126).
