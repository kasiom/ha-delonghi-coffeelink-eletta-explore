# Descaling: request, process and statistics

## English

The following observations come from one naturally requested, user-operated
descale cycle on an ECAM450.65.G (`DL-striker-cb`) on 24 December 2026. They
support the integration's behavior below, not a universal firmware specification.

| Reading | Before the cycle | During the cycle | After completion and statistics publication |
|---|---|---|---|
| Machine maintenance alarm | On | On | Off |
| Machine status | `ready` | `descaling` (including user-confirmed rinsing) | `ready` |
| d512 usage | 101% | 101% in published statistics | 0% |
| Completed descales | 3 | 3 in published statistics | 4 |
| Raw d580 service code | 0 | 1 in an intermediate statistics publication | 0 |
| Rounded d580 service ratio | 100% | 100% | 100% |

The machine became ready and its alarm cleared about 17.5 minutes before the
updated numerical statistics appeared. These are publication times, not proof
of when firmware internally changed a value. The final automatic refresh was
labelled `completed_unverified`; repeated entity reads and Recorder history
independently confirmed the new values. Do not equate that result with verified
request delivery. No manual post-cycle statistics request was issued.

### Behavior in 1.3.2

- **Descale alarm:** only the machine's stable maintenance bit 2. Neither a
  d512 threshold nor d580 can activate it. Missing alarm data is not off.
- **Remaining until descale:** `100 - d512 usage`. At 101% usage it shows -1%,
  meaning one percentage point past the reference. This does not establish the
  exact universal usage at which the machine first requests descaling.
- **Process:** use the machine's published `descaling` status. Opaque step codes
  are not a verified whole-cycle percentage; no guessed stage labels are added.
- **d580:** optional, default-disabled diagnostics. The observed 0 → 1 → 0
  service-code sequence is consistent with cycle activity in this test, but is
  not an established enum. In particular, 0 does not mean “no descale required”
  and 1 does not mean “descale requested”. It is not a generic service-mode flag.
- **d580 ratio and sources:** the unitless raw integers changed, while their
  rounded ratio stayed at 100% even after d512 reset. The ratio is not d512,
  current interval usage, litres or verified live progress. Its 100% display cap
  is removed, but integer rounding remains. Old capped history is not repaired.

Normal operation does not depend on d580. No extra polling or background
monitor is added for it; the four opt-in entities only expose values already
received through the normal integration updates. Existing enabled/disabled
choices and entity identities are preserved. The experiment is complete; the
unresolved protocol meanings do not justify inventing control behavior.

Reinserting the filter during the wizard did not increase its replacement count
(3 before and after). Published water-counter increments must not be interpreted
as a measurement of all water consumed by the descale/rinse procedure.

See [Statistics and upgrade precautions](STATISTICS.md), including the
database-inclusive backup needed for older filter-history conversions.

## Česky

Pozorování pochází z jednoho přirozeně vyžádaného odvápnění ECAM450.65.G
(`DL-striker-cb`) dne 24.12.2026. Cyklus obsluhoval uživatel. Nejde o univerzální
specifikaci všech modelů a firmwarů.

Před cyklem byl skutečný alarm zapnutý, d512 mělo 101 %, počet dokončených
odvápnění byl 3 a d580 kód byl 0. Během cyklu HA hlásil `descaling`; v průběžně
publikované statistice se d580 změnilo na 1. Po dokončení se alarm vypnul,
kávovar přešel do `ready` a pozdější statistika ukázala d512 = 0 %, počet 4
a d580 kód 0. Zaokrouhlený poměr d580 zůstal po celý pokus 100 %.

Číselné statistiky dorazily přibližně 17,5 minuty po vypnutí alarmu. Jde o čas
publikace, nikoli známý okamžik vnitřní změny kávovaru. Poslední automatická obnova
měla výsledek `completed_unverified`; nové hodnoty nezávisle potvrdily opakované
odečty a Recorder. Netvrdíme proto ověřené doručení požadavku. Po cyklu nebyla
vyvolána ruční obnova statistik.

Ve verzi 1.3.2 oddělujeme:

- **Alarm:** skutečný bit kávovaru, bez procentního prahu d512 nebo d580.
  Chybějící alarmová data se nevydávají za vypnutý alarm.
- **Do odvápnění zbývá:** `100 − d512`, nově i záporně. Při d512 = 101 % je
  výsledek −1 %, tedy překročení reference o jeden procentní bod. Přesný
  univerzální okamžik sepnutí alarmu tento pokus neurčuje.
- **Průběh:** publikovaný stav `descaling`, v tomto pokusu včetně vyplachování.
  Interní kódy kroků nepřevádíme na odhadnutá procenta celého cyklu.
- **d580:** volitelná, standardně vypnutá servisní diagnostika. Průběh kódu
  0 → 1 → 0 je slučitelný s aktivitou cyklu, ale nepotvrzuje univerzální enum
  ani obecný servisní režim. 0 neznamená „odvápnění není potřeba“ a 1 neznamená
  „požadavek na odvápnění“. Poměr není d512, litry ani potvrzený ukazatel průběhu.

Obě zdrojová čísla d580 zachováváme bez odhadovaných jednotek. Poměr není
zastropovaný, ale stále se zaokrouhluje na celé procento; starší zastropovanou
historii nelze zpětně dopočítat. Běžné funkce d580 nepotřebují. Nevytváříme pro něj
další dotazování ani nepřetržitý dohled; čtyři volitelné entity jen zpřístupňují
již přijaté hodnoty. ID i uživatelská aktivace/deaktivace zůstávají zachované.
Pokus je uzavřený, neznámé detaily nejsou důvodem k odhadovanému řízení.

Opětovné vložení filtru v průvodci nezvýšilo počet výměn (zůstal 3). Přírůstky
publikovaných vodních čítačů nepotvrzují celkovou spotřebu vody při odvápnění.
Podmínky aktualizace včetně zálohy databáze při starším přepočtu filtru popisují
[statistiky](STATISTICS.md#česky).
