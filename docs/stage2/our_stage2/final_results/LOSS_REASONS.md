# Why we lose: the reasons for all lost days
*30.12.2026. From saved results only, no new runs.*

**Data:** final version, public-size dynamic days 7000-8499 on two PCs ([`DPCRES.md`](DPCRES.md), [`IPCRES.md`](IPCRES.md)). *Lost* = dearer than the lecturer's baseline by any amount:
82 days on Dima's PC, 86 on Igal's, 87 different days, 81 of them on both. Numbers without a name are from Dima's PC; Igal's give the same picture.
The notebook's 7 lost hidden-size days are in [`LOST_DAYS.md`](LOST_DAYS.md).

## In short

1. **We lose on easy days, where the baseline is already good.** 53 of 82 lost days are in the cheapest tenth of all days, 71 in the cheapest fifth, none in the dearest four tenths.
2. **Two things make our orders late there:** an order **stuck on the robot that broke down**, and an order **left behind** while less urgent ones went first.
3. **On lost days both cost us about 4 times as much as on won days of the same difficulty.** The baseline's own stuck orders cost it about the same on both.
4. **It is not:** driving, waiting at chargers, failures or *fast orders first*.

## 1. Easy days

| days, by the baseline's cost | our cost / baseline | lost days |
|---|---|---|
| cheapest tenth (829-5,974) | 84% | **53 of 150** |
| second tenth (6,012-9,788) | 61% | 18 of 150 |
| third to sixth tenth | 39-45% | 11 of 600 |
| dearest four tenths | 31-36% | 0 of 600 |

On an easy day there is little to save, so **one order that goes wrong decides it**: on 57 of 82 days a single order costs more than the whole gap. The notebook's big days
show the same: 5 of its 6 lost dynamic days are in the cheapest fifth.

**The losses are small:** all 82 together are 1.1% of our total cost over the 1,500 days, and 10 days make about half of it.

## 2. What went wrong

Compared with 82 won days on which the baseline cost about the same:

| extra weighted lateness against the baseline, per day | lost days | won days, same difficulty |
|---|---|---|
| **order left behind less urgent ones** | **2,447** (52%) | 606 |
| **order stuck on the broken robot** | **1,693** (36%) | 421 |
| behind more urgent orders | 358 (8%) | 181 |
| slower trip, or all robots busy | 238 (5%) | 42 |
| saved on the other orders | -2,632 | -3,960 |

### Reason 1: an order is stuck on the robot that breaks down

- **What happens:** a robot has started an order and stands still for about 33 minutes. The order is locked, so `replan()` cannot give it to another robot. In 98% of
  these cases the robot was already free for the order before the breakdown.
- **Priority orders make it expensive:** they are 61% of this cost on lost days, but only 16% on the won days. A priority order was hit on 30% of the lost days and on 16% of the
  won days. For the baseline it is the other way round: 21% and 24%.
- **Without the standstill** 72% of this lateness would not exist: the order would have been on time.
- **It looks like bad luck, not a general weakness against the baseline:** over all 1,500 days our stuck orders cost less than the baseline's. On lost days the breakdown hit our important
  order and not the baseline's.

### Reason 2: an order is left behind

- **What happens:** the order waits while on average 2.5 less urgent ones (a later deadline or no priority) are started first. Every event makes a new plan, and each new plan can push the
  same order back again.
- **An order that is already late loses its protection:** 42% of this cost comes from orders that could no longer be on time when they were first passed. One more second late then costs the
  same for every normal order, so nothing brings the oldest one forward. Example: day 8125, order 2 was due at 6,040. The baseline delivered it at 5,982, we at 14,045.
- **New orders** make 58% of it, priority orders 26%.
- **It is the price of our strategy:** on all won days it is also the biggest part (72%), but there we save much more on the other orders. On an easy day there is nothing to win it back.

## 3. What it is not

| suspect | what the data says |
|---|---|
| Driving and charging | work 23,062 against 23,022 of the baseline; it decides only the small loss of day 7732 (+114) |
| Waiting at chargers | 242 s per day against 311 s |
| More late orders | 5.2 per day, the same as the baseline: not more of them, but the wrong ones |
| Failures | no missed order, stranded robot or time failure |
| More breakdowns | every public day has exactly one; its time and length are about the same on lost and won days |
| *Fast orders first* (d17v6) | tests of 27.12 on days 8001-8200: **9 days lost with it, 14 without**. It does make some days worse: 8162 (+3% to +156%), 8125 (+27% to +78%), 8200 (-26% to +17%) |

**Some days are lost with every version tested on 27.12:** 8080 with all 27, and 8121, 8125, 8160 and 8162 with all 4. So these are not bad luck in one run.

## 4. The reason per day

| reason | days | extra cost |
|---|---|---|
| **broken robot** alone explains the loss | 28 | 44,019 (24%) |
| **left behind** alone explains the loss | 22 | 73,892 (40%) |
| both are needed to explain it | 9 | 39,383 (21%) |
| either one would be enough | 6 | 5,233 (3%) |
| several smaller causes | 7 | 18,386 (10%) |
| more driving, no late order (7732) | 1 | 114 (0.1%) |
| tie, less than 5% dearer | 14 | 2,207 (1%) |

## 5. What could help *(ideas, not tested)*

| reason | idea | known danger |
|---|---|---|
| broken robot | put priority orders on short tasks, and lock them late (idea 5, part A in [`CURRENT_PLAN.md`, ideas from the lectures](../../../CURRENT_PLAN.md#ideas-from-the-lectures)) | spare time for priority orders only (d8) failed: +2.0% |
| left behind | a price that grows the longer an order is already late, so the oldest one comes forward | fairness between orders (A3) failed: +8.0% |
| easy days | compare our plan with a plain greedy plan | a greedy plan is already one of the choices at every `replan()`. The choice sees only the orders known then |

**In the plan since 30.12:** d18 (left behind) and d19 (broken robot), in [`CURRENT_PLAN.md`](../../../CURRENT_PLAN.md).

**Expected gain: small.** Winning every lost day would lower our total cost by only 1.1%. Both reasons also cost us on won days, so an idea is worth testing only if it helps on all days.

## 6. How sure is this

- **Solid:** which orders were late, by how much, on which robot, and when it stood still. All of it is stored for us and the baseline.
- **Our reading:** "left behind" means less urgent orders were started first. It does not prove that another order of work would have been cheaper in total.
- **Simplified:** the start of an order is taken as the last delivery of its robot, because the runs do not store the real start.
- **Not known: luck of the search.** Both PCs used the same random numbers, so a day lost on both is not proven to be lost every time. The 6 days lost on only one PC were probably decided by the
  clock. To know more, the lost days must be run again with other random numbers.
- **"Stuck" is the reason only if** the standstill is at least half of the order's extra lateness.

## 7. All lost days

*Most expensive first. The last columns show the order that cost the most against the baseline, in seconds of the day.*

| day | our cost | baseline | | reason | most expensive order | due / ours / baseline |
|---|---|---|---|---|---|---|
| 8125 | 35,145 | 19,753 | +78% | left behind | 2: left behind | 6040 / 14045 / 5982 |
| 7576 | 40,936 | 27,474 | +49% | left behind | 6 (priority): left behind | 5490 / 9310 / 5870 |
| 7236 | 20,020 | 9,268 | +116% | left behind | 13 (priority): left behind | 8930 / 10221 / 8771 |
| 8162 | 17,036 | 6,644 | +156% | both together | 1: left behind | 3860 / 8567 / 4922 |
| 8419 | 17,056 | 9,112 | +87% | several | 14 (priority): left behind | 8270 / 9658 / 8782 |
| 7382 | 22,405 | 14,895 | +50% | both together | 3 (priority): broken robot | 4530 / 6567 / 4828 |
| 7729 | 12,505 | 6,763 | +85% | broken robot | 5 (priority): broken robot | 5310 / 7337 / 3860 |
| 7015 | 8,260 | 3,036 | +172% | several | 10 (priority): broken robot | 6500 / 7423 / 5638 |
| 8296 (only IPC) | 17,833 | 12,804 | +39% | left behind | 12 (priority): left behind | 7670 / 9843 / 7862 |
| 7356 | 10,597 | 5,727 | +85% | left behind | 6: left behind | 5200 / 8416 / 5790 |
| 7126 | 12,718 | 7,852 | +62% | broken robot | 7 (priority): broken robot | 6490 / 9647 / 7181 |
| 7352 | 11,857 | 7,150 | +66% | left behind | 10: left behind | 7610 / 10869 / 7670 |
| 7218 | 10,144 | 5,484 | +85% | both together | 7: broken robot | 4870 / 8222 / 5550 |
| 7076 | 9,576 | 4,966 | +93% | left behind | 8: left behind | 7150 / 9442 / 5545 |
| 7017 | 5,453 | 1,427 | +282% | both together | 5: left behind | 4980 / 7003 / 4872 |
| 7974 | 6,322 | 2,414 | +162% | both together | 10 (priority): broken robot | 7160 / 8267 / 6781 |
| 7855 | 12,089 | 8,592 | +41% | both together | 4 (priority): slower trip | 3160 / 4010 / 2972 |
| 7851 | 8,466 | 4,993 | +70% | broken robot | 12 (priority): broken robot | 8290 / 10049 / 7420 |
| 7038 | 8,762 | 5,418 | +62% | broken robot | 3 (priority): broken robot | 3780 / 5064 / 2962 |
| 8287 (only IPC) | 11,405 | 8,098 | +41% | broken robot | 11 (priority): broken robot | 7950 / 10234 / 8845 |
| 7277 | 14,486 | 11,772 | +23% | broken robot | 11 (priority): broken robot | 7700 / 10075 / 7511 |
| 7082 | 7,244 | 4,765 | +52% | broken robot | 6: broken robot | 5060 / 8848 / 5912 |
| 8200 | 15,749 | 13,404 | +17% | left behind | 9 (priority): left behind | 7030 / 8769 / 6118 |
| 7487 | 10,259 | 8,040 | +28% | both together | 1: broken robot | 2640 / 4445 / 759 |
| 8030 (only IPC) | 6,814 | 4,671 | +46% | left behind | 8: left behind | 7790 / 10500 / 5708 |
| 7599 | 10,064 | 8,042 | +25% | several | 6: left behind | 4680 / 6160 / 4560 |
| 7486 | 3,958 | 2,041 | +94% | broken robot | 10: broken robot | 6480 / 8953 / 6359 |
| 8468 | 8,021 | 6,175 | +30% | broken robot | 9 (priority): broken robot | 5980 / 8102 / 6421 |
| 8492 | 12,694 | 11,059 | +15% | left behind | 15: left behind | 9390 / 11057 / 9129 |
| 7214 | 5,320 | 3,704 | +44% | broken robot | 6: broken robot | 5630 / 7640 / 3843 |
| 7933 | 6,447 | 4,838 | +33% | left behind | 8: left behind | 6690 / 8326 / 5660 |
| 7219 | 3,251 | 1,644 | +98% | both together | 2: broken robot | 3290 / 4854 / 2179 |
| 7981 | 3,530 | 1,962 | +80% | both together | 4: broken robot | 3540 / 4924 / 2932 |
| 7065 | 2,855 | 1,411 | +102% | several | 13: broken robot | 8370 / 9797 / 8166 |
| 8337 | 13,224 | 11,858 | +12% | either one | 5: left behind | 4810 / 7812 / 4947 |
| 7721 | 9,600 | 8,282 | +16% | broken robot | 9 (priority): broken robot | 7130 / 8790 / 6921 |
| 7842 | 3,071 | 1,765 | +74% | broken robot | 10: broken robot | 6490 / 8664 / 5687 |
| 8499 | 6,539 | 5,238 | +25% | broken robot | 10 (priority): broken robot | 5960 / 6766 / 4049 |
| 7221 | 5,996 | 4,705 | +27% | either one | 5: broken robot | 4430 / 6151 / 3895 |
| 7992 | 7,561 | 6,290 | +20% | left behind | 4: left behind | 5530 / 6845 / 2943 |
| 7049 | 9,650 | 8,436 | +14% | left behind | 10: left behind | 8490 / 11878 / 8611 |
| 8160 | 3,686 | 2,504 | +47% | broken robot | 8: broken robot | 5700 / 8093 / 6032 |
| 8450 | 3,544 | 2,367 | +50% | several | 7: broken robot | 4000 / 4990 / 3143 |
| 7611 | 4,196 | 3,033 | +38% | left behind | 9: left behind | 5870 / 7202 / 4449 |
| 7967 | 6,798 | 5,822 | +17% | either one | 13: broken robot | 6910 / 9173 / 7721 |
| 7406 | 3,490 | 2,593 | +35% | broken robot | 7: broken robot | 4810 / 6225 / 3906 |
| 7656 | 2,511 | 1,634 | +54% | broken robot | 13: broken robot | 8590 / 9606 / 6950 |
| 8436 | 5,959 | 5,091 | +17% | broken robot | 3 (priority): broken robot | 3510 / 5192 / 3307 |
| 8278 | 5,711 | 4,855 | +18% | left behind | 9: left behind | 6050 / 7446 / 5660 |
| 7467 | 2,618 | 1,790 | +46% | broken robot | 12 (priority): broken robot | 7870 / 8432 / 7082 |
| 7263 | 15,078 | 14,262 | +6% | left behind | 5: left behind | 5790 / 10382 / 7790 |
| 7872 | 2,783 | 1,993 | +40% | broken robot | 10: broken robot | 7250 / 8730 / 6664 |
| 7007 | 3,999 | 3,230 | +24% | either one | 10: broken robot | 7720 / 9711 / 6278 |
| 7815 | 4,429 | 3,695 | +20% | broken robot | 7: broken robot | 6270 / 7223 / 5685 |
| 7341 | 8,430 | 7,734 | +9% | broken robot | 9 (priority): broken robot | 6920 / 8581 / 6789 |
| 8355 | 3,359 | 2,667 | +26% | left behind | 5: left behind | 4160 / 4563 / 3861 |
| 8291 | 22,020 | 21,329 | +3% | tie (under 5%) | 12 (priority): left behind | 8780 / 10764 / 7163 |
| 7562 | 4,709 | 4,102 | +15% | broken robot | 14 (priority): broken robot | 8090 / 9042 / 8077 |
| 7915 | 7,403 | 6,911 | +7% | either one | 12: broken robot | 6950 / 9507 / 7856 |
| 8255 | 6,046 | 5,624 | +7% | broken robot | 8 (priority): broken robot | 6740 / 8110 / 6727 |
| 7179 | 7,497 | 7,077 | +6% | left behind | 12: left behind | 9080 / 11953 / 9522 |
| 8229 | 6,819 | 6,479 | +5% | either one | 8 (priority): broken robot | 5760 / 6821 / 6261 |
| 8282 | 1,416 | 1,080 | +31% | several | 17: behind more urgent ones | 10240 / 10520 / 9321 |
| 8379 | 5,084 | 4,748 | +7% | left behind | 6 (priority): left behind | 5410 / 6172 / 5865 |
| 8385 | 5,774 | 5,517 | +5% | tie (under 5%) | 12: left behind | 6400 / 9699 / 7576 |
| 7011 | 1,125 | 889 | +27% | several | 4: slower trip | 4040 / 4261 / 3179 |
| 7884 (only DPC) | 2,043 | 1,809 | +13% | broken robot | 11: broken robot | 6410 / 7382 / 5280 |
| 8080 | 1,469 | 1,240 | +18% | broken robot | 7: broken robot | 5720 / 6017 / 4059 |
| 8387 | 1,475 | 1,247 | +18% | left behind | 10: left behind | 5300 / 5835 / 5421 |
| 7262 | 7,726 | 7,502 | +3% | tie (under 5%) | 11 (priority): broken robot | 6420 / 7298 / 5894 |
| 8351 | 1,048 | 829 | +26% | left behind | 8: left behind | 4500 / 4727 / 4351 |
| 8121 | 1,828 | 1,612 | +13% | broken robot | 8: broken robot | 7550 / 8511 / 7360 |
| 7195 | 5,229 | 5,034 | +4% | tie (under 5%) | 2: broken robot | 3040 / 4843 / 2284 |
| 7323 | 20,860 | 20,670 | +1% | tie (under 5%) | 1: left behind | 2960 / 10614 / 4348 |
| 8056 | 10,677 | 10,506 | +2% | tie (under 5%) | 11: left behind | 7880 / 11499 / 9032 |
| 8284 | 5,508 | 5,355 | +3% | tie (under 5%) | 16 (priority): left behind | 10540 / 11295 / 9334 |
| 7292 | 1,879 | 1,736 | +8% | broken robot | 17 (priority): broken robot | 9240 / 9568 / 9336 |
| 7088 | 3,260 | 3,120 | +4% | tie (under 5%) | 6 (priority): broken robot | 5440 / 6190 / 4037 |
| 8346 | 2,275 | 2,150 | +6% | left behind | 16 (priority): left behind | 9790 / 10066 / 9753 |
| 7732 | 1,055 | 940 | +12% | more driving | no late order | - |
| 8364 | 1,849 | 1,762 | +5% | tie (under 5%) | 10: broken robot | 6860 / 7436 / 6341 |
| 7531 | 1,405 | 1,336 | +5% | broken robot | 12: broken robot | 9030 / 9362 / 7227 |
| 8006 (only IPC) | 5,353 | 5,298 | +1% | tie (under 5%) | 4: left behind | 3840 / 3923 / 2925 |
| 7615 | 978 | 955 | +2% | tie (under 5%) | 17 (priority): left behind | 9830 / 9842 / 9771 |
| 7699 | 2,031 | 2,016 | +1% | tie (under 5%) | 4: robots busy | 2430 / 2679 / 2029 |
| 7667 | 914 | 909 | +1% | tie (under 5%) | no late order | - |
| 7321 (only IPC) | 23,806 | 23,804 | +0% | tie (under 5%) | 4: left behind | 5000 / 9705 / 3473 |

**Script and raw output:** `project/stage2/our_stage2/measurements/three_computers/loss_reasons/` (`loss_reasons.py`, `loss_reasons.txt`, `lost_days.csv`).
