# On hot days, do animals change their hours, or only the people who photograph them?

**Both. On hot days, fewer iNaturalist photos are taken from 11:00 to 17:00. For reptiles, butterflies, bees and dragonflies the drop is 8 to 11 percentage points, and a little more than half of it (4 to 7 points) goes beyond what the change in people explains. Bees failed one of our two tests. For birds and mammals we found nothing beyond the people.**

![Part of the people and part of the animals, by group](figures/heat.png)

Plants do not change their hours. If plant photos move to other hours on hot days, it is the people who moved. What is left in the animal photos after that is the part of the animals.

## The result

Change in the share of photos taken from 11:00 to 17:00, in percentage points, with 95 % intervals. Hot and cool days are from the same place, year and month. They differ by 5.8 °C on average.

| Group | Total | Part of the people | Part of the animals | p (Holm) | Same person, animal minus plant | Rest of the world, part of the animals | By the rule set in advance |
|---|---|---|---|---|---|---|---|
| **Reptiles** | −9.9 | −3.6 | **−5.5** [−8.6, −2.4] | 0.014 | −6.1 [−10.2, −1.8] | −5.7 [−7.7, −3.6] | confirmed |
| **Butterflies** | −11.0 | −3.6 | **−6.6** [−9.0, −4.2] | < 0.001 | −3.7 [−6.1, −1.3] | −5.4 [−7.0, −3.9] | confirmed |
| **Dragonflies** | −7.8 | −3.1 | **−4.2** [−7.1, −1.3] | 0.048 | −3.8 [−7.3, −0.7] | −4.2 [−6.1, −2.2] | confirmed, just |
| **Bees** | −8.5 | −3.6 | **−4.5** [−7.3, −1.8] | 0.022 | −3.2 [−7.2, +0.4] | −5.3 [−7.1, −3.5] | **not confirmed**, but seen again in the rest of the world |
| Birds | −3.8 | −5.3 | +1.5 [−0.5, +3.5] | 0.70 | −1.0 [−3.5, +1.5] | +1.2 [+0.3, +2.2] | no change found |
| Mammals | −4.1 | −5.7 | +1.8 [−0.9, +4.5] | 0.74 | −0.9 [−5.0, +3.6] | +0.5 [−1.1, +2.2] | no change found |
| Fungi and galls (control) | −3.0 | −3.2 | +0.2 [−3.0, +3.4] | | +1.1 [−2.6, +4.6] | +1.1 [−0.4, +2.7] | near zero, as it should be |

Each column is its own average over regions, so the parts do not add up exactly. The rule: pass the main test after correction for 12 tests, **and** show the same sign, with an interval that excludes zero, inside the same person.

### What did not pass

- **The median hour.** No group is confirmed. Butterflies passed the main test (22 minutes earlier) but not the same-person test.
- **Bees**, by the rule above: the same-person interval touches zero in the 42 regions.
- **Reptiles, by the other measure.** Inside the same person the plan used the simple difference, animal minus plant. If the part of the animals is computed there as in the main test, reptiles give −4.2 [−8.5, +1.6], which includes zero. Butterflies (−4.3) and dragonflies (−4.2) still exclude it.
- **Same person on the same day**, the strictest test of the plan, is near zero for the insects: butterflies −0.9 [−4.3, +2.5], bees −2.4 [−7.9, +2.7], dragonflies +1.4 [−3.7, +6.4]. Reptiles: −6.1 [−13.5, +0.9]. This test has little power, but it does not support the result.

## How it works

1. **Photos:** animals and plants of iNaturalist, 2016 to 2026, with an open licence (CC0 or CC BY) and a time. 42 regions on six continents were chosen by number of photos only.
2. **Hot and cool days:** the hottest and the coolest third of the dry days of each month, in the four warmest months of the place.
3. **People:** for each hour, plant photos on hot days divided by plant photos on cool days. This ratio is applied to the animal photos of the cool days. It gives what we would see if only the people had changed. The rest is the part of the animals.
4. **Few photos per person:** at most 5 per day and group, and 200 per region and group. Days of mass events and people with a wrong clock are out.
5. **Repeat:** the same test in the rest of the world, with another source of weather.

The plan was written before we looked at any hour in the new data. A small pilot in Austin, Texas, came first, and Austin is out of the test.

### Checks

- **Artificial shifts:** we moved 5 points out of midday and the method gave back 4.7 to 5.1. We moved the photos 30 minutes and it gave back 29 to 30.
- **Random labels:** with hot and cool shuffled, the four groups give a false alarm in 1.5 to 4.5 % of 200 draws. In birds and mammals it is 7 and 8.5 % for the share. The part of the animals comes out 0.4 to 1.0 points too high, which works against the result and explains some of the plus signs of birds and mammals.
- **Other draws of the photos kept per person** (added later): in 20 draws, butterflies, bees and dragonflies pass the main test 20 times, reptiles 16. In one more draw, made by accident, dragonflies had p = 0.052, so they are at the limit.
- **Other choices:** the sign holds with rainy days, similar sunshine, one photo per person and day, only since 2021, and fungi and galls in place of plants. Some intervals then include zero.
- **Control in the rest of the world:** in the same-person test, fungi and galls are at +1.9 [+0.1, +3.5] and not at zero. So errors of about 2 points are possible. The four groups are at −3.2 to −4.0 there, all with intervals below zero.
- **Clock:** in 1,198 photos from four cities, the hour is the local hour in all.

### Second check

Another program, written separately, uses the whole world, one weather source and another statistic: the odds that a photo is from 11:00 to 17:00, hot against cool days, animal divided by plant. 1 means no difference.

| Group | Same place and month | Same person, place and month | Same outing (exploratory) |
|---|---|---|---|
| Reptiles | 0.78 [0.73, 0.86] | 0.82 [0.75, 0.92] | 0.92 [0.83, 1.07] |
| Butterflies | 0.78 [0.75, 0.80] | 0.78 [0.74, 0.82] | 0.83 [0.78, 0.89] |
| Bees | 0.80 [0.74, 0.85] | 0.82 [0.77, 0.87] | 0.83 [0.77, 0.90] |
| Dragonflies | 0.81 [0.74, 0.87] | 0.80 [0.73, 0.87] | 0.92 [0.83, 0.99] |
| Birds | 1.01 [0.98, 1.04] | 1.00 [0.97, 1.02] | 1.02 [0.97, 1.07] |
| Mammals | 1.01 [0.96, 1.05] | 1.01 [0.96, 1.07] | 1.00 [0.94, 1.07] |
| Fungi and galls | 1.02 [0.95, 1.08] | 1.04 [0.95, 1.11] | 1.04 [0.98, 1.13] |

**The outing test was designed after we saw the result**, so it is only a hint. It compares animal and plant photos of one person on one day. It uses the same downloaded photos as the main test, so it cannot find an error in the download.

### Third check: cameras instead of people (added 2 January 2027)

Five [Insect Detect camera traps](https://doi.org/10.5281/zenodo.10171524) in Germany recorded a small coloured platform at the same fixed hours every day, from 16 May to 18 September 2023. No person chose the hour. We used 321 dry camera days and compared hotter and cooler days of the same camera and month.

| Bees, hoverflies and other flies seen per hour of recording | 8:00 | 10:00 | 16:00 | 18:00 | 19:00 |
|---|---|---|---|---|---|
| Cool days (more than 2.5 °C below normal) | 9.6 | 18.5 | **17.6** | 6.4 | 3.3 |
| Days near normal | 8.6 | 21.9 | 7.2 | 3.6 | 2.8 |
| Hot days (more than 2.5 °C above normal) | 8.2 | 15.8 | **4.1** | 5.0 | 5.2 |

For each 5 °C of extra heat, visits of all insects at 16:00 fell by 47 % [32, 61] against the morning. Four of the five cameras show the fall. In 200 draws with the temperatures shuffled, none reached it.

**By the rule we wrote first, this does not confirm the bees.** The rule asked for bees or hoverflies alone, and both are too few: bees −30 % [−61, +14], hoverflies −49 % [−84, −1], which does not survive the correction for three groups. The clear result comes from the other flies (−55 % [−70, −32]), which were not in the photo study. Pieces of dirt taken for insects, our control, also fell, by 33 % [−65, +10], so part of the fall may come from the camera. The platform in the sun may also get much hotter than a flower. The cameras did not record from 12:00 to 15:00 on most days. Code: [`code/third_check_cameras.py`](code/third_check_cameras.py).

## Find what you need

| You want | Go to |
|---|---|
| Main test, all measures | [`results/main.csv`](results/main.csv) |
| Each region | [`results/regions.csv`](results/regions.csv), [`results/by_region.csv`](results/by_region.csv) |
| Same person; same person and day | [`results/same_person.csv`](results/same_person.csv), [`results/same_person_same_day.csv`](results/same_person_same_day.csv) |
| Rest of the world, as planned and corrected | [`results/rest_of_world.csv`](results/rest_of_world.csv), [`results/rest_of_world_same_person.csv`](results/rest_of_world_same_person.csv) |
| Checks of the method | [`results/checks.csv`](results/checks.csv), [`results/random_labels.csv`](results/random_labels.csv), [`results/other_draws.csv`](results/other_draws.csv) |
| Second check | [`results/second_check_world.csv`](results/second_check_world.csv), [`results/second_check_outing.csv`](results/second_check_outing.csv) |

In the tables, shares are fractions (−0.055 is −5.5 points) and `_h` is in hours.

## Reproduce

```bash
pip install numpy pandas scipy pyarrow requests netCDF4 matplotlib
python code/s1_download_photos.py    # about 7 GB of traffic, 0.7 GB kept; hours
python code/s2_regions.py            # optional, compares with results/regions.csv
python code/s3_weather.py            # about 1.4 GB of traffic; hours
python code/s4_main_test.py
python code/s5_checks.py
python code/s6_world.py
python code/s7_clock.py
python code/second_check_world.py
python code/second_check_outing.py
python code/figure.py
```

Observers are only scrambled numbers, and the secret behind them was deleted. No table here has them. A new download gives other numbers but the same groups of photos.

## What was known before

- **Plants as a control for people are not our idea.** [Snakes in Contra Costa](https://github.com/mdulieu/snakes-contra-costa) uses plant sightings in this way for snakes in one county of California. It looks at counts by month, hour and temperature. It does not compare hot and cool days of the same month.
- [A study of US butterflies](https://doi.org/10.1371/journal.pone.0335856) estimates hours of activity from iNaturalist by season and region. It corrects for the effort of people with the butterfly photos themselves.
- [Rosário and others](https://doi.org/10.1101/2024.07.22.604598) show that weather changes how many tree photos people take per day in Iberia.
- Field work has seen changes of hours in the heat: [insects in a heatwave in England](https://doi.org/10.1111/een.13442) and [desert birds](https://doi.org/10.1098/rspb.2025.0979).
- We searched the web, Zenodo, arXiv and GitHub on 31 December 2026. We did not find a test that separates people from animals on hot and cool days of the same month across these groups.

## Limits

- Independent work, not peer reviewed.
- **We measure the chance of being photographed, not activity.** An animal may be less active, hidden in the shade, or too quick to photograph.
- **This does not show that the animals avoid the heat.** The effect is not larger in hotter places. For reptiles and butterflies it looks smaller. Warm mornings may simply let them start earlier.
- People who photograph insects may react to heat in another way than people who photograph plants. The same-person tests reduce this but do not remove it.
- Only photos with an open licence, about 18 % of all. Most are from North America, Europe, Australia and New Zealand. The wet tropics are almost absent.
- Butterflies include caterpillars, which hardly move.
- The weather is that of one point per region of 1.5 degrees.

**Changes to the plan**

1. *Before seeing any result:* the download ran longer than planned, and the minimum per region went from 100 to 40 animal photos and from 200 to 100 plant photos, on hot and on cool days.
2. *After seeing the result, rest of the world only:* some blocks had almost no usable photos and an error near zero, which broke the averages (birds had no number). The minimum now counts only photos that enter the comparison. The four groups changed by 0.3 points or less. Both versions are in [`results/rest_of_world.csv`](results/rest_of_world.csv).
3. *Technical:* the rest of the world stops in 2025 and uses the centre of each cell.
4. *Added later:* the second check, the outing test and the 20 other draws.


## Cite and reuse

See [`CITATION.cff`](CITATION.cff). Please also cite the data:

- Photos: iNaturalist Research-grade Observations ([10.15468/ab3s5x](https://doi.org/10.15468/ab3s5x)), read from the open copy of GBIF of 1 December 2026 ([10.15468/dl.kbnnz3](https://doi.org/10.15468/dl.kbnnz3)). Only records under CC0 and CC BY were used. No photo and no single record is copied here.
- Weather: [Open-Meteo](https://open-meteo.com/) (CC BY 4.0) for the regions, and CPC Global Unified Temperature and Precipitation from [NOAA PSL](https://psl.noaa.gov/) for the rest of the world.

Code under the [MIT licence](LICENSE). This project is not connected to iNaturalist, GBIF or NOAA.
