# Attribution

## Position reports: adsb.lol

The tables in this repository are a Derivative Database of the daily archive of [adsb.lol](https://www.adsb.lol/docs/open-data/historical), © adsb.lol contributors, made available under the [Open Database License (ODbL) 1.0](https://opendatacommons.org/licenses/odbl/1-0/). AirQue reduced the position reports to daily figures per airport and added grades.

adsb.lol is not involved in this project and has not endorsed it.

## Airports: OurAirports

Names, codes, positions and elevations of the airports, and the runway positions behind the distances in the documentation, come from [OurAirports](https://ourairports.com/data/), public domain.

## Which license covers what

| What | Files | License |
| --- | --- | --- |
| Data | the three tables in `data/`, `release_manifest.json` and `SHA256SUMS` | [ODbL 1.0](LICENSE) |
| Code | everything in `scripts/`, the Python and SQL files and `requirements.txt` in `examples/`, `CITATION.cff` and the issue templates | [MIT](LICENSE-CODE) |
| Text and figures | all Markdown files and the images | [CC BY 4.0](LICENSE-DOCS) |

Code, text and figures are © 2026 Jiahong Que.

## What you have to do

For the data, in short, and without replacing the full text in [LICENSE](LICENSE):

- **If you publish the data or a database made from it,** keep the attribution and the license notice, and offer your database under the ODbL 1.0.
- **If you publish a chart, a report or another work made from it,** add a notice that says where the data comes from and that it is available under the ODbL 1.0.

Text to copy for a chart or report:

> Contains information from the AirQue Airport Data Quality Benchmark v0.1.0, derived from adsb.lol data, © adsb.lol contributors, which is made available under the Open Database License (ODbL) 1.0.

The figures in this repository, and the result tables in the documentation, show the data. If you reuse them, keep this notice as well as the credit for CC BY 4.0:

> Figure or text: Jiahong Que, AirQue, CC BY 4.0. Data derived from adsb.lol data, © adsb.lol contributors, ODbL 1.0.

The code can be used under the MIT license. Keep its copyright and license notice. Results that you compute with it from the data still need the ODbL notice.
