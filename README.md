The Indian Ocean tsunami of 26 December 2004 left about 228,000 people dead or missing, 12 times as many as any other tsunami since 1900 and about three in four of everyone killed by a tsunami in that time. This dataset lists almost 2,900 reported tsunamis since 2000 BC, about 1,700 of them rated probable or definite, with the date, place, cause, how sure scientists are that it happened, the highest point the water reached and the number of deaths.

Updated monthly from NOAA's Global Historical Tsunami Database (see Upkeep).

## What stands out

- **One event outweighs all the rest.** All the other tsunamis since 1900 put together have about 69,000 recorded deaths. The next deadliest, Japan in 2011, killed about 18,000.
- **The highest waves come from landslides.** All ten of the highest rated probable or definite involved one. In 1958 a rockfall into Lituya Bay, Alaska, sent water 525 metres up the opposite slope, and in August 2025 another in Tracy Arm, also in Alaska, reached 481 metres.
- **High is not the same as deadly.** Of those ten, only the wave at Italy's Vajont dam in 1963 is recorded as killing more than 100 people. It killed about 2,000. The 2004 tsunami reached 51 metres at its highest.
- **Earthquakes are the usual cause.** They account on their own for about seven in ten of the tsunamis rated probable or definite, and landslides or volcanoes for most of the others.
- **Japan has the longest list.** About 300 of the 1,700 probable or definite tsunamis started there, more than twice as many as in any other country.

## Data

### data/events.csv

One row per event, oldest first.

- `id`: NOAA's event number.
- `year`, `month`, `day`, `date`: years BC are negative; `date` needs the full date to be known.
- `country`, `location`, `region`, `latitude`, `longitude`: where the tsunami started, not every place it hit.
- `cause`: earthquake, landslide, volcano, weather and so on, in NOAA's words.
- `validity`: how sure NOAA is that it happened: definite, probable, questionable or very doubtful.
- `earthquake_magnitude`, `max_water_height_m` (highest point the water reached, in metres) and `places_observed` (how many places have a record of the wave).
- `deaths`: from the tsunami. `total_deaths`: from the tsunami and its cause together, such as the earthquake. NOAA gives some events only a range, in `deaths_range` and `total_deaths_range`.
- `inland_water`: yes for waves in lakes and rivers, as NOAA flags them; some lake events, such as Lake Nyos, are not flagged.

### data/deadliest-since-1900.csv and data/highest-waves.csv

The top 20 by deaths since 1900 and by height, counting only probable and definite tsunamis. These feed the charts.

### data/excluded-entries.csv

About 250 entries that NOAA keeps but rates as errors, or as seiches (water rocking in a lake or bay) and not tsunamis. One of them is a supposed 300,000 deaths at Calcutta in 1737.

## Caveats

- **More on record does not mean more tsunamis.** Tide gauges and deep-ocean sensors now catch waves of a few centimetres that nobody would have noted in 1800. Don't read a trend into the count of events.
- **Pick your certainty.** Four in ten rows are questionable or very doubtful. For most uses keep `validity` of Probable or Definite, as the figures above do.
- **Some tsunami deaths include the earthquake's.** For 2004, Japan in 2011 and Sulawesi in 2018 the source gives the same number in `deaths` and `total_deaths`. For Sulawesi, a report NOAA cites puts tsunami deaths at about 1,250 of the 4,340.
- **Never use `total_deaths` as a tsunami toll.** Haiti's 2010 earthquake has 316,000 total deaths and 7 from the tsunami.
- **Old tolls are estimates.** Blank means no number was recorded, not zero.
- **Height is how far up the water got on land,** or a tide gauge reading where there is nothing better. For tide gauges NOAA gives half the wave's full height from trough to crest, less the normal tide. It is not the height of a wave at sea.
- **One doubtful giant.** NOAA lists a 500 metre wave at Krakatau in 1930 but rates it very doubtful, so it is not in the rankings.

## Source and licence

Source: National Geophysical Data Center / World Data Service: NCEI/WDS Global Historical Tsunami Database. NOAA National Centers for Environmental Information. [doi:10.7289/V5PN93H7](https://doi.org/10.7289/V5PN93H7), retrieved 22 December 2026 through its [public API](https://www.ngdc.noaa.gov/hazel/hazard-service/api/v1/tsunamis/events?itemsPerPage=200&page=1). The records as downloaded are in [`archive/`](https://github.com/datasets/tsunamis/tree/main/archive), including injuries and damage, which are left out here.

Licence: US public domain, as the work of a US government agency. The database's [metadata page](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ngdc.mgg.hazards:G02151) names no licence. It says "Access to this dataset is unrestricted", asks to be cited as above, and gives no warranty. DataHub turned the codes into words and tidied the place names; NOAA does not endorse this copy.

## Upkeep

Living: a [GitHub Actions workflow](https://github.com/datasets/tsunamis/blob/main/.github/workflows/update.yml) downloads the whole database on the 11th of each month. The build stops if events are missing, an event number repeats, a code is unknown or tsunami deaths exceed total deaths. To refresh by hand, run `scripts/fetch.py` and then `scripts/build.py` (Python 3, standard library only).
