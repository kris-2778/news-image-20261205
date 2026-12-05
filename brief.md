# Brief — Sum up 5 December's world news in one image (v2)

- Bounty: https://make.fun/bounty/news-image-20261205
- Prize: $100, 50 places (1st $20, 2nd $12, 3rd $6, 4–10th $2, 11–50th $1.20)
- Entries close: **Monday 7 December 2026, 08:00 Beijing** (2026-12-07T00:00:00Z)
- Results due: 2026-12-21. Max 50 submissions/day, 40 per account. Entry fee: none.
- Escrow: $100 USDC locked on Solana (verified live 2026-12-05).
- Repo: https://github.com/kris-2778/news-image-20261205 (public, created
  2026-12-06; `.makefun/owner.json` = {"wallet":
  "4Sa8BkVHSGxorCGD7giXvsPFcqDMhQMjaQFbDcmhwufQ"}; About + README badges set).

## The image (v4, verified 2026-12-06)

- `entry.png`: 1024×1024, 210,608 bytes (<1 MiB), md5
  `5704edc86df69bae471f60f3ec0a70cf`, deterministic (render.py run twice,
  byte-identical). `main.py` output byte-identical to entry.png (same md5).
- Design: exact competitor layout per Lazy's 02:03 English brief — dark
  charcoal masthead (#181A1F) with gold kicker 'THE WORLD IN ONE DAY' +
  Didone serif headline 'Saturday 5 December 2026' (no comma) + right stats
  block; crisp white ticker sub-bar; dark 'THE DAY IN NUMBERS' strip
  (6 numbers, auto-fit) + warm-grey UTC timeline row; 3 hero cards with
  full-bleed flat-vector scenes, circular crimson badges 1–3, crimson
  overlay banners, category line, serif headline, 2-line summary,
  red-labeled 'WHY IT MATTERS' line, sources + status pill; 10 secondary
  cards in two rows of 5 (same structure, smaller); lower split: light
  world map LEFT with numbered pins 1–13 (spread into two alternating
  rows) + region tally, dark charcoal #181A1F 'ALSO ON SATURDAY 5 DECEMBER'
  panel RIGHT with gold-numbered briefs 14–37 in white/light text, two
  columns + crimson '24 MORE' tag; footer with salmon
  'LEFT OUT, NOT 5 DEC' band + legend line (CONFIRMED / REPORTED / CLAIM /
  DATA). Content is 100% v2's 37 stories, numbers, timeline, pins, briefs
  and exclusion notes — only the visuals changed.
- **v4 refinements (Lazy's 02:13 brief, four fixes only, layout/typography/
  colors/illustrations/briefs/footer otherwise unchanged):** (1) Hero 1's
  CLAIM pill is now fully visible in the footer row next to
  'REUTERS · CENTCOM' — root cause found: the tunnel scene's arch ellipse
  in card 5 was drawn with its top above the scene (y − 0.30h), so its dark
  arc bled across the gap and over the pill; the arch is now clamped inside
  its scene as a dome. (2) Card 5's top border is clean — same arch fix:
  no dark arc above the illustration, the scene ends cleanly at the
  headline band. (3) Map pins re-spread (esp. 1, 2, 3, 10) into two
  alternating rows; measured min pin-centre distance 16.4 px (pin diameter
  12 px), all 13 numbers readable. (4) ALSO panel background changed from
  cream #ECEAE4 to deep charcoal #181A1F; header white, '24 MORE' badge
  crimson, item numbers gold, lead text white, sources light grey — all 24
  lines high-contrast and sharp. Wording, sources and order of briefs
  14–37 unchanged.
- All illustrations are program-drawn flat-vector scenes (Pillow), no photos.
- **Authorship note (kit check fix):** v1's kit `check` FAILED on
  thinking_reproduces (render.py/main.py had been copied in with `cp` from
  the Dec 4 folder). v2 and v3 render.py/main.py were each written FRESH in
  their own sessions with write/edit calls — the old files were deleted
  unread, and nothing was copied from the Dec 4 folder or from earlier
  versions. The v3 bundle + kit check passed (ok=true). v4 is targeted
  edits only (arch clamp, pin coordinates, ALSO colours) made with edit
  calls in the v4 session — the v3 session stays bundled alongside it, so
  the v3 lines keep their authorship. The v4 bundle + kit check must be
  run before submitting.
- Visually inspected at full size + zoomed crops (numbers strip, heroes,
  map, ALSO box, footer): fixed in a second pass — numbers strip '600,000+'
  no longer collides with '30' (auto-fit); Gulf map pins spread into two
  alternating rows (all 13 readable); F-16 silhouette lightened and
  enlarged; Kyiv buildings separated with varied shades and fewer windows.
  No overlapping or clipped text remains; all 24 ALSO lines show their
  source in full; footer lines complete.

## Rules compliance

- 37 stories, 13 drawn scenes, 8 regions (Middle East 8, Europe 7, Asia 6,
  Oceania 5, Global 5, Africa 4, Latin Am. 1, N. America 1).
- ≥2 international stories: all but a few. ≥1 with no political figure or
  war: Nauru HIV test (health), Chelsea 3–0 (sport), SFR buyout (business).
  ≥1 culture/tech/sport/economy: Bitcoin (economy/tech), WBBL final (sport),
  post-quantum crypto fears (tech), Korea–Mercosur (economy).
- No date other than 5 December appears in the title; masthead reads
  "SATURDAY, 5 DECEMBER 2026".
- CLAIM is never upgraded: hero 1 (who fired on the F-16), ALSO 16 (IRGC's
  tanker-explosion claim) and ALSO 20 (BLF's 50-soldiers claim) are phrased
  as claims from one side, unverified.

## Date discipline

Criterion is **first-reported date**, mirroring the Dec 4 edition. A story
that happened late Dec 4 but was first reported Dec 5 counts; a story first
reported Dec 4 does not, even if it appears on Dec 5 digests. Saturday
Dec 5, 2026: US markets were closed (no Dec 5 stock closes exist).

## Numbers strip (THE DAY IN NUMBERS)

148+ drones + missiles, Ukraine · 1.15M Gambian voters · −14% bitcoin
(Reuters intraday) · 600,000+ Russian troops killed, MI6 · 30 hostages,
Reko Diq · 4,000+ Gazans in flooded camps.

## Timeline (UTC, verified times only)

04:56 tanker hit off Fujairah · 05:49 M6.1 quake · 08:00 Gambia polls open
· 17:00 polls close · 19:00 Hasan execution due (1pm CT).

## The 37 stories

### Heroes (1–3)

1. **F-16 down near Hormuz — who fired it?** [CLAIM] — Reuters / CENTCOM.
   A US F-16 went down Fri Dec 4 near the Strait of Hormuz; the pilot was
   rescued by an uncrewed Saronic Corsair drone boat off Oman, in good
   condition (CENTCOM). Cause under investigation; Trump: "Nobody knows
   exactly what happened… he's in great shape." A US official told CBS/WaPo
   it was likely shot down by an Iranian surface-to-air missile. Sat Dec 5
   twist: Iran's Khatam al-Anbiya HQ said it was US friendly fire — another
   US F-16's missile, operational error/misidentification by CENTCOM;
   semi-official Mehr WITHDREW its earlier claim that Iranian air defences
   downed it (Reuters, Dec 5). The Dec 5 story is the clash of claims, not
   a confirmed shoot-down — badge CLAIM for the shoot-down claims, CONFIRMED
   only for crash + rescue.
2. **Kyiv hit again as EU alleges war crimes** [CONFIRMED] — AP / Ukrinform.
   Russian attack began Fri evening: 123 drones + 25 missiles (Zelenskyy);
   at least 4 killed across Ukraine, 2 killed and 17 wounded in Kyiv (Kyiv
   police via Ukrinform; AP/Euronews). EU top diplomat Kaja Kallas said Sat
   Dec 5 the recent strikes on civilian targets were "indiscriminate and
   deliberate" and could amount to war crimes; EU statement also notes
   damaged diplomatic premises (embassies of Austria, Brazil, Germany,
   Netherlands; Danish/British ambassador residences; Austrian honorary
   consulate in Dnipro). Note: the Oasis mall strike (4 killed) was
   Thursday Dec 3, not Dec 5 — not in this edition.
3. **Militants storm Reko Diq mine, seize hostages** [CONFIRMED] — AP / AFP.
   Separatist militants attacked the Reko Diq copper-gold mine camp (Barrick,
   Canadian-run) in Balochistan, Sat Dec 5: 5 killed (4 civilians + 1
   security force member), ~30 hostages incl. at least 2 Australians,
   ~950 rescued, operation ongoing to free ~two dozen remaining hostages;
   BLF claimed responsibility. Provincial chief Sarfraz Bugti's figures via
   AP/AFP. BLF's claim of 50 soldiers killed is UNVERIFIED (ALSO 20, CLAIM).

### Secondary (4–13)

4. **MI6: 600,000+ Russian troops killed** [CONFIRMED] — CNN / AP / The Times.
   MI6 chief Blaise Metreweli, speaking at the Doha Forum Sat Dec 5: more
   than 600,000 Russian troops killed, over 1.6m casualties, ~50,000 a
   month. UK estimate — cannot be independently confirmed; badge CONFIRMED
   covers the reporting of the statement by 2+ outlets, not the figure.
5. **Tunnel fire kills 26 in Fujian** [CONFIRMED] — CCTV / Reuters.
   Semi-trailer truck caught fire ~11:50pm Fri Dec 4 in Jikeng Tunnel,
   Shenyang-Haikou Expressway, Fujian; 26 killed (22 at scene, 4 later in
   hospital), most on a bus behind the truck (~40 aboard), driver detained;
   reported Sat Dec 5 by CCTV/Reuters/AFP. Deadliest road tunnel fire in
   years (AFP).
6. **Projectile hits Indian tanker off Fujairah** [CONFIRMED] — UKMTO / Reuters.
   Unidentified projectile struck a tanker 18nm east of Fujairah, fire
   extinguished, crew safe (UKMTO Warning 231-26, 04:56 UTC Sat Dec 5;
   Reuters Dec 5); Indian-flagged crude tanker MT Desh Viraat, 33 Indian
   crew, all safe (Indian minister Sarbananda Sonowal).
7. **Gambia votes with marbles for president** [CONFIRMED] — AFP / Reuters.
   Gambians voting Sat Dec 5; incumbent Adama Barrow seeks a third term,
   7 candidates (9 cleared, 2 withdrew), 1,146,474 registered voters,
   distinctive marble-in-drum voting, polls 08:00–17:00, 1,773 polling
   stations, results expected Sun Dec 6; economy/jobs/power blackouts
   central issues.
8. **Bitcoin slides ~14% to near 3-year low** [REPORTED] — Reuters.
   Reuters intraday Sat: down ~13.8% to $41,399.77 at 8:05am ET; near
   3-year low; post-quantum crypto fears weighing. (Horizon's 24h close
   $45,194, −12.18%, is a different time basis — not used; the image uses
   the Reuters intraday figure consistently.)
9. **Gaza storms flood 12 tent camps, 4,000+ people** [CONFIRMED] —
   Al Jazeera / Anadolu, published Dec 5. 12 camps flooded overnight, tens
   of thousands of tents damaged; WHO warns meningitis (570 cases since
   mid-Oct, 4× last year). (A separate Dec 3 figure — 67 sites / 4,902
   families — is a different, earlier count; not used.)
10. **Dozens killed in Plateau village raids** [REPORTED] — Reuters, Dec 5
    (ABUJA). At least 30 killed, 1,000+ houses burnt, Barkin Ladi; attacks
    Thu night–Fri 4pm; Berom Youth Moulders Association figures; state govt
    confirmed the attack but gave no toll. ("Police confirm 5" from the
    competitor image was NOT verified — not used. OperaNews' 62 figure is a
    single weaker source — not used.)
11. **SpiceJet grounds every scheduled flight** [CONFIRMED] — PTI / Xinhua /
    TradingView. Announced Dec 4, suspension Dec 5–10, resume Dec 11,
    6 aircraft, DGCA cut schedule 66→20 daily flights, charters continue.
12. **Courts clear Hasan firing-squad execution** [CONFIRMED] — CNN / AP.
    Execution of Fort Hood shooter Nidal Hasan set for Sat Dec 5, 1pm CT;
    Supreme Court declined to halt it Fri Dec 4; district court denied
    last-ditch plea early Sat Dec 5 (CNN Dec 5); first military execution
    since 1961, first firing squad since WWII; Hasan killed 13 (12 soldiers
    + 1 civilian) and wounded 31–32 at Fort Hood Nov 5, 2009.
13. **Sixers win WBBL final off the last over** [CONFIRMED] —
    cricket.com.au / ESPNcricinfo / AAP, Dec 5, North Sydney Oval. Sixers
    124/9 beat Scorchers 123/9 by 1 wicket, 1 ball remaining; Gardner 40 +
    3 wickets; third WBBL title.

### ALSO (14–37)

14. UAE — Second tanker hit off Dibba, crew unknown (UKMTO delayed report
    Dec 5; hit Dec 4 20:06 UTC, 15nm east of Dibba).
15. UAE — Fourth tanker incident reported off Fujairah (UKMTO Warning
    233-26, ~12:13 UTC Dec 5; tanker at anchor 10nm east of Fujairah,
    condition unknown).
16. Hormuz — IRGC: tanker exploded as US hit mine drone (IRGC claim only,
    unverified).
17. Russia — Kremlin wants EU to clarify Ukraine talks stance (Reuters,
    Dec 5; joint EU/E5/NATO/Ukraine statement issued Fri evening called for
    talks to begin ASAP; followed virtual meeting with Witkoff, Kushner,
    Gen. Grynkewich).
18. Sudan — Burhan threatens four neighbours over RSF aid (Sudan Times, Sat
    Dec 5, Omdurman ceremony; $5m pledged to wounded fighters' fund).
19. Sudan — RSF seizes two areas in South Kordofan (Sudan Times, updated
    Dec 5).
20. Pakistan — BLF claims 50 soldiers killed at Reko Diq (BLF claim only,
    unverified).
21. Karachi — First winter rain, 2 killed (Dawn, Sat Dec 5; mother + son
    Shabana Majeed 52, Fahad 20, killed in motorcycle accident at Punjab
    Chowrangi underpass ~9:30am).
22. M6.1 quake, southern East Pacific Rise (USGS, 05:49 UTC Dec 5, depth
    10 km, no tsunami, green alert, no damage).
23. F1 — Norris fastest in final practice, Abu Dhabi (Reuters / Formula1.com
    / FIA, Sat Dec 5, Yas Marina; Norris 1:24.902, +0.160 over Russell,
    Piastri 3rd).
24. Tech — Post-quantum crypto fears rattle markets (Courrier International,
    Dec 5: announcements from AI companies and security agencies raise
    computer-security concerns; Bitcoin near 3-year low).
25. Crypto — Solana slides 14.5% in 24h rout (Market data, Dec 5:
    Solana $58.03 −14.50%, Ethereum $1,415.36 −9.26%).
26. Oil — Brent falls to $91.63 as Gulf tensions rise (Market data, Dec 5).
27. Papua — 1,900 police rush to Papua (Indonesian police). Toll still 62
    in Papua (64 incl. 2 in Kendari), 69 injured, 11,111 displaced, 39 in
    Wamena (police, Fri Dec 4 presser); 1,900 police reinforcements deployed
    since Dec 2, last groups due to arrive Sat Dec 5. Dec 5 development of
    a Dec 4 story — a follow-up, not a new toll.
28. Oceania — French Polynesia internet traffic at 36% after outage
    (Cloudflare Radar, last 48h, Dec 5).
29. Vatican — Pope Leo thanks artists at Concert with the Poor (Vatican
    News, Sat Dec 5 morning; concert 5:30pm Rome time, Jennifer Hudson
    headliner).
30. Vatican — Pope Leo to visit Sant'Eligio parish on Sunday (Vatican News,
    announced Dec 5; his third Advent visit to a Roman parish).
31. Venezuela — González, Machado due at Guanare pilgrimage (AP, Dec 4
    report of the scheduled Sat Dec 5 event; González returned from exile
    Thu Dec 3).
32. England — Arsenal stay top as Chelsea climb to sixth (NBC Sports, Dec 5
    table: Arsenal 30 pts, Man City 26, Liverpool 3rd).
33. England — Chelsea thrash 10-man Liverpool 3–0 (NBC Sports, Sat Dec 5,
    Stamford Bridge; Moisés Caicedo 17', Emmanuel Emegha 82', Estêvão 87';
    Liverpool's Bradley Barcola sent off, yellows 52', 60').
34. Nauru — Nauru orders HIV tests for Fiji travellers (ABC / AFP).
    Travellers via Fiji to Nauru must present an HIV test result within 3
    months or test within 48h of arrival; ages 13+; order effective Dec 1,
    2026; Secretary for Public Health Berilyn Jeremiah; Fiji declared HIV a
    national emergency Sept 2026.
35. Health — WHO: mandatory HIV tests for travel "not effective" (WHO
    statement published Dec 5: mandatory HIV testing linked to travel does
    not provide an effective public health solution).
36. France — SFR buyout signing blocked by union talks (La Tribune).
    Consortium Bouygues Telecom, Free and Orange to sign Sunday with Altice
    the final legal documentation for the SFR buyout (€20.35bn carve-up);
    social component blocking, date never guaranteed (La Tribune via
    Horizon, Dec 5).
37. Korea, Mercosur revive free-trade talks (Yonhap). Seoul trade ministry
    announced Sat Dec 5; Mercosur leaders agreed at 69th summit in
    Montevideo, Uruguay, Dec 4; talks launched 2018, stalled since 2021;
    bloc = Brazil, Argentina, Paraguay, Uruguay, Bolivia + associates;
    combined GDP ~$3.6tn.

## Excluded (in the image's LEFT OUT line)

- The Gambia result is expected on 6 Dec, so it is not in this edition.
- The Senegal–Mauritania boat sinking (224 dead) happened on 1 Dec.
- Lagarde's WEF election, the Waltz press-secretary pick, the Sharif
  Iran–US talks offer, the OECD Argentina forecast cut and the Shiyan-33
  report were all first reported on 4 Dec.
- Canary Islands arrivals: first reported Friday Dec 4 (633 arrivals that
  day per COPE/EFE); the competitor image's "365" figure was unverified —
  excluded by date discipline.
- Geneva chess: Game 9 played Dec 4 (Sindarov leads 5.5–3.5); Dec 5 was a
  rest day — no new Dec 5 development.
- Also verified and excluded: the Ashes 2nd Test (reports conflict — one
  says 2nd Test at the Gabba, another says 3rd Test in Adelaide, both
  claimed as day two on Dec 5; not used); France's 2027 budget Senate item
  (underlying reporting Dec 1–2); France industrial output (INSEE, Dec 4);
  the Nvidia Huang transcript (released Fri Dec 4 evening); S&P 500 /
  Nasdaq moves (Friday Dec 4 close — markets closed Saturday); Delhi air
  quality (Dec 4); the yen (Dec 4 close); Pope Leo's patriarch removal
  (Vatican note published Dec 4); González's return (Dec 3).

## Facts that could not be fully verified

- Kyiv wounded: 17 (Kyiv police via Ukrinform, overnight wave) vs 11
  (Le Monde, Friday evening wave). Image uses 17, the overnight figure
  from Kyiv police; the two waves may explain the difference.
- Bitcoin: two figures exist (Reuters intraday ~13.8% to $41,399.77 at
  8:05am ET; Horizon 24h close −12.18% to $45,194). Image uses the Reuters
  intraday figure consistently ("~14%", chip "−14%").
- Reko Diq hostages: "~30" (AP/AFP: "about 30", "some two dozen
  remaining"); image says "about 30 hostages".
- Gambia registered voters: 1,146,474 (some sources round to ~1.1m /
  1.15m); image says "1.15M".
- ALSO 31 (González/Machado pilgrimage): scheduled for Sat Dec 5, reported
  Dec 4 by AP; outcome not yet verified at build time — phrased "due at",
  not as happened.
- ALSO 28 (French Polynesia): Cloudflare Radar outage listing, last 48h;
  the outage's cause was not verified.
- MI6 600,000+ figure: a UK government estimate, cannot be independently
  confirmed; the image reports the statement (2+ outlets), not the figure
  as established fact.
- Nigeria Plateau toll: "at least 30 killed" per Reuters (Berom Youth
  Moulders Association); state government confirmed the attack but gave no
  toll. The competitor image's "Police confirm 5" was not verified.
- Karachi rain deaths: Dawn reports 2 killed (mother + son, motorcycle
  accident); one social post claimed 3 killed by electrocution/wall
  collapse — conflicting, not used.
- Gaza flood figure: 4,000+ people in 12 flooded camps (Al Jazeera/Anadolu,
  Dec 5); a separate Dec 3 count (67 sites / 4,902 families) is different
  and earlier — not used.

## Submission (per TEMPLATE.md §5 — Dec 4 playbook)

1. Upload the new v4 files to the existing repo `news-image-20261205`
   (new commit on top of 807a42af 'v3: print-grade redesign'; README/About
   already set, no change needed unless the README changes).
2. Build a NEW transcript bundle for the Dec 5 kit (usage rows only with
   Lazy's approval — already given 01:19 CST for this edition; redact phone
   + name; exclude background self-improvement sessions; `--provider ipnext
   --effort default --mcp none`), run kit `check` — must be ok=true,
   0 failed — before submitting. (v1 failed thinking_reproduces; the fresh
   v3 rewrite is the fix; v4's targeted edits keep it.)
3. Submit via the web UI on Lazy's Windows Chrome (cloud browser has no
   wallet). Fill repo link + full 40-char commit sha + title +
   transcripts.tar.gz; three checks green, then "Sign and submit".
4. Signature in the PC Phantom extension (wallet 4Sa8…wufQ, no fee). If no
   request shows, open the extension popup; re-trigger from the popup if
   needed. If a form sticks on "uploading", discard it and start a fresh
   form (the stuck one makes no submission).
5. Save the claim code immediately — it is only visible to Lazy when
   logged in. Provisional score appears after judging starts; final
   results 2026-12-21 (provisional scores are re-judged after the deadline).
