# What happened to others, how we test, and what the law asks

> Camera AI lasted where it checked a process and people fixed the problem. It was dropped where it miscounted, slowed staff or scored individuals. We may run a silent test, but the signs, the staff notice and the written privacy check come before the first photo is taken, not after.

**Checked:** 23 December 2026. This is information, not legal advice.

## In short

- **Scoring people goes wrong.** Burger King switched off its AI friendliness scoring "for further improvements" after workers said low scores cost them shifts ([Capital & Main, 24 Nov 2026](https://timesofsandiego.com/tech/2026/11/24/fast-food-workers-face-growing-ai-surveillance/)).
- **Bad counts kill trust.** Starbucks dropped AI stock counting after nine months. Staff said it miscounted and made more work ([Fortune, 28 May 2026](https://fortune.com/2026/05/28/starbucks-quietly-retired-ai-inventory-agent-barista-complaints-hallucinations/)).
- **Hairnet checks run at scale, but false alarms never vanish.** India's railway caterer has 2,394 cameras in over 800 kitchens and about 350 alerts a day. Officials say about 10% may be false ([Pune Pulse](https://mypunepulse.com/great-news-for-railway-travellers-irctc-deploys-2400-ai-cameras-to-monitor-train-food-quality-across-india/)). No independent check was found.
- **A good hairnet AI can still be mostly wrong when it alerts.** If 2 in 100 heads are bare and the AI wrongly flags 5 in 100 covered heads, only about 1 alert in 4 is real. False alarms are the number to test hardest.
- **Ten tests prove little.** 9 right out of 10 means "somewhere between 60% and 98%". 90 out of 100 means 83% to 94%.
- **An ordinary "CCTV for safety" sign does not cover this.** The Act frees crime prevention from the notice rule (section 45(2)(a)), but not plating or service checks. Our notice must be in Malay and English (section 7(3)) and say that photos go abroad ([Act 709, 2026 reprint](https://www.pdp.gov.my/wp-content/uploads/2026/10/Akta-709-cetakan-semula-2026-BI.pdf); [transfer guideline, para 4.3](https://www.pdp.gov.my/ppdpv1/wp-content/uploads/2025/08/GP_CBPDT_EN.pdf)).
- **The regulator uses our kind of case as an example.** Its April 2026 guideline says a company that starts using AI to score staff, as the main basis for reward or discipline, must first do a written impact assessment ([DPIA guideline, para 7.6(c)](https://www.pdp.gov.my/wp-content/uploads/2026/04/Data-Protection-Impact-Assessment-Guideline-DPIA.pdf)).
- **Malaysia has no AI law yet.** The bill was finished but not tabled at the last report we found, from late October. The target is early 2027 ([Law360](https://www.law360.com/mlex/data-privacy-security/articles/2544364/malaysia-targets-early-2027-for-introduction-of-ai-governance-bill), snippet only).

## What this means for our project

**Do:**
- Put up the door sign, give the staff notice and finish the short impact assessment **before** the silent test. "Silent" means nobody gets alerts. It never means secret.
- Report by shift and by process ("3 bare heads at lunch"), never by person.
- Cut plate photos so that no person is in them. Blur guests' faces before any photo leaves the box.
- Give each feature its own test, pass mark and stop rule, from the table below.
- Use a company API account under commercial terms for the photos.
- Get one written approval from top management for sending photos to a cloud service, and keep a log. The regulator's 2015 standard requires both.

**Do not:**
- Do not send hairnet alerts to a phone until at least 7 in 10 test alerts were real.
- Do not use a camera flag alone for a warning letter, pay or shifts.
- Do not ask the AI about age, gender, race, religion or mood.
- Do not call a feature "95% accurate" without the number of cases behind it.

**Decide later:**
- Whether a data protection officer is legally required. The rule on "regular and systematic monitoring" is unclear for us. Naming an existing employee is the safe answer.
- Whether hairnet photos go to Claude at all. The silent test decides: if the box alone does well enough, nothing needs to leave.

## Real cases

| Case | What it did | What happened | Who says so |
|---|---|---|---|
| Starbucks, North America, 2025 to 2026 | Tablet camera counted milk and syrup | **Stopped** after nine months. "It started off not particularly accurate and got less accurate over time," a shift supervisor said. The company says it wanted one single counting method | [Fortune](https://fortune.com/2026/05/28/starbucks-quietly-retired-ai-inventory-agent-barista-complaints-hallucinations/) |
| Burger King, USA, 2026 | Scored each drive-through talk (sound, not camera) | **Scoring features switched off**, date not given. A worker described a 70% target and lost shifts. The company says they were for coaching | [Capital & Main](https://timesofsandiego.com/tech/2026/11/24/fast-food-workers-face-growing-ai-surveillance/) |
| Outback Steakhouse, one US outlet, 2019 | Existing cameras: table visits, food wait, lobby crowd | **Cancelled in the launch month** after customers complained online about privacy and staff stress | [CMP](https://www.customermanagementpractice.com/channels/outback-steakhouse-nixes-employee-surveillance-program-following-customer-backlash/) |
| Domino's, Australia, 2019 | Camera compares each pizza with the order | Still in use when reported. Customer-rated quality up "more than 15 per cent" (company claim). Version one could not tell crust types apart. Called a "surveillance tool" once it fed bonus scorecards | [iTnews](https://www.itnews.com.au/news/dominos-turns-pizza-checker-ai-into-workplace-surveillance-tool-532153) |
| Dodo Pizza, Russia, 2018 | Dough score from customers' photos | ROC-AUC 0.83 on held-back photos (1.0 is perfect, 0.5 is guessing), using about 14,000 usable photos. Many misses came from the wrong viewing angle | [The developer](https://hackernoon.com/your-pizza-is-good-how-to-teach-ai-to-evaluate-food-quality-d835a8c12e86) |
| Indian railway kitchens, 2026 | Hairnets, gloves, mopping, pests | Running and growing. The kitchen manager gets a message first and unsolved cases go up | [Pune Pulse](https://mypunepulse.com/great-news-for-railway-travellers-irctc-deploys-2400-ai-cameras-to-monitor-train-food-quality-across-india/), [Curly Tales](https://curlytales.com/irctc-uses-ai-system-to-ensure-food-quality-on-trains-can-detect-hygiene-lapses-including-hair/) |
| Zhejiang, China, 2025 to 2026 | AI score for delivery kitchens | Kitchens scoring under 60 fell from nearly 29% to under 4% in a year (the authority's figure, no comparison group). A quilt over a fridge was read as a bed | [People's Daily, 20 Nov 2026](https://paper.people.com.cn/rmrb/pc/content/202611/20/content_30192276.html) |
| Dubai, 2026 | Masks, uniforms and other rules, seven types | Live in 10 restaurants, all from 2027. An inspector looks only after about three repeats a day. No results published | [Gulf News](https://gulfnews.com/business/gitex-2026-dubai-restaurant-kitchens-to-go-under-ai-watch-from-2027-1.500776543) |
| Grab, Malaysia and Thailand, 2026 | A local box reads existing CCTV: queue, opening, cleanliness | Pilot, including a Malaysian supermarket. No accuracy or results published | [Grab, 8 Apr 2026](https://www.grab.com/sg/inside-grab/stories/grabx-virtual-store-manager-turns-cctv-into-business-insights) |

We found no small independent restaurant, and no Malaysian restaurant, with published results.

### Lessons that change what we do

1. **Check the process, not the person.** A study of one restaurant chain found that live AI feedback on misconduct lowered revenue and customer ratings. Feedback on individuals ("wrong uniform") made it worse. Feedback on the process ("nobody at the till") softened it ([Zheng and others, 2025](https://papers.ssrn.com/abstract=5257644); abstract seen through search only, effect sizes not seen). **So:** queue and table alerts come first, hairnets are reported per shift.
2. **It must not add work.** Starbucks staff had to rearrange storage. **So:** if staff must turn, wait or pose for a camera, the design is wrong.
3. **The fix goes first to the person who can fix it.** India and Dubai alert the kitchen, then go higher only for repeats. **So:** the head on duty gets it first, and management sees weekly totals.
4. **Accuracy drifts.** One Starbucks user said it got worse with time. **So:** repeat a small hand check every month and after any camera is moved.
5. **Camera angle decides.** Dodo's misses and China's errors both came from the view. **So:** test one real picture per camera before building the feature.
6. **The second use is what upsets people.** Domino's checker became "surveillance" when it reached bonuses. **So:** write the forbidden uses into the staff notice, and any new use needs a new notice.
7. **Tell guests before the internet does.** Outback's pilot died from public reaction, not a technical fault. **So:** a clear door sign and one sentence staff can say.
8. **General AI models are weak at kitchen rules from CCTV.** In the FoodMonitor test (R. Xu and others, 2026, 477 clips) the best of 11 models found only 21% of violations by people, and a third of its reports were right ([arXiv 2605.24503](https://arxiv.org/pdf/2605.24503.pdf)). That test was harder than ours (27 rules, 60-second clips, the person must be located) and Claude was not in it. **So:** ask one yes/no question about one cropped head.

## How staff react, and what helps

- **No proof that watching raises performance.** A review of 94 samples and 23,461 workers found "no evidence" of better performance, and more stress whatever the type of monitoring. More open and less intrusive monitoring went with better attitudes ([Ravid and others, 2022](https://gwern.net/doc/sociology/technology/2022-ravid.pdf)).
- **People dislike an AI watcher more than a human one.** In one lab study 30.9% criticised AI watching and 6.6% criticised human watching. Those watched by AI also produced fewer ideas (6.1 against 8.4) ([Schlund and Zitek, 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC11332184/)).
- **Purpose helps.** In the same paper, AI monitoring meant to help people improve, not to judge them, met less resistance. That part was an imagined call-centre job, not a kitchen.
- **Malaysia:** the head of the peninsular labour department says staff "must be informed on how the monitoring will be performed, what data will be collected and how it's used", and advises a written policy ([The Star, 11 May 2026](https://www.thestar.com.my/tech/tech-news/2026/05/11/tools-for-accountability-balancing-surveillance-and-trust-in-the-workplace)).

**What we do with this:** a 15-minute talk before switch-on, with real sample pictures. Staff see the same weekly totals as managers. Anyone can say "this flag is wrong", and that is recorded as test data. The head on duty is told: "The camera is a reminder. Look first, then speak."

## The pilot plan

### Three stages

1. **Silent stage (2 weeks or more per feature).** The AI writes its answer to a log. No alert leaves the box and no manager uses the number. A person writes the true answer **without seeing the AI's answer**.
2. **Helper stage (2 weeks).** Alerts go only to the project lead, who marks each one real or false.
3. **Live stage.** Alerts go to the head on duty, with a monthly check. Falling below the pass mark sends the feature back to stage 1.

### How to read the ranges

A test is a sample. The range says where the true figure probably lies (95 times in 100, Wilson method).

| Right answers | Score | True figure is probably between |
|---|---|---|
| 9 of 10 | 90% | 60% and 98% |
| 18 of 20 | 90% | 70% and 97% |
| 27 of 30 | 90% | 74% and 97% |
| 45 of 50 | 90% | 79% and 96% |
| 90 of 100 | 90% | 83% and 94% |
| 270 of 300 | 90% | 86% and 93% |

- Going from 10 to 100 cases helps a lot. From 100 to 300 helps less.
- **Zero mistakes is not zero risk.** Rule of thumb: after 0 mistakes in N cases, the true rate can still be up to about 3 divided by N. So 0 in 60 can still be 5%.
- **Ten photos of one person in one minute count as one case.** Spread cases over days, shifts, people and light.

### Example 1: walk-ins

Count 10 half-hours by hand: quiet and busy, day and evening, weekday and weekend. That is **5 hours**. Aim for at least 200 people in total. Camera maker Axis also advises counting to 200 people in, then 200 out, and warns that hand counts are "far from 100% accurate" in crowds ([Axis guide](https://whitepapers.axis.com/download/wp_counting_solutions_t10157830_2507.pdf)). For busy half-hours, count from the recording.

Invented numbers:

| Half-hour | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | Total |
|---|---|---|---|---|---|---|---|---|---|---|---|
| By hand | 22 | 31 | 18 | 40 | 27 | 35 | 12 | 44 | 29 | 33 | 291 |
| Box | 21 | 29 | 19 | 36 | 26 | 33 | 12 | 39 | 28 | 32 | 275 |

The box found 275 of 291, so 94.5%. Because the ten half-hours differ, the range is about **91% to 98%**. The two worst are the busiest (4 and 8): the box loses people when they enter together. Always look at the busy hours alone, because a good total can hide misses that cancel false counts.

### Example 2: hairnets, where false alarms decide

Suppose 1,000 heads are checked and 20 are really bare. The AI catches 90% of those.

| Wrongly flags | Real alerts | False alerts | Share of alerts that are real |
|---|---|---|---|
| 5 in 100 covered heads | 18 | 49 | **27%** |
| 1 in 100 covered heads | 18 | 10 | **65%** |

The same AI feels useless or useful depending only on false alarms. So test two piles:

- **300 photos of properly covered heads.** 3 false alarms or fewer means the true rate is probably under 3% (3 of 300 gives 0.3% to 2.9%).
- **60 photos of bare or badly covered heads.** Real ones are rare, so ask volunteers to pose, away from food and outside service. 54 of 60 caught gives 80% to 95%.
- Include scarves, caps, dark hair, black nets, bent heads and backs of heads. A scarf or cap that covers the hair is **covered**.
- Send an alert only if two photos at least 60 seconds apart agree. That removes one-off mistakes, not steady ones.

### Example 3: plates

This shows the smallest useful test. The real plan is bigger and stricter: see "First real test" in [05-plating-check.md](05-plating-check.md).

- Collect **100 real plates**, at least 10 of each of the most-sold dishes. The kitchen lead marks each checklist item before seeing the AI's answer.
- Have a second person mark 30 of them. If two people agree on only 80%, the AI cannot be held to 95%. Fix the checklist first.
- Real faults are rare too. Prepare **50 plates with one known fault** (missing item, wrong side, sauce on the rim).
- 90 of 100 good plates passed gives 83% to 94%. 40 of 50 faults caught gives 67% to 89%. That is only enough to start the silent weeks: at 300 plates a day, 10 wrong flags in 100 would still be about 30 a day.
- Count plates the box never photographed as a separate number. See [05-plating-check.md](05-plating-check.md) and [10-our-own-tests.md](10-our-own-tests.md).

### Pass marks and stop rules

These are our proposals, not an outside standard.

| Feature | Test size and work | Go live when | Stop or redesign when |
|---|---|---|---|
| Walk-ins | 10 half-hours, 200+ people, 5 h | Total within 10% and no busy half-hour more than 20% off | Still over 15% off after one camera or line change |
| Staff on duty | 100 spot checks over 10 shifts, 2 h | Exact number in 85 of 100 (77% to 91%), within one person in 95 | Often counts guests as staff |
| Ticket window wait | 60 guests timed, 3 h | 48 of 60 within 1 minute (68% to 88%) | Cannot separate the queue from people passing by |
| Queue alarm | The first 30 alarms, plus 5 h watched for misses | 24 of 30 real (63% to 91%) and no long queue missed | Under 70% real for two weeks |
| Table wait | 60 tables, 4 to 6 h | 48 of 60 within 2 minutes | Food landing is often not seen, or staff must act for the camera |
| Hairnet | 300 covered + 60 bare | 3 or fewer false of 300, and 48+ of 60 caught | Under 70% real alerts, or staff feel targeted |
| Plating | 200 good + 60 faulty photos, then two silent weeks ([full test in file 05](05-plating-check.md)) | Photo test: at most 4 of 200 wrongly flagged and 48+ of 60 found. Silent weeks: 1% or fewer good plates flagged | Over 3% of good plates flagged. Plates under 200 pixels wide give guesses, or two people cannot agree |
| Closing check | 20 staged faults + 14 normal nights | 19 of 20 found (76% to 99%), at most 1 false in 14 nights | It misses anything about gas, doors or fridges. It never replaces a person's safety check |

**When people stop listening.** In a lab study with 138 students and alarms that were true 25%, 50% or 75% of the time, about 90% of people answered only about as often as the alarms were true ([Bliss and others, 1995](https://stars.library.ucf.edu/scopus1990/1980)). A later review is quoted as putting the break-even near 70% correct ([Wickens and Dixon, 2007](https://doi.org/10.1518/001872007779598082), read second-hand only). Neither was in a restaurant. We therefore ask for 7 real alerts in 10 and suggest at most about 3 phone alerts per shift. The rest go into the daily report.

### What to log (for the builder)

```
test_case: id, feature, camera, time, photo_path, ai_answer, ai_reason,
           model, prompt_version, human_answer, human_role, seen_ai_first(bool)
usable    = cases where seen_ai_first is false
per_group = one case per person or table per 10 minutes
report    = right, total, wilson_low, wilson_high, NOT_CHECKED count

wilson(k,n): p=k/n; z=1.96; d=1+z*z/n
  mid=(p+z*z/(2n))/d ; half=z*sqrt(p(1-p)/n + z*z/(4n*n))/d
  -> mid-half, mid+half
```

- Changing the model, prompt, camera angle or zone resets that feature's test. Keep the photos so they can be run again, then delete them on a set date.
- Tune on one set of photos and test on another. Never quote the tuning score.
- Record the role, not the name, of the human checker and of anyone in a photo.

## The law in Malaysia, December 2026

The regulator is the Personal Data Protection Department (JPDP). Its texts win over law-firm summaries. Amendment Act A1727 came into force in three steps. The reprint lists them: 1 January 2025 (sections 7, 11, 13, 14), 1 April 2025 (sections 2, 3, 4, 5, 8, 10, 12) and 1 June 2025 (sections 6, 9).

### A. In force: the Act, regulations, standard and circulars

| Rule | Words that matter | In force | What it means for us |
|---|---|---|---|
| Act s.4, personal data | Information about a person "identified or identifiable from that information or from that and other information" held by us, "in respect of commercial transactions" | 15 Nov 2013 | A photo of a guest or worker counts. A plate alone, or "42 people came in", does not (our reading) |
| s.4, biometric data | "any personal data resulting from technical processing relating to the physical, physiological or behavioural characteristics of a person". It is listed as **sensitive** | 1 Apr 2025 | Very wide. Face recognition is clearly in. No official text says whether a simple person count is |
| s.6(1) and (3) | No processing "unless the data subject has given his consent", with exceptions in 6(2). Data must be "adequate but not excessive" | 2013 | Written staff consent is the safest base. Take fewer and smaller photos |
| s.7(1) to (3) | "shall by written notice inform", "in the national and English languages" | 2013 | Full two-language notice with the points listed below |
| s.8 | No disclosure for another purpose, or to a class of third party not named in the notice | 2013 | Photos do not go into general chat groups |
| s.9 | "practical steps to protect the personal data from any loss, misuse ... unauthorized or accidental access" | 2013, processors since 1 Apr 2025 | Lock the box, encrypt the drive, one login per person |
| s.10 | "shall not be kept longer than is necessary", and must be destroyed after | 2013 | Automatic deletion with a log |
| s.12A | "shall appoint one or more data protection officers" | 1 Jun 2025 | See "Do we need an officer?" |
| s.12B | Tell the Commissioner "as soon as practicable". Tell the people if "significant harm" is likely. Fine up to RM250,000 or 2 years, or both | 1 Jun 2025 | See "If photos leak" |
| s.38, s.42 | Consent can be withdrawn in writing, and we must stop. A person can object to processing that causes "substantial damage or substantial distress", and we answer within 21 days | 2013 | Have a named contact and a way to leave someone out |
| s.40 | Sensitive data needs "explicit consent" or a listed exception. Fine up to RM200,000 or 2 years, or both | 2013, biometric since 1 Apr 2025 | Never process faces, health or religion |
| s.45(2)(a) | Crime prevention or detection is free from the consent, notice, disclosure and access rules | 2013 | Covers security CCTV. **Does not cover plating, service or hairnets** |
| s.45(2)(c) | Statistics are free from the same rules if the data is "not processed for any other purpose" and results do not identify anyone | 2013 | Helps walk-in counts. Lost if the same photo is used to correct a worker. Security and deletion rules still apply |
| s.129(2), (3), (5) | Transfer abroad needs similar law, equal protection, consent, or "all reasonable precautions and ... all due diligence". Fine up to RM300,000 or 2 years, or both | Current form 1 Apr 2025 | Applies to photos sent to Claude and to cloud storage abroad |
| s.5(2) | Breaking the principles: up to **RM1,000,000** or **3 years**, or both | Current amount 1 Apr 2025 | The regulator's 2022 notice guide still prints RM300,000 and 2 years. The Act wins |
| s.133 | Directors and managers can be charged too | 2013 | It is management's decision, not the intern's |
| [Regulations 2013](https://www.pdp.gov.my/wp-content/uploads/2024/06/PERATURAN-PERLINDUGAN-DATA-PERIBADI-2013.pdf), reg. 3 to 6, 12 | Consent must be recorded. **Under 18: a parent or guardian consents.** The notice gives position, phone and email. Keep a disclosure list and a security policy. Fine up to RM250,000 or 2 years, or both, for reg. 3(1), 6, 7, 8 | 15 Nov 2013 | Check staff ages. Do not photograph children on purpose |
| [Standard 2015](https://www.pdp.gov.my/wp-content/uploads/2024/07/LatestStandard.pdf), items 4.1(9), (10), (14) | Cloud transfer "is not permitted unless with written consent by an officer authorized by the top management". Record each transfer. Bind third parties by contract | 23 Dec 2015 | One signed approval naming Claude and the storage service, plus an automatic upload log |
| [Circular 1/2025](https://www.pdp.gov.my/wp-content/uploads/2025/02/Pekeliling-DPO.pdf), officers | Needed above 20,000 people, above 10,000 people's sensitive data, or for "pemantauan berkala dan sistematik" (regular and systematic monitoring). Register within 21 days | 1 Jun 2025 | Next section |
| [Circular 2/2025](https://www.pdp.gov.my/wp-content/uploads/2025/02/Pekeliling-DBN.pdf), breaches | 72 hours. Keep breach records at least 2 years | 1 Jun 2025 | Breach plan |
| [Circular 1/2026](https://www.pdp.gov.my/wp-content/uploads/2026/06/Pekeliling-Pesuruhjaya-Bil.1-2026.pdf), registration | Only classes in the 2013 and 2016 orders must register. RM300 a year for a Sdn Bhd | 1 Jun 2026 | Restaurants are not named. Class 9(b) covers companies in "retail dealing and wholesale dealing" under another Act. Ask JPDP whether that includes us |

**The section 7 notice must state:** what data, why, where it came from, how to see and correct it, whom to contact, which kinds of third party get it, what choices there are, whether giving it is required or voluntary, and what happens if it is refused.

**Yearly reminder:** section 41 lets us skip a repeat notice only in the same circumstances and within twelve months. Give the staff notice again every year.

**General Code of Practice** ([in effect 15 December 2022](https://www.pdp.gov.my/wp-content/uploads/2024/07/Tataamalan-Umum-Perlindungan-Data-Peribadi-1.pdf)). It accepts consent by conduct when a person "does not object" or goes on using the service, and a short notice on the premises with the full one available on request (3.3.3(b), 4.6.1(g); English wording from a [2023 copy](https://www.maicsa.org.my/media/7952/technical_announcements_230127_3_1.pdf)). It is binding on classes of businesses that have no code of their own, so it may not bind a restaurant. It is still the best model for our door sign.

### B. In force since 2025 or 2026 as regulator guidelines

They are issued under section 48(g) and explain how the regulator reads the Act. They use "shall", but we found no separate fine for breaking a guideline alone.

- **[Officer guideline](https://www.pdp.gov.my/wp-content/uploads/2025/08/GP_DPO_ENG.pdf), 25 Feb 2025.** Activities involving CCTV "**may** constitute 'regular and systematic monitoring'" (4.3). If you decide you do not need an officer, you may keep a record of why (4.5).
- **[Breach guideline](https://www.pdp.gov.my/wp-content/uploads/2025/08/GP_DBN_ENG.pdf), 25 Feb 2025.** Details below.
- **[Transfer guideline 3/2025](https://www.pdp.gov.my/ppdpv1/wp-content/uploads/2025/08/GP_CBPDT_EN.pdf), 29 Apr 2025.** We "shall ... inform data subject about the transfer" (4.3). "Due diligence" can be shown by contract clauses (12.6 to 12.9). A transfer assessment lasts at most three years.
- **[Impact assessment guideline](https://www.pdp.gov.my/wp-content/uploads/2026/04/Data-Protection-Impact-Assessment-Guideline-DPIA.pdf), put online 30 Apr 2026.** Required above 20,000 people, or when other factors point to high risk: "systematic monitoring", "innovative technologies", "tracking of the data subject's location or behaviour". Where it is not obvious, doing one is "prudent" (7.4). Five steps: Describe, Evaluate, Identify, Consider, Assess.
- **[Automated decision guideline](https://www.pdp.gov.my/wp-content/uploads/2026/04/Automated-Decision-Making-And-Profiling-Guideline-ADMP.pdf), 30 Apr 2026.** Profiling includes judging "performance at work". AI "must not be relied upon as the sole factor" in decisions about a person (10.2.6, listed as a best practice). A human who hardly looks still counts as no human (4.1).
- **[Privacy by design guideline](https://www.pdp.gov.my/wp-content/uploads/2026/04/Data-Protection-By-Design-Guideline-DpbD.pdf), 30 Apr 2026.** "Not intended to be mandatory" (1.4).

One 2026 law-firm guide still calls the last three "proposed" ([Chambers](https://chambers.com/practice-guides/guides/data-protection-privacy-2026/malaysia/trends-and-developments)). The regulator has since published them, so that part is out of date.

### C. Only proposed

- **AI and personal data framework** ([Consultation 1/2026](https://www.pdp.gov.my/wp-content/uploads/2026/10/Public_Consultation_Paper_No_1_2026_Personal_Data_Protection_Framework.pdf), 5 to 23 October 2026). The draft wants notices to say when AI is used (7.2, 7.3). Our draft notices already do.
- **Changes to the 2013 Regulations** ([Consultation 4/2025](https://www.pdp.gov.my/wp-content/uploads/2025/08/Kertas_Konsultasi_Awam_Bil_4_2025_PUA335_Final_ENG-1.pdf), August 2025). We found no final version.
- **AI Governance Bill.** Not tabled as far as we could find.
- **A CCTV guide from 2014.** A [law firm in 2015](https://dnh.com.my/busybodies-in-business-is-there-privacy-in-the-workplace/) quotes it as saying workplace CCTV "cannot be misused for other purposes such as staff monitoring". Another commentary calls it not yet enforced. It is not among the regulator's current guidelines. Treat it as a warning about attitude, not a rule.

### Do we need an officer?

**Probably safest to say yes.** A constant AI reading of cameras is regular and organised, and the guideline names CCTV. Against that, it says "may", and we do not track individuals. The numbers can also matter: 200 guests a day is 73,000 visits a year, though repeat visitors and unidentifiable people make that count unclear.

It is cheap to settle. The officer can be an existing employee, part-time or outsourced, and needs no fixed qualification. The company must give a separate email address, avoid conflicts of interest and register the person within 21 days. If management decides no, write one page with the reason.

### If photos leak

A lost box, a photo sent to the wrong chat or a stolen login can all be a "personal data breach". The guideline asks us to report when "significant harm" is likely. That includes any sensitive data, or **more than 1,000 people**.

1. Cut access and note the time.
2. Report to JPDP within **72 hours**.
3. Tell the affected people within **7 days** of that report.
4. Send missing details within 30 days, and keep the record for 2 years even if no report was needed.

### Sending photos to Claude

- **Where it goes:** by default the API may process "in any available geography". Processing can be fixed to the United States with `inference_geo: "us"`, and storage is in the US ([Claude docs](https://platform.claude.com/docs/en/manage-claude/data-residency)). There is no Malaysian option, so section 129 applies.
- **Which reason to use:** staff: written consent plus contract clauses. Guests: no person in the photo, or blurred, plus contract clauses. Check that the signed terms contain the two points the guideline asks for in 12.7. We did not read those terms.
- **Account type matters.** On Free, Pro, Max and Ultra accounts, including Claude Code, data trains models when the setting is on. Under commercial terms (API, Team, Enterprise) it does not, unless the customer chooses to share it ([data usage page](https://code.claude.com/docs/en/data-usage)). The standard API keeps data about 30 days. **So no test photos through a personal account.**
- **Claude's own rules** ([Usage Policy, effective 8 December 2026](https://www.anthropic.com/legal/aup)). "Evaluating a worker's performance or behavior, including through disciplining" is high-risk: a qualified person must meaningfully review it and the worker must be told AI was used. "Business operations that do not advise or decide about a specific individual" are excluded. Totals per shift fit the exclusion. A flag against one worker does not.

### Hairnets need extra care

- Food handlers must wear a "head cover" (Food Hygiene Regulations 2009, reg. 32(1)(b)). The worker who does not can be fined up to RM1,000 ([text](https://faolex.fao.org/docs/pdf/mal91581.pdf); amendments up to 2026 not checked). The purpose is lawful, but the rule does not ask for a camera.
- **Our own reading, not a ruling:** sensitive data includes "the commission or alleged commission" of an offence, and religious belief. A stored photo that says "this named worker broke regulation 32", or a label such as "wears a scarf", could fall there. So store only "hair covered: yes / no / cannot tell", with no name, and never the type of covering.

### Using camera results in discipline

Malaysia's Industrial Court has accepted CCTV as proof, for example in upholding a demotion after an inquiry ([FMT, 4 Jan 2025](https://www.freemalaysiatoday.com/category/nation/2025/01/04/cctv-clip-proves-ex-supervisor-guilty-of-sexual-harassment-rules-court), snippet only). The employer still has to prove its case. We found no case that rested on an AI score. If something serious happens, use the original recording through the normal HR process and leave the AI score out.

## Before switching on

### Must

- [ ] Two-language door sign at every entrance, and the full notice at the counter.
- [ ] Two-language staff notice, plus **separate** signed consent. Parent or guardian for anyone under 18.
- [ ] Written management approval for cloud transfer, and an upload log.
- [ ] A reason for transfer abroad on file, with the provider's contract terms.
- [ ] Decision on the data protection officer, written down. If yes, register.
- [ ] Short impact assessment (4 to 6 pages). The Act does not name it, but the guideline says "shall" for high risk and our case is close to its own example.
- [ ] Security policy: locked box, encrypted drive, view-only camera login, two-step sign-in, a list of people with access.
- [ ] Deletion times set and working on **all** copies: box, cloud folder and chat.
- [ ] A named contact and a one-page breach plan with the 72-hour clock.

### Good practice

- Staff talk with sample pictures, and a way to dispute a flag.
- A written list of forbidden uses, signed by management.
- Faces blurred and plates cropped before upload, processing fixed to one country.
- No cameras or zones on toilets, changing, prayer or rest areas.
- Confirm registration and the officer question with JPDP in writing.
- A yearly renewal date for the notice, and an early look at the AI bill in 2027.

### Not needed

- Explicit consent for face data, **as long as no face is ever matched, measured or stored as a code**.
- A signature from every guest.
- An AI licence. None exists.
- Fines or registration under the AI bill. It is not law.
- Reporting every small slip to JPDP. Record it, and report when the breach test above is met.

## Draft texts

**DRAFT. A manager must approve these before use. Have the Malay read by a native speaker.** Fill every bracket. Print only what is true on that day: if faces are not yet blurred, remove that sentence.

### Door sign

> **NOTIS KAMERA DAN AI** *(DRAF)*
>
> Premis ini menggunakan CCTV untuk keselamatan. [Company] juga menggunakan AI pada sebahagian gambar kamera untuk mengira pengunjung, mengukur masa menunggu, dan menyemak kebersihan serta hidangan.
>
> - Kami **tidak** menggunakan pengecaman wajah dan tidak mengenal pasti anda.
> - Sebahagian gambar dihantar kepada penyedia perkhidmatan AI dan storan awan di luar Malaysia. Wajah pelanggan dikaburkan dahulu.
> - Gambar semakan AI dipadam selepas [14] hari.
>
> Untuk notis penuh, akses kepada data anda, pertanyaan atau bantahan: tanya di kaunter, atau hubungi [jawatan], [telefon], [e-mel].
> Berkuat kuasa: [tarikh]

> **CAMERA AND AI NOTICE** *(DRAFT)*
>
> These premises use CCTV for security. [Company] also uses AI on some camera pictures to count visitors, measure waiting time, and check hygiene and food presentation.
>
> - We do **not** use face recognition and we do not identify you.
> - Some pictures are sent to AI and cloud storage providers outside Malaysia. Customers' faces are blurred first.
> - AI check pictures are deleted after [14] days.
>
> For the full notice, access to your data, questions or objections: ask at the counter, or contact [position], [phone], [email].
> Effective: [date]

### Staff notice

> **NOTIS KEPADA PEKERJA: PENGGUNAAN KAMERA DAN AI** *(DRAF)*
>
> **Apa yang dikumpul:** gambar CCTV kawasan kerja, termasuk gambar yang mungkin menunjukkan anda, serta masa dan lokasi kamera. Sumbernya ialah kamera di premis ini.
>
> **Tujuan:** mengira pengunjung dan bilangan pekerja bertugas, mengukur masa menunggu, menyemak hidangan, penutup kepala dan penutupan premis. CCTV juga digunakan untuk keselamatan.
>
> **Yang tidak dilakukan:** tiada pengecaman wajah. AI tidak menamakan anda dan tidak memberi markah kepada individu. Hasil AI **tidak** digunakan sebagai asas tunggal untuk tindakan disiplin, potongan gaji atau perubahan syif. Seorang penyelia akan menyemak dahulu.
>
> **Siapa yang menerima:** penyelia bertugas, pengurusan yang diberi kuasa, dan penyedia perkhidmatan AI serta storan awan di luar Malaysia.
>
> **Tempoh simpanan:** gambar semakan AI dipadam selepas [14] hari, melainkan diperlukan untuk siasatan atau undang-undang.
>
> **Hak anda:** anda boleh meminta akses atau pembetulan, mempertikaikan hasil semakan, membantah, atau menarik balik persetujuan secara bertulis. Persetujuan bagi gambar semakan AI adalah **sukarela**. Jika anda tidak bersetuju, semakan akan dibuat oleh penyelia dan anda tidak akan dihukum kerana keputusan itu.
>
> **Hubungi:** [jawatan], [telefon], [e-mel]. Berkuat kuasa: [tarikh]. Semakan semula: [tarikh, tidak lewat daripada 12 bulan].

> **NOTICE TO STAFF: USE OF CAMERAS AND AI** *(DRAFT)*
>
> **What is collected:** CCTV pictures of work areas, including pictures that may show you, with the time and camera location. The source is the cameras on these premises.
>
> **Why:** to count visitors and the number of staff on duty, measure waiting time, and check food presentation, head covers and closing. CCTV is also used for security.
>
> **What we do not do:** there is no face recognition. The AI does not name you and does not score individuals. AI results are **not** used as the only basis for discipline, pay cuts or shift changes. A supervisor checks first.
>
> **Who receives it:** the head on duty, authorised management, and AI and cloud storage providers outside Malaysia.
>
> **How long:** AI check pictures are deleted after [14] days, unless needed for an investigation or by law.
>
> **Your rights:** you may ask for access or correction, dispute a result, object, or withdraw consent in writing. Consent to AI check pictures is **voluntary**. If you do not agree, a supervisor will do the check and you will not be punished for that choice.
>
> **Contact:** [position], [phone], [email]. Effective: [date]. Review: [date, no later than 12 months].

**Separate consent slip (the regulator says a notice is not a consent form):**

> *(DRAF)* Saya telah membaca notis di atas. Saya ☐ bersetuju ☐ tidak bersetuju gambar semakan AI yang mungkin menunjukkan saya diproses dan dihantar ke luar Malaysia bagi tujuan yang dinyatakan. Nama, tandatangan, tarikh. Ibu bapa atau penjaga jika di bawah 18 tahun.
>
> *(DRAFT)* I have read the notice above. I ☐ agree ☐ do not agree that AI check pictures that may show me are processed and sent outside Malaysia for the stated purposes. Name, signature, date. Parent or guardian if under 18.

**Before promising the choice:** the system must really be able to leave someone out. Without face recognition it cannot know who refused. The honest solution is a kitchen where all agreed, or a head check that stays on the box and sends no photo out.

## Repos, papers and products worth knowing

| Name | What it gives us | Licence or price | Date | Fit for us |
|---|---|---|---|---|
| [Impact assessment guideline, with template](https://www.pdp.gov.my/wp-content/uploads/2026/04/Data-Protection-Impact-Assessment-Guideline-DPIA.pdf) | Questions and a 3 by 3 risk table | Free | Apr 2026 | Yes, use directly |
| [Notice guide, with templates](https://www.pdp.gov.my/wp-content/uploads/2024/07/Panduan-Penyediaan-Notis-PDP-2022-compressed.pdf) | Malay and English notice for small firms | Free | Jan 2022 | Yes, but its fines are old |
| [FoodMonitor](https://arxiv.org/pdf/2605.24503.pdf) | Shows how hard kitchen rules are for AI | Data licence not checked | 2026 | Maybe, for learning |
| [Ravid and others](https://gwern.net/doc/sociology/technology/2022-ravid.pdf) | What monitoring does to staff | Paper | 2022 | Yes, for the staff policy |
| [Axis counting guide](https://whitepapers.axis.com/download/wp_counting_solutions_t10157830_2507.pdf) | A simple counting test | Free, vendor | File dated 2507 | Yes, method only |

## What goes wrong in real life

- **The tester sees the AI's answer first** and agrees with it. Our own tests had the same problem with a second AI check: 12 times out of 12. Hide the answer.
- **The test covers only quiet hours.** Busy hours are when it fails and when it matters.
- **Silence is read as good news.** If a camera is offline, the report says "0 bare heads". Always print how many pictures were **not checked**.
- **Copies outlive the deletion rule.** The box deletes after 14 days while the chat still shows the photo. Send a link that expires, or a photo without a person. See [11-sending-results-and-alerts.md](11-sending-results-and-alerts.md).
- **The purpose slowly grows.** Someone asks "who was it?". The answer is in the notice: we do not do that.

## Not verified and open questions

- **Employee data and the Act.** The Act covers "commercial transactions". We found no court ruling on how far that reaches staff data. The regulator's own examples include staff performance, so we act as if it applies.
- **Is a head or body crop "biometric data"?** No official answer found.
- Effect sizes of the restaurant-chain study (page blocked) and the original 70% paper.
- AI bill status after late October 2026. Two news pages refused access.
- The 10% false alarm figure in India is an officials' estimate. The outlet's own example is a net worn **incorrectly**, which some would call a correct alert.
- Local council licence rules on CCTV, and whether the company is already registered with JPDP or has an officer.
- The provider's data processing terms, and where the cloud storage folder is physically kept.

## Sources

**Law and regulator**
1. Act 709, reprint as at 15 September 2026: https://www.pdp.gov.my/wp-content/uploads/2026/10/Akta-709-cetakan-semula-2026-BI.pdf
2. Regulations 2013: https://www.pdp.gov.my/wp-content/uploads/2024/06/PERATURAN-PERLINDUGAN-DATA-PERIBADI-2013.pdf
3. Standard 2015: https://www.pdp.gov.my/wp-content/uploads/2024/07/LatestStandard.pdf
4. Class of data users, 2013 order: https://www.pdp.gov.my/wp-content/uploads/2024/07/Perintah-Perlindungan-Data-Peribadi-.pdf
5. Class of data users, 2016 order: https://www.pdp.gov.my/wp-content/uploads/2024/07/PerintahPindaan2016.pdf
6. Circular 1/2025, officers: https://www.pdp.gov.my/wp-content/uploads/2025/02/Pekeliling-DPO.pdf
7. Circular 2/2025, breaches: https://www.pdp.gov.my/wp-content/uploads/2025/02/Pekeliling-DBN.pdf
8. Circular 1/2026, registration: https://www.pdp.gov.my/wp-content/uploads/2026/06/Pekeliling-Pesuruhjaya-Bil.1-2026.pdf
9. Officer guideline: https://www.pdp.gov.my/wp-content/uploads/2025/08/GP_DPO_ENG.pdf
10. Breach guideline: https://www.pdp.gov.my/wp-content/uploads/2025/08/GP_DBN_ENG.pdf
11. Transfer guideline: https://www.pdp.gov.my/ppdpv1/wp-content/uploads/2025/08/GP_CBPDT_EN.pdf
12. Impact assessment guideline: https://www.pdp.gov.my/wp-content/uploads/2026/04/Data-Protection-Impact-Assessment-Guideline-DPIA.pdf
13. Automated decision guideline: https://www.pdp.gov.my/wp-content/uploads/2026/04/Automated-Decision-Making-And-Profiling-Guideline-ADMP.pdf
14. Privacy by design guideline: https://www.pdp.gov.my/wp-content/uploads/2026/04/Data-Protection-By-Design-Guideline-DpbD.pdf
15. General Code of Practice: https://www.pdp.gov.my/wp-content/uploads/2024/07/Tataamalan-Umum-Perlindungan-Data-Peribadi-1.pdf and English copy: https://www.maicsa.org.my/media/7952/technical_announcements_230127_3_1.pdf
16. Notice guide 2022: https://www.pdp.gov.my/wp-content/uploads/2024/07/Panduan-Penyediaan-Notis-PDP-2022-compressed.pdf
17. Consultation 1/2026: https://www.pdp.gov.my/wp-content/uploads/2026/10/Public_Consultation_Paper_No_1_2026_Personal_Data_Protection_Framework.pdf
18. Consultation 4/2025: https://www.pdp.gov.my/wp-content/uploads/2025/08/Kertas_Konsultasi_Awam_Bil_4_2025_PUA335_Final_ENG-1.pdf
19. Food Hygiene Regulations 2009: https://faolex.fao.org/docs/pdf/mal91581.pdf
20. Chambers 2026: https://chambers.com/practice-guides/guides/data-protection-privacy-2026/malaysia/trends-and-developments
21. Donovan & Ho, 2015: https://dnh.com.my/busybodies-in-business-is-there-privacy-in-the-workplace/
22. AI bill timing: https://www.law360.com/mlex/data-privacy-security/articles/2544364/malaysia-targets-early-2027-for-introduction-of-ai-governance-bill (snippet only)
23. FMT, 4 January 2025: https://www.freemalaysiatoday.com/category/nation/2025/01/04/cctv-clip-proves-ex-supervisor-guilty-of-sexual-harassment-rules-court (snippet only)
24. The Star, 11 May 2026: https://www.thestar.com.my/tech/tech-news/2026/05/11/tools-for-accountability-balancing-surveillance-and-trust-in-the-workplace

**Claude**
25. Usage Policy: https://www.anthropic.com/legal/aup
26. Claude Code data usage: https://code.claude.com/docs/en/data-usage
27. Data residency: https://platform.claude.com/docs/en/manage-claude/data-residency

**Cases**
28. Capital & Main: https://timesofsandiego.com/tech/2026/11/24/fast-food-workers-face-growing-ai-surveillance/
29. Fortune: https://fortune.com/2026/05/28/starbucks-quietly-retired-ai-inventory-agent-barista-complaints-hallucinations/
30. Outback: https://www.customermanagementpractice.com/channels/outback-steakhouse-nixes-employee-surveillance-program-following-customer-backlash/
31. iTnews: https://www.itnews.com.au/news/dominos-turns-pizza-checker-ai-into-workplace-surveillance-tool-532153
32. Dodo Pizza: https://hackernoon.com/your-pizza-is-good-how-to-teach-ai-to-evaluate-food-quality-d835a8c12e86
33. Pune Pulse: https://mypunepulse.com/great-news-for-railway-travellers-irctc-deploys-2400-ai-cameras-to-monitor-train-food-quality-across-india/
34. Curly Tales: https://curlytales.com/irctc-uses-ai-system-to-ensure-food-quality-on-trains-can-detect-hygiene-lapses-including-hair/
35. People's Daily: https://paper.people.com.cn/rmrb/pc/content/202611/20/content_30192276.html
36. Gulf News: https://gulfnews.com/business/gitex-2026-dubai-restaurant-kitchens-to-go-under-ai-watch-from-2027-1.500776543
37. Grab: https://www.grab.com/sg/inside-grab/stories/grabx-virtual-store-manager-turns-cctv-into-business-insights

**Research**
38. Zheng and others: https://papers.ssrn.com/abstract=5257644 (abstract through search only)
39. FoodMonitor: https://arxiv.org/pdf/2605.24503.pdf
40. Ravid and others: https://gwern.net/doc/sociology/technology/2022-ravid.pdf
41. Schlund and Zitek: https://pmc.ncbi.nlm.nih.gov/articles/PMC11332184/
42. Bliss and others: https://stars.library.ucf.edu/scopus1990/1980
43. Wickens and Dixon: https://doi.org/10.1518/001872007779598082 (second-hand only)
44. Axis counting guide: https://whitepapers.axis.com/download/wp_counting_solutions_t10157830_2507.pdf
