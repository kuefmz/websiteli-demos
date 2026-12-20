# Local vehicle specification catalogue

This static catalogue derives from the **vehicle-makes-models** project (https://github.com/gor3a/vehicle-makes-models), revision `ad1d97654d7ac50b393bfeafad3b8b21f5f15657` (2026-11-15), whose published data licence is the [Open Database License (ODbL) 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Attribution is also due to [autoevolution.com](https://www.autoevolution.com/) as the upstream source, as stated in the project's licence. The modified database is offered under ODbL 1.0; see [upstream data licence](https://github.com/gor3a/vehicle-makes-models/blob/ad1d97654d7ac50b393bfeafad3b8b21f5f15657/LICENSE-DATA).

## Layout

- `index.json`: schema, provenance, complete manufacturer index, JSON file list, validation statistics.
- `catalogue-*.json`: each file contains [manufacturer name, model tuple] entries. Model, generation and engine tuple column names are defined in the index. All source makes, model names, generations and engine variants are retained, including variants with missing specifications. Source engine CSV fields, original typed power/torque, peak power/torque source text and validated display values are preserved. Source raw ancillary specifications not included in the flat CSV can be found in the upstream JSON release.
- `tuning-references.json`: a small, separate collection of individually sourced published Stage 1 references. This is not an extract of a full tuning database. A tuner-specific estimate is not a measurement of an individual car. Source URLs are recorded with each reference.

## Data processing

The original source's numeric horsepower and torque fields contain errors. Display values prefer explicit metric HP/PS and Nm from the source's power/torque text. For electrified vehicles, combined system power/torque is preferred when explicitly provided; combustion-only and combined-system fields are not mixed. Unparseable, nonpositive, extreme or inconsistent data is withheld from the UI, not fabricated. Source values remain available in the JSON. Explicit BMW and Ferrari manufacturer source links document separately confirmed/corrected peaks. This automated validation is **not** a vehicle-by-vehicle audit; stock data remains catalogue-provided and must be independently checked before use for customer tuning. The upstream project states ODbL licensing; underlying source reuse permissions have not been independently certified.

The frontend shows peak comparisons, not a simulated dyno curve; RPM peaks are shown only when an actual reference supports them. No Stage 1 value is extrapolated for a vehicle without a source. Slider positions are requested targets, not guaranteed power outputs.

Download the stock CSV or JSON from the demo's data export controls. The CSV export retains the engine-grain records and quality flags. Model-only or generation-only records with no engine are represented in the JSON hierarchy.

## Rebuild

Download `data/json/all.json` and `data/csv/engines.csv` from the pinned upstream revision into a local input folder, then run `python3 build_catalogue.py ./input ./data`. The script checks make/model/generation/engine parity and writes the same schema. Stage 1 references are independently maintained.

## Interactive tuning profiles (2026-12-20)

`tuning-profiles.json` contains a new, separate, ID-keyed set of vehicle-specific stock, Eco (when explicitly available), Stage 1 and Stage 2 peak references, including source URLs. It does not modify the original 16 references or the full 31,520-engine stock catalogue. The displayed profile pairs are taken from the same tuning provider per vehicle rather than mixing incompatible packages. In some cases a Stage 1 reference differs from the earlier reference because a coherent Stage 1/2 pair is now shown. The selection UI filters to records with valid tuning data and starts with four empty selectors. The graphs connect discrete profile peaks; they are not measured RPM/dyno curves. Custom targets are user requests only, not estimates of achieved output. No Eco value or fuel-saving percentage is inferred where no published peak pair is available. Stage 2 may require supporting hardware and appropriate legal approval.
