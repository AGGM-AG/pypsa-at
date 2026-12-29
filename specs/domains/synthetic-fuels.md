# §4.13 Synthetic fuels, oil and methane pyrolysis

## Requirements index

| ID | Description |
|---|---|
| [F-SF-01-REQ-01](#f-sf-01-req-01--free-disposal-of-pyrolysis-carbon-as-a-documented-mvp-limitation) | The free disposal of pyrolysis carbon is a documented, measured limitation for the MVP. |
| [F-SF-01-REQ-02](#f-sf-01-req-02--sold-share-of-pyrolysis-carbon-is-correct-or-rejected) | A non-zero sold share of pyrolysis carbon is rejected when the configuration is validated. |
| [F-SF-02-REQ-01](#f-sf-02-req-01--supply-mix-of-the-pooled-buses-and-node-balances-of-liquid-fuels) | The supply mix of the pooled oil and methanol buses and the per-node balances of liquid fuels are reported. |
| [F-SF-02-REQ-02](#f-sf-02-req-02--use-of-synthetic-and-bio-fuels-per-purpose) | The use of synthetic and bio fuels per purpose and horizon is reported, and unintended uses are flagged. |
| [F-SF-02-REQ-03](#f-sf-02-req-03--fossil-methanol-is-an-eu-wide-supply) | Fossil methanol supplies the EU methanol bus in every horizon, at a price above fossil oil. |
| [F-SF-03-REQ-01](#f-sf-03-req-01--solid-carbon-as-a-steel-feedstock-post-mvp) | Solid carbon from pyrolysis can feed steel routes once they exist (post-MVP). |
| [F-SF-04-REQ-01](#f-sf-04-req-01--ethanol-mixed-into-oil) | Ethanol is mixed into `EU oil` and stays traceable. |
| [F-SF-05-REQ-01](#f-sf-05-req-01--no-synthetic-fuel-or-ccu-plants-in-2025-beyond-existing-ones) | No synthetic-fuel or CCU plant runs in 2025 beyond existing plants. |
| [F-SF-05-REQ-02](#f-sf-05-req-02--co2-capture-and-ccu-in-austria-in-2025-at-the-level-of-reality) | 2025 CO2 capture and CCU flows in Austria are at the level of reality. |
| [F-SF-06-REQ-01](#f-sf-06-req-01--sourced-first-years-for-new-sf-capacity) | Every SF technology, including the bio-based liquid and methanol ones, has a sourced first year for new capacity. |
| [F-SF-06-REQ-02](#f-sf-06-req-02--provenance-of-cost-and-efficiency-data) | Cost and efficiency data of every SF technology trace to a named source. |
| [F-SF-07-REQ-01](#f-sf-07-req-01--existing-sf-plants-as-brownfield) | Existing SF plants in Austria and the EU are brownfield. |
| [F-SF-07-REQ-02](#f-sf-07-req-02--configurable-regional-potentials-for-new-sf-capacity) | New SF capacity is bounded by configurable regional potentials. |
| [F-SF-07-REQ-03](#f-sf-07-req-03--austrian-liquid-biofuel-production-as-brownfield) | Austrian biodiesel, HVO and bioethanol production is brownfield. |
| [F-SF-08-REQ-01](#f-sf-08-req-01--volume-limits-for-carbon-neutral-imports) | Carbon-neutral imports of oil, methanol and methane are off by default; a scenario can allow them up to a sourced cap. |
| [F-SF-08-REQ-02](#f-sf-08-req-02--sourced-import-prices-and-the-effective-price) | Import prices are sourced, and the effective price including the CO2 credit is reported. |
| [F-SF-09-REQ-01](#f-sf-09-req-01--ammonia-is-counted-at-the-plant-gate-in-every-country) | Ammonia is counted at the plant gate in every country; there is no NH3 carrier, and Austrian ammonia is gas for industry. |
| [F-SF-09-REQ-02](#f-sf-09-req-02--co2-bound-in-urea) | The CO2 bound in urea and recovered beverage CO2 are exogenous terms of the carbon-flow table. |
| [F-SF-10-REQ-01](#f-sf-10-req-01--austrian-oil-use-validated-against-the-energiebilanz) | Austrian oil use per product and sector is validated against the Energiebilanz. |
| [F-SF-10-REQ-02](#f-sf-10-req-02--biofuel-consumption-in-austria-and-production-in-the-eu) | Biofuel consumption in Austria and biofuel production in the EU are validated. |
| [F-SF-10-REQ-03](#f-sf-10-req-03--austrian-methanol-and-ammonia-supply-validated) | Austrian methanol and ammonia supply is validated against trade and inventory data. |
| [F-SF-11-REQ-01](#f-sf-11-req-01--carbon-flow-table-for-synthetic-fuels-and-ccu) | Carbon flows through synthetic fuels and CCU are reported per horizon as a carbon-flow table, for Austria and the EU. |

## Introduction

This domain covers the carbon that PyPSA-AT moves between borders and between states:
atmosphere, `co2 stored`, `co2 sequestered`, carbon carriers (oil, methanol, synthetic methane)
and solid carbon. Its focus is carbon capture and utilisation (CCU). The domain makes these
carbon flows understandable and correct for synthetic fuels, and calibrates them to the 2025
base year. The model has no ammonia carrier (`sector.ammonia: false`): ammonia demand in every
country is counted at the plant gate as hydrogen for industry plus electricity, and in Austria
as the patched gate carriers of IN, where the LAT Nitrogen Linz plant is gas for industry
([F-IN-07-REQ-02](industry.md#f-in-07-req-02--ammonia-and-plants-with-on-site-reforming-are-counted-at-the-gate)). SF owns the CO2 bound in urea and the candidate EU-wide NH3 bus.

The domain does not book emissions. Booking rules, budgets and the ETS and effort-sharing
scopes belong to Carbon accounting (§4.14, `carbon-accounting.md`). This domain supplies the
flow structure and the base-year values that CA books.

Biomass conversion belongs to the domain of its output carrier. BM owns the biomass potentials,
the feedstock supply and the use of biomass as feedstock. SF owns the conversion to liquids and
methanol: biodiesel (FAME), HVO co-processing, bioethanol, BtL, biomass-to-methanol,
electrobiofuels and their CC variants. This covers brownfield, first years, cost provenance and
output ([F-SF-06-REQ-01](#f-sf-06-req-01--sourced-first-years-for-new-sf-capacity), [F-SF-07-REQ-03](#f-sf-07-req-03--austrian-liquid-biofuel-production-as-brownfield)). BioSNG, biogas upgrading and biomass to hydrogen are
BM's conversions ([F-BM-06-REQ-01](biomass.md#f-bm-06-req-01--biosng-and-biomass-to-hydrogen-start-in-a-configured-year)); GG owns the injection into the gas grid (§4.10), H2 the
hydrogen side (§4.11).

Current implementation (pypsa-at `main` @ `5a47e4a6`):

- `SKIPPED_PYPSA_DE_FUNCTIONS = ("unravel_carbonaceous_fuels", "unravel_gasbus")`
  (`mods/network/common.py:193`) turns both PyPSA-DE unravel functions into no-ops. So `EU oil`
  and `EU methanol` are the only supply buses for oil and methanol; only demand is regional
  (`regional_oil_demand`, `methanol.regional_methanol_demand`).
  `sector.regional_methanol_demand: true` (`config.at.yaml:89`) is a dead key: upstream reads it
  under `methanol:`.
- AT re-enables `electrobiofuels`, `biosng(_cc)`, the full `sector.methanol` block (including
  `methanol_to_kerosene` and all methanol-to-power types), `ammonia: "regional"` and
  `co2_network` (`config.at.yaml:89–128`). `biomass_to_liquid(_cc)` comes from
  `config.de.yaml:351–352`.
- The EAG constraints count Sabatier as green gas (`mods/constraints/eag.py:385`). The
  green-methanol constraint looks for an Austrian methanol bus, finds none and does nothing
  (`eag.py:703`). The national budget (`mods/constraints/co2_budget.py:15`) does not
  distinguish e-fuels.

Research checks before implementation:

- Replace the 2024 Energiebilanz values with the final 2025 balance (published 2026-10-30).
- Research check: fill URL and retrieval date for the Main sources marked —, done before
  implementation.

## Non-functional Requirements

### F-SF-11-REQ-01 — Carbon-flow table for synthetic fuels and CCU

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [M] [I] | [F-SF-11](../FEATURE-MAP.md#f-sf-11), [F-SF-02](../FEATURE-MAP.md#f-sf-02), [F-SF-05](../FEATURE-MAP.md#f-sf-05), [F-CC-08-REQ-04](co2-infrastructure.md#f-cc-08-req-04--the-austrian-co2-chain-is-reported-and-balances-per-horizon-and-partner), [F-CA-07-REQ-02](carbon-accounting.md#f-ca-07-req-02--booking-of-imported-exported-and-transit-co2), [F-CA-08-REQ-01](carbon-accounting.md#f-ca-08-req-01--emissions-reporting), [F-CA-01-REQ-11](carbon-accounting.md#f-ca-01-req-11--transfer-of-own-ets-removals-to-the-effort-sharing-balance), [F-WF-16](../FEATURE-MAP.md#f-wf-16) |

**User story.** As an AGGM modeller, I want one table per horizon that shows where the carbon
of synthetic fuels comes from and where it goes, so that I can explain CCU results without
rebuilding them from the network.

**Description.** The domain exists because the model moves carbon between countries and between
states.

The run reports one carbon balance per horizon, for Austria and for the EU. It lists every
source into `co2 stored`, every use of it, the CO2 pipeline flows, the carbon embedded in
synthetic methane, methanol, oil and NH3-derived urea, the CO2 uptake of biofuel production,
and the final fate: atmosphere, sequestration or solid carbon.

CA books these flows. One store schema serves three domains, with one owner per column. SF owns
the CCU use by origin and the carbon in synthetic fuels. CC owns capture, pipeline flows and
storage, and CC's full balance is the identity of the table ([F-CC-08-REQ-04](co2-infrastructure.md#f-cc-08-req-04--the-austrian-co2-chain-is-reported-and-balances-per-horizon-and-partner)). CA adds the
booking columns (credits, E, T, S) in [F-CA-08-REQ-01](carbon-accounting.md#f-ca-08-req-01--emissions-reporting). WF owns the store. DAC appears in the
table as CA's technology.

Physical flows and accounting entries are kept apart. Each capture technology physically
captures CO2, but in the model it books on `co2 atmosphere` in one of three ways:
- **Fossil or process carbon** (process emissions CC, the fossil share of waste CHP CC): the
  emission is avoided; nothing is withdrawn from the atmosphere.
- **Biogenic or other carbon-neutral carbon** (solid biomass CC, biogas CC, BtL CC, BioSNG CC):
  the model withdraws the carbon from `co2 atmosphere` as a credit. The credit offsets the later
  combustion of the carrier, so that the chain nets to zero; in reality nothing is removed from
  the air.
- **DAC:** the only physical removal from the atmosphere.

**Acceptance criteria.**
1. The statistics store holds per horizon, for Austria and the EU, in Mt CO2:
   - use per CCU technology (Sabatier, methanolisation, Fischer-Tropsch), plus urea and
     recovered beverage CO2 as exogenous terms ([F-SF-09-REQ-02](#f-sf-09-req-02--co2-bound-in-urea));
   - the carbon embedded in synthetic fuel output;
   - the CO2 uptake of biofuel production, one row per bio pathway (unsustainable bioliquids,
     bioethanol, biodiesel and HVO, BtL, biomass-to-methanol, electrobiofuels; [F-CA-06-REQ-02](carbon-accounting.md#f-ca-06-req-02--biogenic-fuels-beccs-dac-and-ccu-in-the-effort-sharing-balance) crit. 4);
   - the carbon of pyrolysis solid carbon.

   Capture per technology and origin, pipeline flows per partner and sequestration are CC's
   columns ([F-CC-08-REQ-04](co2-infrastructure.md#f-cc-08-req-04--the-austrian-co2-chain-is-reported-and-balances-per-horizon-and-partner)); the EU rows use the same columns. [T]
2. The table balances, for Austria and the EU, by the identity of [F-CC-08-REQ-04](co2-infrastructure.md#f-cc-08-req-04--the-austrian-co2-chain-is-reported-and-balances-per-horizon-and-partner) criterion 2,
   with the CCU use of criterion 1 as its CCU term. [T]
3. The accounting entries on `co2 atmosphere` are a separate part of the table: per technology
   the credit or avoided emission, and per chain the net effect after the combustion of the
   product (for example biogas CC: credit, capture, carbon in biomethane, emission at its
   combustion). Credits are never labelled as removals; only DAC is. [T] [I]
4. Every CCU flow is reported with its origin: Austrian capture, or imported CO2 by partner, split
   after the solve by the annual shares of the region's inflows. No constraint uses the origin. CA reads
   this column for its booking difference ([F-CA-07-REQ-02](carbon-accounting.md#f-ca-07-req-02--booking-of-imported-exported-and-transit-co2) criterion 3). [M]
5. The columns of this table, of [F-CC-08-REQ-04](co2-infrastructure.md#f-cc-08-req-04--the-austrian-co2-chain-is-reported-and-balances-per-horizon-and-partner) and of [F-CA-08-REQ-01](carbon-accounting.md#f-ca-08-req-01--emissions-reporting) are one schema in §7.5; a
   quantity appears once, in the column of its owner. [I]

**Benefit / effort.** Medium: it makes the base-year CCU flows checkable against reality.
Medium: the flows exist in the network; the work is the shared store schema (§7.5).

## Functional Requirements

### F-SF-01-REQ-01 — Free disposal of pyrolysis carbon as a documented MVP limitation

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [I] [M] | [F-SF-01](../FEATURE-MAP.md#f-sf-01), [F-CA-06-REQ-04](carbon-accounting.md#f-ca-06-req-04--booking-of-pyrolysis-carbon) |

**User story.** As an external researcher, I want to know that pyrolysis carbon leaves the
model without cost and how much it is, so that I do not read turquoise hydrogen as free of
emissions or costs.

**Description.** Methane pyrolysis is off by default and can be switched on for selected runs
([F-IN-03-REQ-01](industry.md#f-in-03-req-01--h2-for-industry-is-a-dedicated-bus-with-in-demand-and-h2-supply)). For the MVP, the pyrolysis Link keeps its current behaviour: the carbon leaves
the model without a carbon port, cost or bound, and the run reports it. A solid-carbon store with cost and bound, and
the use of the carbon as a steel feedstock, come after the MVP ([F-SF-03](../FEATURE-MAP.md#f-sf-03), *Candidates*).

Today `add_methane_pyrolysis_plasma` (`mods/network/h2.py:69`) adds a Link from gas to
`H2 for industry` that takes electricity and has no carbon port (:172–186). The `heat-output`
cost row is never read, and there are no tests.

The product is named **solid carbon (carbon black)**: it is of fossil origin, not biochar. The
EU carbon removal framework (Reg. (EU) 2024/3012; methodologies of 3 Feb 2026) has removal
categories for DACCS, BioCCS and biochar, but none for fossil solid carbon.

**Acceptance criteria.**
1. The documentation states:
   - that pyrolysis carbon is disposed of without cost or bound;
   - that it is fossil solid carbon, not biochar;
   - the stoichiometric amount per MWh of H2;
   - that the `heat-output` cost row is not used;
   - that runs with pyrolysis switched on overstate turquoise hydrogen, because disposal is free. [I]
2. The run reports the solid carbon per country and horizon, in Mt C and in Mt CO2 if it were
   oxidised. [M]

**Benefit / effort.** Low: it reports the bias toward pyrolysis outside Austria but does not remove it. Low: documentation and one reported
quantity.

### F-SF-01-REQ-02 — Sold share of pyrolysis carbon is correct or rejected

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] | [F-SF-01](../FEATURE-MAP.md#f-sf-01), [F-CA-06-REQ-04](carbon-accounting.md#f-ca-06-req-04--booking-of-pyrolysis-carbon) |

**User story.** As an AGGM modeller, I want a run that sells part of the pyrolysis carbon to stop at once, so
that a sensitivity run does not crash late or overstate revenue.

**Description.** Pyrolysis is switched by `mods.methane_pyrolysis` (`config.at.yaml:366–368`:
`plasma: true`, `utilization_share: 0.0`). The branch for `utilization_share > 0` is latent and
wrong:
- it reads a cost row that does not exist (`costs.at["CO2", "fuel"]`, `mods/network/h2.py:159`);
- it applies revenue per MWh of H2 to MWh of methane, overstating it by 1/η;
- it does not book the sold CO2.

Values above 0 are rejected when the configuration is validated, until the solid-carbon
candidate or [F-SF-03](../FEATURE-MAP.md#f-sf-03) defines a market.

**Acceptance criteria.**
1. With `utilization_share > 0`, the run stops when the configuration is validated, with a
   message naming this requirement. [T]

**Benefit / effort.** Low: the default is 0, so results do not change. Low: one validation check.

### F-SF-02-REQ-01 — Supply mix of the pooled buses and node balances of liquid fuels

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [M] [I] | [F-SF-02](../FEATURE-MAP.md#f-sf-02), [F-CA-06-REQ-02](carbon-accounting.md#f-ca-06-req-02--biogenic-fuels-beccs-dac-and-ccu-in-the-effort-sharing-balance), [F-CA-06-REQ-03](carbon-accounting.md#f-ca-06-req-03--imported-and-exported-e-fuels) |

**User story.** As an AGGM stakeholder (ÖNIP), I want to know what the oil and methanol pool
Austria draws from consists of (fossil, Austrian bio, European bio, synthetic, imported
carbon-neutral) and how much each node produces and consumes, so that I can judge renewable
shares and quota fulfilment without separate buses.

**Description.** Oil and methanol stay on one EU-wide copper-plate bus each (`EU oil`,
`EU methanol`); there are no new buses. The run reports the supply mix of each pooled bus per
horizon as annual energy shares per source, and per-carrier balances per node. Nothing is
attributed to Austrian consumption: the pooled bus carries a free cyclic Store, so a
per-consumer or per-snapshot share would reflect store dispatch, not supply. A national
attribution of renewable methanol or oil that the EU liquid pool cannot support is withheld.
Export at a node means production above consumption of the carrier; import the opposite.

Sources of the supply mix:
- fossil refining;
- fossil methanol ([F-SF-02-REQ-03](#f-sf-02-req-03--fossil-methanol-is-an-eu-wide-supply));
- unsustainable bioliquids;
- liquid biofuels, by producing country (Austria or other);
- electrobiofuels;
- biomass to liquid;
- Fischer-Tropsch, methanolisation and biomass-to-methanol, by producing country;
- carbon-neutral import.

The report serves:
- the zero-rating sensitivities of CA ([F-CA-06-REQ-02](carbon-accounting.md#f-ca-06-req-02--biogenic-fuels-beccs-dac-and-ccu-in-the-effort-sharing-balance) criterion 5, [F-CA-06-REQ-03](carbon-accounting.md#f-ca-06-req-03--imported-and-exported-e-fuels) criterion 2),
  which use the import share of the pooled bus from the reference run. By default CA counts
  Austrian combustion of imported RFNBO as fossil, with the credit on the EU-named import Links,
  and keeps the credit at production for Austrian bio and e-fuels exported into the pooled buses
  ([F-CA-06-REQ-03](carbon-accounting.md#f-ca-06-req-03--imported-and-exported-e-fuels));
- the question whether Austrian biofuel offsets effort-sharing emissions: it does so only
  through the transfer T ([F-CA-01-REQ-11](carbon-accounting.md#f-ca-01-req-11--transfer-of-own-ets-removals-to-the-effort-sharing-balance)), and SF adds no bus for it;
- synthetic oil produced in one region and burned in another, which the node
  balances answer (closed by this requirement).

**Acceptance criteria.**
1. Per horizon, the supply mix of `EU oil` and `EU methanol` is reported by source, as annual
   energies that sum to the bus supply. [T]
2. The CA sensitivities use the same supply-mix shares, taken from the reference run of the
   same horizon; one function serves both. [T]
3. Per horizon, node and carrier, production and consumption of oil and methanol are reported;
   export is production above consumption, import the opposite. [M]
4. No new store table is needed: the supply mix is the supply per carrier on the EU bus, the
   node balances are supply and withdrawal per location in the existing yearly tables. [I]

**Depends on.** Research check: a justified national attribution of renewable methanol within
the EU liquid-pool boundary, done before implementation.

**Benefit / effort.** Medium: it makes the renewable shares and the biofuel validation of
[F-SF-10-REQ-02](#f-sf-10-req-02--biofuel-consumption-in-austria-and-production-in-the-eu) possible with the existing topology. Low: statistics that exist, read per bus and node.

### F-SF-02-REQ-02 — Use of synthetic and bio fuels per purpose

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [M] | [F-SF-02](../FEATURE-MAP.md#f-sf-02), [F-SF-04](../FEATURE-MAP.md#f-sf-04), [F-TR-02](../FEATURE-MAP.md#f-tr-02), [F-IN-01](../FEATURE-MAP.md#f-in-01) |

**User story.** As an AGGM stakeholder (management), I want to see for which purposes the model
uses synthetic and bio fuels in each horizon, and whether that matches their real-world purpose,
so that results are not driven by uses nobody plans.

**Description.** Mixing of fossil, bio and synthetic liquids is decided by cost; there are no
blend walls. The run reports the non-fossil volume per use: land transport, aviation, shipping,
naphtha and other industry, agriculture, buildings, power and heat.

The documentation states the intended purposes per carrier from current policy:
- **Synthetic kerosene and SAF** for aviation (ReFuelEU Aviation, Reg. (EU) 2023/2405 Annex I; RG
  lists the shares among its candidates).
- **Methanol and ammonia** for shipping (FuelEU Maritime, Reg. (EU) 2023/1805) and for chemicals.
- **Liquid biofuels** for road transport (Kraftstoffverordnung 2012; RED III, Dir. (EU)
  2023/2413, Art. 25).

**Acceptance criteria.**
1. Per horizon, the store holds the volume of oil and methanol per use for Austria and the EU,
   with the supply mix of [F-SF-02-REQ-01](#f-sf-02-req-01--supply-mix-of-the-pooled-buses-and-node-balances-of-liquid-fuels) next to it. [M]
2. A use outside the documented intended purposes above the threshold VC sets before looking
   ([F-VC-05-REQ-02](validation-calibration.md#f-vc-05-req-02--default-tolerances-per-kind-of-check)) is reported as a finding. Candidates for that today:
   - methanol-to-power capacity built without use; methanol-to-power stays enabled with first year 2030
     ([F-SF-06-REQ-01](#f-sf-06-req-01--sourced-first-years-for-new-sf-capacity));
   - more non-fossil oil in the EU pool than aviation, shipping and industry use, so that the rest
     burns in land transport or heating; measured for the EU, because pool shares are not attributed
     to Austria. [M]
3. The volumes that RG quotas need are measurable as energy shares by source and use; RG
   applies the multipliers and denominators of the directive it enforces. References,
   labelled as RED shares and not as targets: Eurostat `nrg_ind_ren` REN_TRA, AT 14.59 % in
   2024; SAF and synthetic shares in aviation, EASA 2024, SAF 0.60 %, synthetic 0. [M]

**Benefit / effort.** Medium: it detects unintended fuel uses and makes quotas checkable.
Medium: a mapping of every liquid-fuel consumer to a use, on top of
[F-SF-02-REQ-01](#f-sf-02-req-01--supply-mix-of-the-pooled-buses-and-node-balances-of-liquid-fuels).

### F-SF-02-REQ-03 — Fossil methanol is an EU-wide supply

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| EU | MUST | [T] [I] | [F-SF-02](../FEATURE-MAP.md#f-sf-02), [F-SF-05](../FEATURE-MAP.md#f-sf-05), [F-TC-09](../FEATURE-MAP.md#f-tc-09), [F-CA-06](../FEATURE-MAP.md#f-ca-06) |

**User story.** As an AGGM modeller, I want methanol demand to be met by fossil methanol where that
is cheaper, as today, so that the base year solves without plants that do not exist.

**Description.** Methanol is made from natural gas and traded worldwide today. With no new methanol
plants in 2025 and carbon-neutral imports off, the model has no methanol source. A fossil supply on
`EU methanol` closes the gap in every horizon, without a volume limit. It is not a carbon-neutral
import: it carries no CO2 credit, and its carbon counts as fossil where the methanol is used. The
price is a record of the cost files and higher than the fossil oil price of the same horizon.

**Acceptance criteria.**
1. In every horizon `EU methanol` has one fossil supply; the default configuration solves in 2025
   with every synthetic methanol plant beyond the existing ones absent. [T]
2. The price per horizon names its source and currency year and is above the fossil oil price per
   MWh. [T] [I]
3. The CO2 of fossil methanol is booked once, as fossil, and the supply takes no CO2 from
   `co2 atmosphere`. [T]

**Depends on.** Research check: a sourced fossil methanol price per horizon, done before
implementation.

**Benefit / effort.** High: without it methanol demand has no supply in 2025. Low: one generator on
an existing bus and one price.

### F-SF-03-REQ-01 — Solid carbon as a steel feedstock (post-MVP)

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MAY | [T] [I] | [F-SF-03](../FEATURE-MAP.md#f-sf-03), [F-SF-01](../FEATURE-MAP.md#f-sf-01), [F-IN-04](../FEATURE-MAP.md#f-in-04) |

**User story.** As an external researcher, I want solid carbon from pyrolysis to compete with
other carbon sources of steel making once steel routes are endogenous, so that its value is
modelled, not assumed.

**Description.** Not needed for the MVP. Once endogenous steel routes exist ([F-IN-04](../FEATURE-MAP.md#f-in-04)),
solid carbon from pyrolysis is tracked as a carrier and can be redistributed to steel processes
that need carbon. Carbon not used there goes to the solid-carbon store (*Candidates*).

**Acceptance criteria.**
1. When [F-IN-04](../FEATURE-MAP.md#f-in-04) is active, pyrolysis solid carbon enters a carrier that steel routes can
   withdraw, and the balance closes per horizon. [T]
2. CA books the carbon per [F-CA-06-REQ-04](carbon-accounting.md#f-ca-06-req-04--booking-of-pyrolysis-carbon) by its final use. [I]

**Benefit / effort.** Medium: it values pyrolysis carbon in EU steel making once
[F-IN-04](../FEATURE-MAP.md#f-in-04) exists. Medium: a new carrier, coupled to IN.

### F-SF-04-REQ-01 — Ethanol mixed into oil

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [V] | [F-SF-04](../FEATURE-MAP.md#f-sf-04), [F-SF-07-REQ-03](#f-sf-07-req-03--austrian-liquid-biofuel-production-as-brownfield), [F-SF-02-REQ-01](#f-sf-02-req-01--supply-mix-of-the-pooled-buses-and-node-balances-of-liquid-fuels), [F-TR-02](../FEATURE-MAP.md#f-tr-02) |

**User story.** As an AGGM modeller, I want Austrian bioethanol to be in the model without a new
carrier, so that its production and blending are counted without adding complexity.

**Description.** Ethanol has no bus carrier of its own. It is mixed into the fossil oil bus,
which is `EU oil` because there are no separate buses.
- **Production** is SF's brownfield ([F-SF-07-REQ-03](#f-sf-07-req-03--austrian-liquid-biofuel-production-as-brownfield)).
- **Energy** is counted at the lower heating value.
- **Uses.** Blending in petrol is the only modelled use. Ethanol-to-jet and chemical use are
  candidates. Synthetic ethanol is a non-goal.

**Acceptance criteria.**
1. No bus carrier `ethanol` exists; Austrian bioethanol production feeds `EU oil`. [T]
2. The supply mix of [F-SF-02-REQ-01](#f-sf-02-req-01--supply-mix-of-the-pooled-buses-and-node-balances-of-liquid-fuels) shows bioethanol as its own source. [T]
3. Austrian bioethanol production is compared with the Energiebilanz 2024 production of
   bioethanol. [V]

**Benefit / effort.** Medium: it counts a real Austrian fuel in the transport sector. Low: a
mapping, once [F-SF-07-REQ-03](#f-sf-07-req-03--austrian-liquid-biofuel-production-as-brownfield) exists.

### F-SF-05-REQ-01 — No synthetic-fuel or CCU plants in 2025 beyond existing ones

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] | [F-SF-05](../FEATURE-MAP.md#f-sf-05), [F-SF-06](../FEATURE-MAP.md#f-sf-06), [F-SF-07](../FEATURE-MAP.md#f-sf-07), [F-TC-10-REQ-01](technology-costs.md#f-tc-10-req-01--in-the-base-year-austrian-capacity-is-exogenous), [F-TC-13](../FEATURE-MAP.md#f-tc-13), [F-GG-17-REQ-01](gasgrid.md#f-gg-17-req-01--no-gas-demand-in-regions-without-a-gas-grid), [F-H2-04](../FEATURE-MAP.md#f-h2-04) |

**User story.** As an AGGM stakeholder (management), I want the 2025 base year to contain only
synthetic-fuel plants that exist, so that the base-year gas and hydrogen balances are credible.

**Description.** In the base year only existing plants run. New capacity in 2025 is not allowed
for these technologies:
- Sabatier;
- methanolisation;
- Fischer-Tropsch;
- methane pyrolysis;
- methanol-to-kerosene;
- methanol-to-power;
- ammonia cracking;
- BtL, biomass-to-methanol and electrobiofuels, with their CC variants.

Haber-Bosch does not exist in any horizon ([F-SF-09-REQ-01](#f-sf-09-req-01--ammonia-is-counted-at-the-plant-gate-in-every-country)).

Two mechanisms enforce this. A technology with a brownfield vintage ([F-SF-07-REQ-01](#f-sf-07-req-01--existing-sf-plants-as-brownfield),
[F-SF-07-REQ-03](#f-sf-07-req-03--austrian-liquid-biofuel-production-as-brownfield)) is fixed to that capacity in 2025 and may build out from the
next horizon. A technology without any plant gets no new capacity before its first year in
`first_technology_occurrence` ([F-SF-06-REQ-01](#f-sf-06-req-01--sourced-first-years-for-new-sf-capacity)). A technology is never in both groups.

Outside Austria this rule is a named exception to [F-TC-10-REQ-01](technology-costs.md#f-tc-10-req-01--in-the-base-year-austrian-capacity-is-exogenous), which lets the base year
expand up to the TYNDP corridor: the technologies listed above get no new capacity in 2025 in
any country.

BioSNG and solid biomass to hydrogen belong to BM, and DAC to CA
([F-CA-02-REQ-02](carbon-accounting.md#f-ca-02-req-02--cdr-options-outside-austria) gives it a first year).

No Austrian Sabatier plant exists (none found, 2026-10-19). The real EU output is tens of kt/a (Kassø 42 kt/a, INERATEC 2.5 kt/a, Audi
Werlte about 1 kt/a CH4; operator sources).

**Acceptance criteria.**
1. In 2025, new capacity of every technology listed above is zero; brownfield technologies run
   at their existing capacity (not extendable in 2025), the others do not exist. [T]
2. The rule is a configuration default and can be lifted in a sensitivity. [T]

**Benefit / effort.** High: the 2025 Sabatier loop distorts the Austrian gas balance by about
20 TWh. Low: first years ([F-SF-06-REQ-01](#f-sf-06-req-01--sourced-first-years-for-new-sf-capacity)) plus a base-year rule for brownfield technologies.

### F-SF-05-REQ-02 — CO2 capture and CCU in Austria in 2025 at the level of reality

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [V] | [F-SF-05](../FEATURE-MAP.md#f-sf-05), [F-SF-11-REQ-01](#f-sf-11-req-01--carbon-flow-table-for-synthetic-fuels-and-ccu), [F-CA-01-REQ-07](carbon-accounting.md#f-ca-01-req-07--2025-is-a-calibrated-base-year), [F-CA-07-REQ-01](carbon-accounting.md#f-ca-07-req-01--cross-border-co2-transport-export-import-and-transit), [F-CA-02](../FEATURE-MAP.md#f-ca-02), [F-IN-04](../FEATURE-MAP.md#f-in-04), [F-BM-01](../FEATURE-MAP.md#f-bm-01), [F-SF-09-REQ-02](#f-sf-09-req-02--co2-bound-in-urea) |

**User story.** As an external researcher, I want the 2025 CO2 flows through capture and CCU in
Austria to match reality, so that the base year does not move emissions abroad through CO2
pipelines that do not exist.

**Description.** Base-year calibration of the CO2 flows through synthetic-fuel production is in
scope of this domain; booking is not. In 2024 Austria had no CCS (UBA NID 2026: "not
occurring"). Its CCU was small:

| Use | Amount | Source |
|---|---|---|
| CO2 bound in urea | about 0.245 Mt | derived: 334,144 t urea × 0.733 t CO2/t, UBA NID 2026 |
| Beverage and industrial CO2 from the Pischelsdorf bioethanol plant | design above 0.1 Mt/a, actual output not published | AGRANA 2010, company source |

There were no cross-border CO2 pipelines. The model may not produce large capture or CCU flows
in the base year.

Who owns what:
- The capture technologies belong to their sectors: process emissions CC and solid biomass for
  industry CC to IN, waste CHP CC to PP, biogas CC to BM.
- In 2025, CA owns the capture total and the zero-pipeline criterion ([F-CA-01-REQ-07](carbon-accounting.md#f-ca-01-req-07--2025-is-a-calibrated-base-year) crit. 3
  and 4) and the EU-wide calibration bound: capture per country is at most the statistical
  captured CO2 of the latest year, with the source CA names ([F-CA-01-REQ-07](carbon-accounting.md#f-ca-01-req-07--2025-is-a-calibrated-base-year) crit. 5). CC owns the
  capture capacity ([F-CC-07-REQ-01](co2-infrastructure.md#f-cc-07-req-01--base-year-capture-capacity-comes-from-sourced-input)). SF owns the CCU breakdown.
- CO2 pipelines and storage belong to CC (§4.20); CA books them.
- SF owns the comparison of physical flows.

2025 carbon flows in Austria, physical flows (Mt CO2). The column "Model booking" shows how
the model books each flow on `co2 atmosphere`; it is not compared with reality.

| Flow | Carbon origin | Model booking on `co2 atmosphere` | Reality (latest year) | Source |
|---|---|---|---|---|
| Process emissions CC → `co2 stored` | fossil / process | avoided emission | 0 | UBA NID 2026: CCS not occurring; no industrial capture plant |
| Waste CHP CC | waste (mostly fossil) | avoided emission | 0 | same |
| Solid biomass for industry CC | biogenic | credit | 0 | same |
| Biogas to gas CC | biogenic | credit | 0 | same |
| DAC (CA's technology) | atmosphere | physical removal | 0 | none found |
| CO2 recovered for urea (LAT Nitrogen Linz) | fossil (natural gas) | exogenous term ([F-SF-09-REQ-02](#f-sf-09-req-02--co2-bound-in-urea)) | about 0.245 | derived: 334,144 t urea × 0.733 t CO2/t, UBA NID 2026 (2024) |
| Beverage and industrial CO2 (Pischelsdorf) | biogenic | exogenous term ([F-SF-09-REQ-02](#f-sf-09-req-02--co2-bound-in-urea)) | ≤ 0.1 (design capacity) | AGRANA 2010 |
| **Physical capture total** | | | **about 0.25–0.35** | derived |
| Sabatier (CO2 → CH4) | from `co2 stored` | carbon returns at combustion of the methane | 0 (no plant; Underground Sun Conversion is a research site) | RAG, no 2024–26 status found |
| Methanolisation / Fischer-Tropsch | from `co2 stored` | — | 0 / 0 | none found |
| CO2 pipeline net export | | — | 0 | no cross-border CO2 pipeline |
| Sequestration | | — | 0 | UBA NID 2026 |
| Ammonia process CO2 (2.B.1, net of urea recovery) | fossil | emission | 0.309 | UBA NID 2026 |
| Refinery (1.A.1.b) | fossil | emission | 2.62 (2024) | UBA NID 2026, Table 33 |

In the inventory, the CO2 recovered for urea is subtracted from ammonia production (2.B.1) and
counted where the urea is applied (3.H, UBA NID 2026).

**Acceptance criteria.**
1. In 2025, the CCU uses in Austria are at most the reality values: urea about 0.245 Mt and
   recovered beverage CO2 at most 0.1 Mt, both exogenous terms ([F-SF-09-REQ-02](#f-sf-09-req-02--co2-bound-in-urea)), Sabatier, methanolisation and
   Fischer-Tropsch 0, within the §9.4 tolerance. The capture total is [F-CA-01-REQ-07](carbon-accounting.md#f-ca-01-req-07--2025-is-a-calibrated-base-year) crit. 3. [V]
2. The 2025 carbon-flow table of [F-SF-11-REQ-01](#f-sf-11-req-01--carbon-flow-table-for-synthetic-fuels-and-ccu) is set next to the reality values of the table
   in the description. Only physical flows are compared. The model's credits on
   `co2 atmosphere` are shown for explanation and have no reality counterpart; the inventory
   does not count biogenic CO2 as a removal unless it is stored. [V]

**Benefit / effort.** High: without it the 2025 AT balance contains CO2 flows that do
not exist. Medium: the reality values and exogenous terms for the comparison; the capture
calibration itself is IN, HT, BM and CA work.

### F-SF-06-REQ-01 — Sourced first years for new SF capacity

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [I] | [F-SF-06](../FEATURE-MAP.md#f-sf-06), [F-TC-13](../FEATURE-MAP.md#f-tc-13) |

**User story.** As an AGGM modeller, I want every SF technology to be buildable only from a
sourced year, so that the model does not rely on technologies before they can exist.

**Description.** SF supplies the years with sources; TC owns the mechanism
(`first_technology_occurrence`, [F-TC-13](../FEATURE-MAP.md#f-tc-13)). Today `config.at.yaml:64–70` holds only
`H2 pipeline retrofitted: 2030`; no SF technology has a first year. The bio-based liquid and
methanol technologies are SF's; their default first year is 2030. DAC is CA's
([F-CA-02-REQ-02](carbon-accounting.md#f-ca-02-req-02--cdr-options-outside-austria)).

The mechanism allows no new capacity of a listed technology before its year; existing capacity
stays ([F-TC-13-REQ-01](technology-costs.md#f-tc-13-req-01--first-appearance-years-per-technology-with-source)). Today's implementation removes every component of a carrier in horizons
before its year (`scripts/pypsa-de/modify_prenetwork.py:17-28`), brownfield included. The
first-year list holds only technologies without any plant in the model, so that each
technology follows one rule. A technology with a brownfield vintage ([F-SF-07-REQ-01](#f-sf-07-req-01--existing-sf-plants-as-brownfield),
[F-SF-07-REQ-03](#f-sf-07-req-03--austrian-liquid-biofuel-production-as-brownfield)) is not listed: it is fixed to its capacity in 2025 and may build
out from the next horizon ([F-SF-05-REQ-01](#f-sf-05-req-01--no-synthetic-fuel-or-ccu-plants-in-2025-beyond-existing-ones)). Whether
Sabatier, methanolisation and Fischer-Tropsch are listed depends on the size threshold of
[F-SF-07-REQ-01](#f-sf-07-req-01--existing-sf-plants-as-brownfield): above it, the EU plants are brownfield and the base-year rule applies; below it,
the first year applies.

Defaults; 2030 applies where no source gives another year:

| Technology | Evidence (retrieved 2026-10-19) | First horizon |
|---|---|---|
| Sabatier / methanation | Audi Werlte 6 MW since 2013 (operator); no AT plant | 2030, or base-year rule if Werlte is brownfield |
| Methanolisation (e-methanol) | Kassø 42 kt/a since 2025 (operator) | 2030, or base-year rule if Kassø is brownfield |
| Fischer-Tropsch | INERATEC ERA ONE 2.5 kt/a since 2025 (operator); Norsk e-Fuel without FID | 2030, or base-year rule if INERATEC is brownfield |
| Methane pyrolysis (plasma) | no EU commercial plant; Monolith (US) 2020/21; BASF test plant; cost rows only from 2030 (DEA Renewable Fuels sheet 104, `data/custom_costs.csv:14–58`), so pyrolysis does not exist in 2025; off by default | 2030 |
| Methanol-to-kerosene | no plant found | 2030 |
| Methanol-to-power | no plant found; enabled | 2030 |
| Ammonia cracking | no commercial plant found; absent while there is no NH3 carrier ([F-SF-09-REQ-01](#f-sf-09-req-01--ammonia-is-counted-at-the-plant-gate-in-every-country)) | 2030 |
| BtL and BtL CC | no Austrian brownfield; cost row DEA RF 85 (technology-data v0.15.0) | 2030 |
| Biomass-to-methanol and its CC variant | no Austrian brownfield; cost row DEA RF 97 | 2030 |
| Electrobiofuels | no investment row in technology-data; upstream derives the capital cost from the BtL and Fischer-Tropsch rows (`prepare_sector_network.py:4589-4595`); cost flagged for TC review ([F-SF-06-REQ-02](#f-sf-06-req-02--provenance-of-cost-and-efficiency-data)) | 2030, like BtL |

**Acceptance criteria.**
1. Every technology in the table has a first year in the configuration or is marked as a
   brownfield technology under the base-year rule, with its source in the documentation. [I]
2. A technology with a brownfield vintage that is also in the first-year list fails
   configuration validation with a message naming this requirement. [T]

**Benefit / effort.** High: it removes the 2025 Sabatier, SMR-to-methane and methanol-to-power
artefacts that move the Austrian gas balance. Low: data only; the mechanism is
[F-TC-13](../FEATURE-MAP.md#f-tc-13).

### F-SF-06-REQ-02 — Provenance of cost and efficiency data

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | SHOULD | [I] | [F-SF-06](../FEATURE-MAP.md#f-sf-06), [F-TC-02](../FEATURE-MAP.md#f-tc-02), [F-TC-03](../FEATURE-MAP.md#f-tc-03), [F-TC-06](../FEATURE-MAP.md#f-tc-06) |

**User story.** As an upstream contributor, I want every SF technology's cost and efficiency
rows to name their source, version and currency year, so that results can be traced and updated.

**Description.** For each technology, the documentation lists the source of investment, FOM,
VOM, lifetime and efficiencies, and whether a custom file overrides technology-data. The
technologies are Sabatier, methanolisation, Fischer-Tropsch, electrobiofuels, BtL, methane
pyrolysis, methanol-to-kerosene and methanol-to-power (DAC is
CA's). Cost values belong to TC (§4.16), which holds every cost record in 2025 €
([F-TC-06-REQ-02](technology-costs.md#f-tc-06-req-02--all-cost-records-are-on-2025-)); SF checks that the implementation matches the source.

Known items:
- The Fischer-Tropsch efficiency comes from technology-data v0.16.0. PyPSA-DE dropped its own
  override (0.653 in 2020 to 0.754 in 2050), because technology-data now has the right value.
- The pyrolysis rows come from DEA sheet 104, a chapter that the DEA update of 02/2026 removed.
  TC re-checks the pyrolysis cost source ([F-TC-02-REQ-02](technology-costs.md#f-tc-02-req-02--methane-pyrolysis-costs-come-from-a-current-source)).
- The electrobiofuels row has no investment cost in technology-data; upstream builds the Link's
  capital cost from the BtL and Fischer-Tropsch rows (`prepare_sector_network.py:4589-4595`).
  The result may not be trustworthy; TC reviews it ([F-TC-02-REQ-03](technology-costs.md#f-tc-02-req-03--electrobiofuel-investment-costs-are-reviewed)).

**Acceptance criteria.**
1. A table in the documentation names source, version, currency year and override per
   technology and parameter. [I]
2. Every override carries a reason and an upstream issue if the upstream value is wrong. [I]

**Depends on.** [F-TC-02-REQ-02](technology-costs.md#f-tc-02-req-02--methane-pyrolysis-costs-come-from-a-current-source), [F-TC-02-REQ-03](technology-costs.md#f-tc-02-req-03--electrobiofuel-investment-costs-are-reviewed).

**Benefit / effort.** Low: traceability of the cost data; changed values are TC's. Medium: desk
work for eight technologies and their parameters.

### F-SF-07-REQ-01 — Existing SF plants as brownfield

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [V] [I] | [F-SF-07](../FEATURE-MAP.md#f-sf-07), [F-SF-05-REQ-01](#f-sf-05-req-01--no-synthetic-fuel-or-ccu-plants-in-2025-beyond-existing-ones), [F-SF-09-REQ-01](#f-sf-09-req-01--ammonia-is-counted-at-the-plant-gate-in-every-country), [F-SF-07-REQ-03](#f-sf-07-req-03--austrian-liquid-biofuel-production-as-brownfield), [F-H2-04](../FEATURE-MAP.md#f-h2-04), [F-DA-02](../FEATURE-MAP.md#f-da-02) |

**User story.** As an AGGM modeller, I want existing synthetic-fuel and CCU plants to be in the
model with their real capacity, so that the base year and early horizons start from what
exists.

**Description.** Existing assets are added from sources:
- **Austria.** LAT Nitrogen Linz is no SF brownfield: it is gas for industry at the plant gate
  ([F-IN-07-REQ-02](industry.md#f-in-07-req-02--ammonia-and-plants-with-on-site-reforming-are-counted-at-the-gate), [F-SF-09-REQ-01](#f-sf-09-req-01--ammonia-is-counted-at-the-plant-gate-in-every-country)). The upstream `data/ammonia_plants.csv` row "LAT
  Nitrogen Linz GmbH, 1,500 kt/a" has no source and is 3.9 times the 2024 production; it is
  corrected and sent upstream, because upstream reads the file outside the NH3 carrier. There is no operating Austrian e-methanol, e-fuel or methanation
  plant (checked 2026-10-19). Projects such as AustroCel/Verbund Hallein e-methanol (no FID),
  C2PAT and Lafarge Mannersdorf CCUS enter only through the project register
  ([F-SC-06](../FEATURE-MAP.md#f-sc-06)) when committed; SF maintains the e-fuel and CCU plant rows of that list, CC (§4.20)
  the pipeline and storage rows.
- **EU.**
  - Operating e-methanol, Fischer-Tropsch and methanation plants above a size threshold, from the
    IEA Hydrogen Production and Infrastructure Projects Database (18 Jun 2026). A plant above the
    threshold makes its technology a brownfield technology under the base-year rule of
    [F-SF-05-REQ-01](#f-sf-05-req-01--no-synthetic-fuel-or-ccu-plants-in-2025-beyond-existing-ones) and [F-SF-06-REQ-01](#f-sf-06-req-01--sourced-first-years-for-new-sf-capacity). Until the threshold is set, no EU plant is
    brownfield and every technology follows its first year.
  - EU ammonia plants are not brownfield: there is no NH3 carrier ([F-SF-09-REQ-01](#f-sf-09-req-01--ammonia-is-counted-at-the-plant-gate-in-every-country)).
- Austrian liquid biofuel plants are [F-SF-07-REQ-03](#f-sf-07-req-03--austrian-liquid-biofuel-production-as-brownfield); Schwechat electrolysis is H2's ([F-H2-04](../FEATURE-MAP.md#f-h2-04)).

**Acceptance criteria.**
1. Every brownfield plant has capacity, commissioning year, location and source. [I]
2. Plants run in 2025 within their capacity and age out by their lifetime. [V]
3. The size threshold and the dataset version are stated. [I]
4. The LAT Nitrogen Linz row of `data/ammonia_plants.csv` carries a sourced capacity, and the
   correction is filed upstream. [I]
5. Committed e-fuel and CCU projects are rows of the [F-SC-06](../FEATURE-MAP.md#f-sc-06) project register with their FID
   status, maintained by SF. [I]

**Depends on.** Research check: a sourced size threshold for EU synthetic-fuel plants in the
IEA database, done before implementation.

**Benefit / effort.** Medium: small volumes outside Austria, but they set the base year. Medium:
processing the IEA database and the plant rows.

### F-SF-07-REQ-02 — Configurable regional potentials for new SF capacity

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | SHOULD | [T] [I] | [F-SF-07](../FEATURE-MAP.md#f-sf-07), [F-SC-02](../FEATURE-MAP.md#f-sc-02), [F-OT-01-REQ-02](opentyndp.md#f-ot-01-req-02--technologies-with-a-corridor) |

**User story.** As an AGGM modeller, I want new synthetic-fuel capacity to be bounded per region
by a configurable potential, so that the model cannot place unlimited plants at one node.

**Description.** New capacity follows the cost data. There is no default regional bound: a
bound per region and horizon is optional configuration. Only Germany has caps today
(`config.de.yaml:509`, `:516`, methanolisation 5.7 GW, Fischer-Tropsch 2.5 GW); they stay
([F-EQ-11-REQ-02](engineering.md#f-eq-11-req-02--every-pypsa-de-feature-has-a-keep-or-drop-record)).

No EU dataset of PtX potentials was found; the Fraunhofer IEE PtX-Atlas covers only countries
outside the EEA, has an unclear licence and is not used. CO2 point sources from the EEA
Industrial Reporting database and the EUTL are an optional bound for CCU siting.

Outside Austria, e-fuels and synthetic methane get a TYNDP corridor where TYNDP reports them
per country (Hydrogen, P2G and SRES files), through the corridor mechanism of OT
([F-OT-01-REQ-02](opentyndp.md#f-ot-01-req-02--technologies-with-a-corridor)); e-kerosene and e-diesel get none because TYNDP does not report them.

**Acceptance criteria.**
1. Every SF technology accepts an optional capacity bound per region and horizon, through the
   unified corridor register of SC ([F-SC-02-REQ-01](solve-constraints.md#f-sc-02-req-01--one-corridor-register)) or, until that register exists, a
   configuration bound. [T]
2. Without values, a technology is bounded only by its first year and costs; no unsourced
   defaults ship. [I]
3. With the option on, CCU capacity per region is bounded by the CO2 point sources of the EEA
   Industrial Reporting database and the EUTL in that region. [T]
4. Where TYNDP reports e-fuels or synthetic methane per country, the technology carries the
   TYNDP corridor in that country. [T]

**Benefit / effort.** Medium: the TYNDP corridors bound synthetic-fuel siting outside Austria.
Medium: the mechanism exists; the TYNDP and point-source values need processing.

### F-SF-07-REQ-03 — Austrian liquid biofuel production as brownfield

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [T] [V] [I] | [F-SF-07](../FEATURE-MAP.md#f-sf-07), [F-SF-04-REQ-01](#f-sf-04-req-01--ethanol-mixed-into-oil), [F-SF-02-REQ-01](#f-sf-02-req-01--supply-mix-of-the-pooled-buses-and-node-balances-of-liquid-fuels), [F-SF-10-REQ-02](#f-sf-10-req-02--biofuel-consumption-in-austria-and-production-in-the-eu), [F-TR-02](../FEATURE-MAP.md#f-tr-02), [F-CA-06-REQ-02](carbon-accounting.md#f-ca-06-req-02--biogenic-fuels-beccs-dac-and-ccu-in-the-effort-sharing-balance), [F-RE-01](../FEATURE-MAP.md#f-re-01), [F-BM-03](../FEATURE-MAP.md#f-bm-03) |

**User story.** As an AGGM modeller, I want Austria's biodiesel, HVO and bioethanol production
to be existing plants with their real output, so that liquid biofuels in transport rest on the
Austrian industry and not on a forced upstream supply.

**Description.** Austria produces
biodiesel (FAME) in 7 plants, co-processes HVO at the Schwechat refinery and produces bioethanol
in Pischelsdorf (about 200,000 t/a capacity) and Hallein (about 27,000 t/a from spent sulphite
liquor) (BMIMI, *Erneuerbare Kraftstoffe und Energieträger im Verkehrssektor in Österreich
2025*, data year 2024). Upstream instead forces an `unsustainable bioliquids` supply into oil. BM supplies the feedstock and RE its
potentials; SF owns the plants and their output.

The plants are brownfield at their 2024 output until the end of their lifetime. New capacity is
extendable from 2030 under the base-year rule of [F-SF-05-REQ-01](#f-sf-05-req-01--no-synthetic-fuel-or-ccu-plants-in-2025-beyond-existing-ones). Crop and oil feedstock is a
sourced supply from BM, with an import option.

**Acceptance criteria.**
1. Austrian biodiesel, HVO co-processing and bioethanol production exist as brownfield
   conversion with the Energiebilanz 2024 output as target (biodiesel 9,657 TJ, bioethanol
   4,425 TJ; HVO co-processing from the BMIMI 2025 tonnes at the stated heating value until
   an Energiebilanz value is found), within the §9.4 tolerance. The BMIMI 2025 tonnes of FAME
   (294,975 t) and bioethanol (187,931 t) are plausibility only: they imply 32.7 GJ/t FAME and
   23.5 GJ/t ethanol against LHVs of 37.2 and 26.8 GJ/t. HVO co-processing was 27,998 t. The
   file states the heating values the model uses. [V]
2. In Austria the forced `unsustainable bioliquids` supply is replaced by this production, so
   that no liquid biofuel is counted twice. [T]
3. The plants draw their feedstock (vegetable oils, used cooking oil, cereals, sugar beet, spent
   liquor) from BM's sourced feedstock supply or from an import option. [I]
4. The brownfield plants run until the end of their lifetime and age out then; new capacity
   is extendable from 2030. [T]
5. The biodiesel conversion takes methanol from `EU methanol` as a second input at the
   stoichiometric rate (about 0.1 t per t FAME, about 30 kt/a or 0.17 TWh for Austria). [T]

**Depends on.** Research check: the Austrian HVO co-processing output in TJ from the
Energiebilanz 2024, done before implementation.

**Benefit / effort.** Medium: Austrian transport biofuels rest on real plants and compete for
crops. Medium: a new brownfield and a feedstock interface with BM.

### F-SF-08-REQ-01 — Volume limits for carbon-neutral imports

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| EU | MUST | [T] [M] [V] | [F-SF-08](../FEATURE-MAP.md#f-sf-08), [F-TC-04](../FEATURE-MAP.md#f-tc-04), [F-H2-01](../FEATURE-MAP.md#f-h2-01), [F-VC-07](../FEATURE-MAP.md#f-vc-07), [F-GG-05](../FEATURE-MAP.md#f-gg-05), [F-SF-10-REQ-02](#f-sf-10-req-02--biofuel-consumption-in-austria-and-production-in-the-eu) |

**User story.** As an AGGM stakeholder (management), I want carbon-neutral imports of oil,
methanol and methane to be limited per horizon, so that import dependence is a sourced
assumption and not the solver's choice.

**Description.** Carbon-neutral imports of oil and methanol are volume-limited per horizon and
priced from sources; carbon-neutral methane imports (`import gas`) are treated the same way,
while fossil methane imports (LNG, pipeline, production) stay with GG. H2 imports stay in H2
([F-H2-01](../FEATURE-MAP.md#f-h2-01)). There is no NH3 carrier and so no NH3 import ([F-SF-09-REQ-01](#f-sf-09-req-01--ammonia-is-counted-at-the-plant-gate-in-every-country)); NH3 imports are
part of the EU NH3 bus candidate.

- **Every horizon:** the carbon-neutral import Links are limited to 0 by default. A scenario can allow
  imports with EU-wide annual energy caps per carrier and horizon, the same approach as [F-BM-05](../FEATURE-MAP.md#f-bm-05) for solid
  biomass trade. In 2025 the value 0 is also the observed one: no RFNBO aviation fuel was
  supplied in the EU in 2024 (EASA), and the Links carry a CO2 credit that physical biofuel
  imports do not.
- Extra-EU biofuel imports (Eurostat `nrg_ti_bio`, latest 2024) are an EU-level supply of
  [F-SF-10-REQ-02](#f-sf-10-req-02--biofuel-consumption-in-austria-and-production-in-the-eu) without the credit.
- Limits are EU-wide per carrier, because the Links are EU-named; Austrian trade statistics are
  used in the [F-SF-10](../FEATURE-MAP.md#f-sf-10) validations only.
- Today the import Links are unbounded.
  Carbon-neutral imports set the EU oil and methanol prices from 2040.

**Acceptance criteria.**
1. Per carrier and horizon, an annual EU-wide import volume limit is configured. It is 0 in the
   baseline; a non-zero value is set only in a scenario and names its source. [T]
2. In 2025, the limit of each carbon-neutral import carrier is 0 (EASA 2024). [V]
3. Each import carrier has its own switch, off by default. [T]
4. Volumes per carrier and horizon are reported in the statistics store. [M]

**Depends on.** Research check: sourced EU-wide annual energy caps per carrier and horizon
(TYNDP 2024 derivatives, REPowerEU), done before a scenario uses them.

**Benefit / effort.** High: unbounded imports set the EU oil and methanol prices from 2040. Low:
limits on existing Links.

### F-SF-08-REQ-02 — Sourced import prices and the effective price

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| EU | MUST | [I] [M] | [F-SF-08](../FEATURE-MAP.md#f-sf-08), [F-TC-04](../FEATURE-MAP.md#f-tc-04), [F-TC-06](../FEATURE-MAP.md#f-tc-06), [F-CA-06-REQ-03](carbon-accounting.md#f-ca-06-req-03--imported-and-exported-e-fuels) |

**User story.** As an external researcher, I want the import prices of carbon-neutral fuels to
come from a named source and the effective price after the CO2 credit to be reported, so that I
can tell whether imports win on cost or on the credit.

**Description.** Today `sector.imports.enable: true` with `carriers_tyndp: [H2]` and no price
override (`config.at.yaml:129–132`) adds `EU oil import`, `EU methanol import`, `import gas`,
`import NH3` and `import H2` at the upstream list prices (`config.default.yaml:1074–1083`). The
list (oil 125, methanol 121, gas 122, NH3 97 €/MWh, constant over time) has no documented source
(PyPSA-Eur PR #1583). SF sets the values from sourced studies under the price rules of TC
([F-TC-09-REQ-02](technology-costs.md#f-tc-09-req-02--green-import-prices-follow-common-rules-the-commodity-domains-set-the-values)), for example TYNDP 2024 derivative prices or Hampp et al. 2023 (PLOS ONE,
doi:10.1371/journal.pone.0281380). TC owns the rule that every green import price names its source
and currency year.

The oil, methanol and gas import Links take their CO2 from `co2 atmosphere` (upstream
`add_import_options`, `prepare_sector_network.py:6397`). So the effective price is the list
price minus the CO2 credit times the EU CO2 price. CA books the credit
([F-CA-06-REQ-03](carbon-accounting.md#f-ca-06-req-03--imported-and-exported-e-fuels)).

**Acceptance criteria.**
1. The run reports per carrier and horizon the list price, the CO2 credit per MWh and the
   effective price. [M]
2. Every import price names its source and currency year ([F-TC-09-REQ-02](technology-costs.md#f-tc-09-req-02--green-import-prices-follow-common-rules-the-commodity-domains-set-the-values)). [I]

**Depends on.** [F-TC-09-REQ-02](technology-costs.md#f-tc-09-req-02--green-import-prices-follow-common-rules-the-commodity-domains-set-the-values).

**Benefit / effort.** Low: reporting; the imports are 0 until sourced caps exist
([F-SF-08-REQ-01](#f-sf-08-req-01--volume-limits-for-carbon-neutral-imports)). Low: one reported quantity per carrier.

### F-SF-09-REQ-01 — Ammonia is counted at the plant gate in every country

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] | [F-SF-09](../FEATURE-MAP.md#f-sf-09), [F-SF-08-REQ-01](#f-sf-08-req-01--volume-limits-for-carbon-neutral-imports), [F-IN-07-REQ-02](industry.md#f-in-07-req-02--ammonia-and-plants-with-on-site-reforming-are-counted-at-the-gate), [F-IN-04](../FEATURE-MAP.md#f-in-04), [F-IN-01](../FEATURE-MAP.md#f-in-01), [F-H2-04](../FEATURE-MAP.md#f-h2-04), [F-CA-04](../FEATURE-MAP.md#f-ca-04) |

**User story.** As an AGGM stakeholder (ÖNIP), I want the gas use of the [LAT Nitrogen Linz](https://www.lat-nitrogen.com/de/at/company/locations/linz-austria-16)
plant in the Austrian gas demand and ammonia counted the same way in every country, so that
the base-year gas demand and industrial emissions are complete.

**Description.** There is no ammonia carrier in v1.0 (`sector.ammonia: false`). Ammonia demand
in every country is counted at the plant gate as hydrogen for industry plus electricity; in
Austria the patched gate carriers of [F-IN-07-REQ-02](industry.md#f-in-07-req-02--ammonia-and-plants-with-on-site-reforming-are-counted-at-the-gate) apply. IN owns the demand and H2 the
hydrogen supply. The model has no NH3 bus, Load, Haber-Bosch, ammonia import or ammonia
cracking. Existing Haber-Bosch plants in 2025, fossil NH3 imports and an EU-wide NH3 bus are
part of the candidate EU NH3 bus, tied to endogenous industry ([F-IN-04](../FEATURE-MAP.md#f-in-04)). The CO2 bound in
urea is [F-SF-09-REQ-02](#f-sf-09-req-02--co2-bound-in-urea).

In Austria, LAT Nitrogen Linz is final-energy gas at the plant door. Its feedstock gas is IN's
gas for industry from the Energiebilanz non-energy use ([F-IN-07-REQ-02](industry.md#f-in-07-req-02--ammonia-and-plants-with-on-site-reforming-are-counted-at-the-gate)). The model has no
SMR asset for the plant. In 2024 LAT Nitrogen Linz produced 387,422 t of NH3 (about 2.0 TWh at
18.6 GJ/t, derived) from 11,821 TJ of natural gas (3.28 TWh), with 0.309 Mt CO2 under 2.B.1 net
of urea (UBA NID 2026). Austria imported 37,704 t of ammonia (HS 2814, Comext 2024).

Today `ammonia: "regional"` is set (`config.at.yaml`), and the model supplies all Austrian and
EU NH3 from the import generator at 97 €/MWh and runs no Haber-Bosch.

**Acceptance criteria.**
1. LAT Nitrogen Linz enters the Austrian balance only as gas for industry per [F-IN-07-REQ-02](industry.md#f-in-07-req-02--ammonia-and-plants-with-on-site-reforming-are-counted-at-the-gate);
   SF adds no Austrian NH3 Load, Haber-Bosch brownfield or SMR asset. [T]
2. No NH3 import generator or ammonia-cracking link exists in any country or horizon; the NH3
   bus, Load and Haber-Bosch are covered by [F-IN-07-REQ-02](industry.md#f-in-07-req-02--ammonia-and-plants-with-on-site-reforming-are-counted-at-the-gate) criterion 1. [T]

**Benefit / effort.** High: about 3.3 TWh of Austrian gas demand and 0.3 Mt CO2 are missing
today. Low: one configuration value and its tests.

### F-SF-09-REQ-02 — CO2 bound in urea

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | SHOULD | [I] | [F-SF-09](../FEATURE-MAP.md#f-sf-09), [F-SF-05-REQ-02](#f-sf-05-req-02--co2-capture-and-ccu-in-austria-in-2025-at-the-level-of-reality), [F-CA-06](../FEATURE-MAP.md#f-ca-06) |

**User story.** As an external researcher, I want the CO2 that the LAT Nitrogen Linz plant binds
in urea to appear in the carbon balance, so that Austria's largest real CCU flow is not missing.

**Description.** Urea binds about 0.245 Mt CO2/a (334,144 t urea in 2024 × 0.733 t CO2/t,
derived from UBA NID 2026). Most of it is released when the urea is applied in agriculture; the
inventory treats exported urea carbon as recovery since the 2026 submission. The CO2 bound in
urea and the biogenic CO2 recovered for beverages at the Pischelsdorf bioethanol plant are
exogenous terms in the carbon-flow table, with values from the UBA inventory; urea production
is not modelled.

**Acceptance criteria.**
1. The 2025 values of the urea CO2 and the recovered beverage CO2 in the carbon-flow table
   ([F-SF-11-REQ-01](#f-sf-11-req-01--carbon-flow-table-for-synthetic-fuels-and-ccu)) are the values of the UBA inventory, with their source documented. [I]

**Depends on.** Research check: the recovered beverage CO2 of Pischelsdorf in the UBA
inventory, done before implementation.

**Benefit / effort.** Low: two exogenous reporting terms without effect on results. Low: two
values from the UBA inventory.

### F-SF-10-REQ-01 — Austrian oil use validated against the Energiebilanz

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | MUST | [V] | [F-SF-10](../FEATURE-MAP.md#f-sf-10), [F-VC-07](../FEATURE-MAP.md#f-vc-07), [F-TR-02](../FEATURE-MAP.md#f-tr-02), [F-HT-04](../FEATURE-MAP.md#f-ht-04), [F-IN-01](../FEATURE-MAP.md#f-in-01) |

**User story.** As an AGGM modeller, I want Austrian oil use per product and sector to match the
energy balance in 2025, so that the oil side of the Austrian system is credible.

**Description.** SF owns the comparison; the demand owners fix deviations: TR for transport, HT
for buildings, IN for industry and naphtha. The reference is the Statistik Austria Energiebilanz
2024 (the final 2025 balance is due on 2026-10-30). Today `build_industrial_demand_overrides_at.py:38–63`
maps every industrial oil product (petrol, diesel, LPG, gasoil, heating oil, kerosene) to
`naphtha`, and methanol and ammonia to their loads; the override applies to 2025 only.

| Use | Reference 2024, Energiebilanz unless named otherwise (TWh) | Owner |
|---|---|---|
| Land transport oil | 79.6 (diesel 61.4 + petrol 18.2 final energy, of which diesel in construction and agriculture 4.99) | TR |
| Kerosene for aviation | 11.4 (bunkers 11.2, domestic 0.18) | TR, CA (domestic share) |
| Shipping oil | Danube diesel 0.39 (domestic 0.27) | TR |
| Agriculture machinery oil | 2.41 (traction energy of agriculture, NEA 2024) | ED ([F-ED-10-REQ-01](electricity-demand.md#f-ed-10-req-01--austrian-agriculture-machinery-energy-starts-at-the-nea-base-year-and-follows-sourced-paths)) |
| Oil boilers (buildings) | 7.34 (heating oil incl. LPG, NEA 2024) | HT ([F-HT-11-REQ-01](heat.md#f-ht-11-req-01--base-year-heat-supply-is-checked-against-austrian-statistics)) |
| LPG (Flüssiggas) in industry | research check | IN; supply is oil |
| Industry oil and naphtha | industry energy use 4.30 + non-energy naphtha 12.8 | IN |
| Energy-sector own use (refinery) | subtracted from the reference ([F-VC-01-REQ-02](validation-calibration.md#f-vc-01-req-02--austrian-base-year-final-energy-per-sector-and-carrier-matches-the-energy-balance)) | VC |
| Non-energy bitumen, lubricants | 4.20 + 0.52 | non-goal (see *Non-goals*) |

**Acceptance criteria.**
1. Per row of the table, the 2025 model value is within the §9.4 tolerance of the reference of the row, or the deviation is a finding of the named owner. [V]
2. Total Austrian oil final energy plus non-energy use is compared: Energiebilanz 2024 final
   energy 100.2 TWh, non-energy use 18.5 TWh. [V]

**Depends on.** Research check: LPG use per sector and the refinery's own use from the
Energiebilanz, done before implementation.

**Benefit / effort.** Medium: it makes the Austrian oil side checkable and exposes the oil
boiler gap of about 26 TWh that HT fixes. Low: a comparison.

### F-SF-10-REQ-02 — Biofuel consumption in Austria and production in the EU

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT / EU | MUST | [T] [V] | [F-SF-10](../FEATURE-MAP.md#f-sf-10), [F-SF-02-REQ-01](#f-sf-02-req-01--supply-mix-of-the-pooled-buses-and-node-balances-of-liquid-fuels), [F-SF-07-REQ-03](#f-sf-07-req-03--austrian-liquid-biofuel-production-as-brownfield), [F-BM-03](../FEATURE-MAP.md#f-bm-03) |

**User story.** As an AGGM stakeholder (ÖNIP), I want biofuel consumption in Austrian transport
and biofuel production in the EU to match statistics in 2025, so that renewable shares start from
reality.

**Description.** Austrian production is [F-SF-07-REQ-03](#f-sf-07-req-03--austrian-liquid-biofuel-production-as-brownfield); this requirement calibrates consumption
and EU-level production on the pooled bus.

| Reference | Values |
|---|---|
| Austria 2024, BMIMI 2025 | 25,377 TJ (7.05 TWh) of biofuels placed on the market: FAME 56 %, HVO 27.2 %, bioethanol 16.8 % |
| Austria 2024, Energiebilanz final energy | biodiesel 14,485, bioethanol 4,359 and HVO 5,855 TJ (6.86 TWh) |
| EU, Eurostat `nrg_cb_rw` | pure biodiesels 13,970 kt and biogasoline 4,271 kt in 2024 |

The model forces `unsustainable bioliquids` into `EU oil`. For the MVP that proxy stays the EU biofuel production outside Austria,
with upstream's phase-out to 0 by 2040 (`share_unsustainable_use_retained`); EU bio-liquids
after 2030 therefore follow the proxy's phase-out, not a forecast, and an EU biofuel brownfield
is a candidate. Extra-EU biofuel imports are an EU-level supply of this requirement, bounded by
Eurostat `nrg_ti_bio` and without the CO2 credit of the synthetic import Links.

**Acceptance criteria.**
1. Austrian production of bio liquids is within the §9.4 tolerance of the Energiebilanz
   production in 2025, and the bio share of the European supply mix of [F-SF-02-REQ-01](#f-sf-02-req-01--supply-mix-of-the-pooled-buses-and-node-balances-of-liquid-fuels)
   is within the tolerance of Eurostat; Austrian consumption is not attributed. [V]
2. EU bio-liquid production in 2025 is within the tolerance of Eurostat `nrg_cb_rw`, converted at
   stated heating values. [V]
3. Austrian biofuel trade is reported as the difference between modelled production and the
   consumption of the Energiebilanz, because the model does not attribute consumption to Austria, and
   compared with the Energiebilanz 2024 (biodiesel 7,451 TJ in, 2,369 TJ out; bioethanol
   1,014 TJ in, 980 TJ out) and BMIMI 2025 (imports 666,805 t, exports 455,286 t). [V]
4. Extra-EU biofuel imports exist as an EU-level supply without a CO2 credit, bounded in 2025
   by the extra-EU imports of Eurostat `nrg_ti_bio`. [T] [V]

**Depends on.** Research check: the 2025 extra-EU biofuel import volume from Eurostat
`nrg_ti_bio`, done before implementation.

**Benefit / effort.** Medium: it validates the Austrian biofuel start and adds the extra-EU
biofuel supply. Medium: an EU-level supply component and the conversion of Eurostat tonnes.

### F-SF-10-REQ-03 — Austrian methanol and ammonia supply validated

| Region | Obligation | Verification | Traces |
|---|---|---|---|
| AT | SHOULD | [V] | [F-SF-10](../FEATURE-MAP.md#f-sf-10), [F-SF-09-REQ-01](#f-sf-09-req-01--ammonia-is-counted-at-the-plant-gate-in-every-country), [F-IN-01](../FEATURE-MAP.md#f-in-01), [F-IN-07-REQ-02](industry.md#f-in-07-req-02--ammonia-and-plants-with-on-site-reforming-are-counted-at-the-gate) |

**User story.** As an AGGM modeller, I want Austrian methanol and ammonia supply to match trade
and inventory data, so that feedstock flows are right before they are decarbonised.

**Description.** Austria imported 139,821 t of methanol in 2024 (HS 290511, Comext), about
0.77 TWh at 19.9 GJ/t (derived); IN owns that demand. Austrian ammonia is gas for industry at the plant gate
([F-SF-09-REQ-01](#f-sf-09-req-01--ammonia-is-counted-at-the-plant-gate-in-every-country), [F-IN-07-REQ-02](industry.md#f-in-07-req-02--ammonia-and-plants-with-on-site-reforming-are-counted-at-the-gate)); IN validates it, and SF validates no Austrian NH3 supply.

**Acceptance criteria.**
1. Austrian methanol consumption in 2025 is within the §9.4 tolerance of net imports (Comext),
   or the deviation is an IN finding. [V]

**Benefit / effort.** Medium: it makes the Austrian methanol feedstock checkable. Low: a
comparison with Comext.

## Relevant related domains and requirements

| Item | Owner | SF role |
|---|---|---|
| TYNDP derivative data for e-fuel and synthetic methane imports, an input of the research check on EU import caps; the imports themselves stay with SF | OT §4.17 ([F-OT-02-REQ-02](opentyndp.md#f-ot-02-req-02--one-tyndp-dataset-and-scenario-per-model-run-shared-by-every-consuming-domain)) | sets the import caps ([F-SF-08-REQ-01](#f-sf-08-req-01--volume-limits-for-carbon-neutral-imports)) |
| Corridor mechanism and TYNDP values for e-fuels and synthetic methane outside Austria | OT §4.17 ([F-OT-01-REQ-02](opentyndp.md#f-ot-01-req-02--technologies-with-a-corridor)) | owns the corridors where TYNDP reports them per country; none for e-kerosene and e-diesel ([F-SF-07-REQ-02](#f-sf-07-req-02--configurable-regional-potentials-for-new-sf-capacity)) |
| Booking of the carbon flows, CCU by origin, booking columns of the shared store schema | CA §4.14 ([F-CA-07-REQ-02](carbon-accounting.md#f-ca-07-req-02--booking-of-imported-exported-and-transit-co2), [F-CA-08-REQ-01](carbon-accounting.md#f-ca-08-req-01--emissions-reporting)) | supplies the carbon-flow table with the physical-flow columns ([F-SF-11-REQ-01](#f-sf-11-req-01--carbon-flow-table-for-synthetic-fuels-and-ccu)) |
| Zero-rating sensitivities for biogenic and imported fuels | CA §4.14 ([F-CA-06-REQ-02](carbon-accounting.md#f-ca-06-req-02--biogenic-fuels-beccs-dac-and-ccu-in-the-effort-sharing-balance), [F-CA-06-REQ-03](carbon-accounting.md#f-ca-06-req-03--imported-and-exported-e-fuels)) | supplies the supply mix of the pooled buses from the reference run ([F-SF-02-REQ-01](#f-sf-02-req-01--supply-mix-of-the-pooled-buses-and-node-balances-of-liquid-fuels)) |
| Booking of pyrolysis carbon: free disposal in the MVP, reported as a known limitation | CA §4.14 ([F-CA-06-REQ-04](carbon-accounting.md#f-ca-06-req-04--booking-of-pyrolysis-carbon)) | reports the pyrolysis carbon ([F-SF-01-REQ-01](#f-sf-01-req-01--free-disposal-of-pyrolysis-carbon-as-a-documented-mvp-limitation)) |
| 2025 capture total, zero-pipeline criterion, EU-wide per-country calibration bound on 2025 capture | CA §4.14 ([F-CA-01-REQ-07](carbon-accounting.md#f-ca-01-req-07--2025-is-a-calibrated-base-year)) | CCU breakdown and physical-flow comparison ([F-SF-05-REQ-02](#f-sf-05-req-02--co2-capture-and-ccu-in-austria-in-2025-at-the-level-of-reality)) |
| DAC, entirely, with a first year of 2030 by default | CA §4.14 ([F-CA-02-REQ-02](carbon-accounting.md#f-ca-02-req-02--cdr-options-outside-austria)) | shows DAC in the carbon-flow table ([F-SF-11-REQ-01](#f-sf-11-req-01--carbon-flow-table-for-synthetic-fuels-and-ccu)) |
| Whether Austrian biofuel offsets effort-sharing emissions: transfer T | CA §4.14 ([F-CA-01-REQ-11](carbon-accounting.md#f-ca-01-req-11--transfer-of-own-ets-removals-to-the-effort-sharing-balance)) | supplies the supply mix only; no new bus ([F-SF-02-REQ-01](#f-sf-02-req-01--supply-mix-of-the-pooled-buses-and-node-balances-of-liquid-fuels)) |
| Correction links of `co2_limit-AT` (`EU renewable oil -> AT oil`, `EU methanol -> AT methanol`); `EU renewable oil` is a PyPSA-DE remnant that PyPSA-AT does not use, and any occurrence in AT code is a defect | CA §4.14 ([F-CA-01-REQ-05](carbon-accounting.md#f-ca-01-req-05--national-effort-sharing-constraint-per-country-and-horizon) crit. 5) | none: finding |
| Other CA requirements on capture, CO2 pipelines and e-fuels | CA §4.14 ([F-CA-01-REQ-05](carbon-accounting.md#f-ca-01-req-05--national-effort-sharing-constraint-per-country-and-horizon), [F-CA-01-REQ-07](carbon-accounting.md#f-ca-01-req-07--2025-is-a-calibrated-base-year), [F-CA-02-REQ-02](carbon-accounting.md#f-ca-02-req-02--cdr-options-outside-austria), [F-CA-06-REQ-02](carbon-accounting.md#f-ca-06-req-02--biogenic-fuels-beccs-dac-and-ccu-in-the-effort-sharing-balance), [F-CA-06-REQ-03](carbon-accounting.md#f-ca-06-req-03--imported-and-exported-e-fuels), [F-CA-06-REQ-04](carbon-accounting.md#f-ca-06-req-04--booking-of-pyrolysis-carbon), [F-CA-07-REQ-01](carbon-accounting.md#f-ca-07-req-01--cross-border-co2-transport-export-import-and-transit), [F-CA-07-REQ-02](carbon-accounting.md#f-ca-07-req-02--booking-of-imported-exported-and-transit-co2), [F-CA-08-REQ-01](carbon-accounting.md#f-ca-08-req-01--emissions-reporting)) | related requirements |
| CO2 pipeline and storage rows of the project register | CC §4.20 ([F-CC-02](../FEATURE-MAP.md#f-cc-02), [F-CC-03](../FEATURE-MAP.md#f-cc-03)) | maintains the e-fuel and CCU plant rows ([F-SF-07-REQ-01](#f-sf-07-req-01--existing-sf-plants-as-brownfield)) |
| Capture, pipeline flows and storage columns of the carbon-flow table; the full CO2-chain balance as its identity | CC §4.20 ([F-CC-08-REQ-04](co2-infrastructure.md#f-cc-08-req-04--the-austrian-co2-chain-is-reported-and-balances-per-horizon-and-partner)) | owns the CCU-by-origin columns ([F-SF-11-REQ-01](#f-sf-11-req-01--carbon-flow-table-for-synthetic-fuels-and-ccu)) |
| 2025 capture capacity | CC §4.20 ([F-CC-07-REQ-01](co2-infrastructure.md#f-cc-07-req-01--base-year-capture-capacity-comes-from-sourced-input)) | CCU breakdown ([F-SF-05-REQ-02](#f-sf-05-req-02--co2-capture-and-ccu-in-austria-in-2025-at-the-level-of-reality)) |
| Biomass potentials, feedstock supply and use of biomass as feedstock; [F-BM-06-REQ-01](biomass.md#f-bm-06-req-01--biosng-and-biomass-to-hydrogen-start-in-a-configured-year) narrowed to BioSNG and solid biomass to hydrogen with their CC variants | BM §4.12 ([F-BM-03](../FEATURE-MAP.md#f-bm-03), [F-BM-06-REQ-01](biomass.md#f-bm-06-req-01--biosng-and-biomass-to-hydrogen-start-in-a-configured-year)) | owns liquid and methanol conversion plants ([F-SF-06-REQ-01](#f-sf-06-req-01--sourced-first-years-for-new-sf-capacity), [F-SF-07-REQ-03](#f-sf-07-req-03--austrian-liquid-biofuel-production-as-brownfield)) |
| Biomass potentials | RE §4.3 ([F-RE-01](../FEATURE-MAP.md#f-re-01)) | [F-SF-04](../FEATURE-MAP.md#f-sf-04) depends on [F-RE-01](../FEATURE-MAP.md#f-re-01) |
| Hydrogen supply, imports and pipelines | H2 §4.11 ([F-H2-01](../FEATURE-MAP.md#f-h2-01), [F-H2-04](../FEATURE-MAP.md#f-h2-04)) | linked in [F-SF-05-REQ-01](#f-sf-05-req-01--no-synthetic-fuel-or-ccu-plants-in-2025-beyond-existing-ones) |
| Hydrogen supply of ammonia demand counted at the gate as hydrogen for industry | H2 §4.11 ([F-H2-04](../FEATURE-MAP.md#f-h2-04)) | no NH3 carrier; owns the candidate EU NH3 bus ([F-SF-09-REQ-01](#f-sf-09-req-01--ammonia-is-counted-at-the-plant-gate-in-every-country)) |
| Ammonia at the plant gate: feedstock gas of plants with on-site reforming (LAT Nitrogen Linz) as gas for industry in Austria, hydrogen for industry plus electricity elsewhere; no NH3 bus, Load or Haber-Bosch link | IN §4.8 ([F-IN-07-REQ-02](industry.md#f-in-07-req-02--ammonia-and-plants-with-on-site-reforming-are-counted-at-the-gate)) | [F-SF-09-REQ-01](#f-sf-09-req-01--ammonia-is-counted-at-the-plant-gate-in-every-country) criterion 1 |
| Injection of biomethane and synthetic methane into the gas grid and its transport; fossil methane imports (LNG, pipeline, production) | GG §4.10 ([F-GG-05](../FEATURE-MAP.md#f-gg-05)) | owns the carbon-neutral `import gas` ([F-SF-08-REQ-01](#f-sf-08-req-01--volume-limits-for-carbon-neutral-imports)) and the production of synthetic methane |
| No Sabatier methane in regions without a gas grid | GG §4.10 ([F-GG-17-REQ-01](gasgrid.md#f-gg-17-req-01--no-gas-demand-in-regions-without-a-gas-grid) criterion 5) | none |
| Demand for naphtha, methanol and NH3; the NEA mapping of all industrial oil to naphtha and the dropped feedstock; the capture plants of [F-SF-05-REQ-02](#f-sf-05-req-02--co2-capture-and-ccu-in-austria-in-2025-at-the-level-of-reality); steel routes | IN §4.8 ([F-IN-01](../FEATURE-MAP.md#f-in-01), [F-IN-04](../FEATURE-MAP.md#f-in-04)) | validation ([F-SF-10-REQ-01](#f-sf-10-req-01--austrian-oil-use-validated-against-the-energiebilanz), [F-SF-10-REQ-03](#f-sf-10-req-03--austrian-methanol-and-ammonia-supply-validated)); steel feedstock ([F-SF-03](../FEATURE-MAP.md#f-sf-03)) |
| Land transport, aviation and shipping fuel demand; agriculture machinery fuel demand | TR §4.9 ([F-TR-02](../FEATURE-MAP.md#f-tr-02)); ED §4.6 ([F-ED-10](../FEATURE-MAP.md#f-ed-10)) | validation ([F-SF-10-REQ-01](#f-sf-10-req-01--austrian-oil-use-validated-against-the-energiebilanz)) |
| Oil boilers: 34.1 vs 7.85 TWh in 2025 | HT §4.7 ([F-HT-04-REQ-01](heat.md#f-ht-04-req-01--the-2025-decentral-heating-stock-matches-austrian-statistics-per-carrier), [F-HT-04-REQ-05](heat.md#f-ht-04-req-05--every-existing-heat-technology-has-a-sourced-build-year-distribution)) | validation ([F-SF-10-REQ-01](#f-sf-10-req-01--austrian-oil-use-validated-against-the-energiebilanz)) |
| Waste CHP, including CC; its DH share is checked in heat validation ([F-HT-11](../FEATURE-MAP.md#f-ht-11)) | PP §4.5 | none |
| Fuel quotas and intensity targets (KVO, RED III, ReFuelEU Aviation, FuelEU Maritime) | RG §4.15 (candidates) | makes the volumes measurable ([F-SF-02-REQ-02](#f-sf-02-req-02--use-of-synthetic-and-bio-fuels-per-purpose)) |
| Pooled methanol never counts as Austrian renewable fuel; the topology of [F-SF-02-REQ-01](#f-sf-02-req-01--supply-mix-of-the-pooled-buses-and-node-balances-of-liquid-fuels) stays unchanged | RG §4.15 ([F-RG-01-REQ-02](regulatory-constraints.md#f-rg-01-req-02--fuel-for-renewable-electricity-comes-from-austrian-renewable-production)) | withholds national attribution the EU liquid pool cannot support; justified attribution is a research check ([F-SF-02-REQ-01](#f-sf-02-req-01--supply-mix-of-the-pooled-buses-and-node-balances-of-liquid-fuels)) |
| Rules for green import prices: source and currency year | TC §4.16 ([F-TC-09-REQ-02](technology-costs.md#f-tc-09-req-02--green-import-prices-follow-common-rules-the-commodity-domains-set-the-values), [F-TC-09-REQ-03](technology-costs.md#f-tc-09-req-03--no-supply-or-import-enters-without-a-price)) | owns the import price values ([F-SF-08-REQ-02](#f-sf-08-req-02--sourced-import-prices-and-the-effective-price)) |
| Pyrolysis cost source and review of the derived electrobiofuels cost | TC §4.16 ([F-TC-02-REQ-02](technology-costs.md#f-tc-02-req-02--methane-pyrolysis-costs-come-from-a-current-source), [F-TC-02-REQ-03](technology-costs.md#f-tc-02-req-03--electrobiofuel-investment-costs-are-reviewed)) | provenance table ([F-SF-06-REQ-02](#f-sf-06-req-02--provenance-of-cost-and-efficiency-data)) |
| `first_technology_occurrence` mechanism, the only SF dependency on the MVP path; it limits new capacity only, and existing capacity stays | TC §4.16 ([F-TC-13-REQ-01](technology-costs.md#f-tc-13-req-01--first-appearance-years-per-technology-with-source)) | supplies the years; technologies with a vintage follow the base-year rule and are not listed ([F-SF-06-REQ-01](#f-sf-06-req-01--sourced-first-years-for-new-sf-capacity)) |
| Base-year rule: no extendable Austrian asset; abroad, expansion up to the TYNDP corridor | TC §4.16 ([F-TC-10-REQ-01](technology-costs.md#f-tc-10-req-01--in-the-base-year-austrian-capacity-is-exogenous)) | named exception: the technologies of [F-SF-05-REQ-01](#f-sf-05-req-01--no-synthetic-fuel-or-ccu-plants-in-2025-beyond-existing-ones) get no new capacity in 2025 in any country |
| Trade per carrier ([F-VC-07](../FEATURE-MAP.md#f-vc-07)), the §9.4 tolerances and the threshold of unintended fuel uses | VC §9 ([F-VC-07](../FEATURE-MAP.md#f-vc-07), [F-VC-05-REQ-02](validation-calibration.md#f-vc-05-req-02--default-tolerances-per-kind-of-check)) | used by [F-SF-02](../FEATURE-MAP.md#f-sf-02), [F-SF-05](../FEATURE-MAP.md#f-sf-05), [F-SF-09](../FEATURE-MAP.md#f-sf-09) and [F-SF-10](../FEATURE-MAP.md#f-sf-10) |
| Own use of power plants | PP §4.5 | none |
| Store tables that the [M] criteria of [F-SF-11-REQ-01](#f-sf-11-req-01--carbon-flow-table-for-synthetic-fuels-and-ccu), [F-SF-02-REQ-02](#f-sf-02-req-02--use-of-synthetic-and-bio-fuels-per-purpose), [F-SF-08-REQ-01](#f-sf-08-req-01--volume-limits-for-carbon-neutral-imports) and [F-SF-08-REQ-02](#f-sf-08-req-02--sourced-import-prices-and-the-effective-price) need; [F-SF-02-REQ-01](#f-sf-02-req-01--supply-mix-of-the-pooled-buses-and-node-balances-of-liquid-fuels) uses the existing yearly tables | WF §7.5 ([F-WF-16](../FEATURE-MAP.md#f-wf-16)) | none |
| Contract ledger of upstream behaviour this domain relies on: one EU copper-plate bus for oil and methanol; `oil_refining_emissions` 0.013; the import Links drawing from `co2 atmosphere`; the PyPSA-DE unravel functions being skipped; the DE capacity caps on Fischer-Tropsch and methanolisation | EQ §11 ([F-EQ-05](../FEATURE-MAP.md#f-eq-05)) | supplies the rows |

## Non-goals

- **Separate Austrian oil and methanol buses in the MVP.** Reason: lower complexity; the supply
  mix and node balances of the pooled buses ([F-SF-02-REQ-01](#f-sf-02-req-01--supply-mix-of-the-pooled-buses-and-node-balances-of-liquid-fuels)) answer the questions behind the
  request.
- **Attribution of pool shares to Austrian consumption.** The pooled buses carry a free cyclic
  Store, so a per-consumer or per-snapshot origin would reflect store dispatch. Reason: the
  supply mix answers the renewable-share questions without a convention nobody can verify.
- **Blend walls and fuel-quality limits in the MVP.** Mixing is decided by cost. Reason: with pooled buses
  a blend wall is a share constraint per use, and drop-in fuels dominate the synthetic paths.
- **Schwechat refinery as its own component.** Refining stays one EU-wide `EU oil refining`
  link. Reason: without an Austrian oil bus it would not change Austrian supply; refinery
  emissions are handled by CA ([F-CA-01](../FEATURE-MAP.md#f-ca-01)). ReOil chemical recycling and HVO co-processing
  are not modelled for the same reason; HVO co-processing output is [F-SF-07-REQ-03](#f-sf-07-req-03--austrian-liquid-biofuel-production-as-brownfield). The
  refinery's own use is not modelled; comparisons subtract it from the reference
  ([F-VC-01-REQ-02](validation-calibration.md#f-vc-01-req-02--austrian-base-year-final-energy-per-sector-and-carrier-matches-the-energy-balance)).
- **LPG as a distinct carrier.** LPG supply is oil; its use is validated as a row of
  [F-SF-10-REQ-01](#f-sf-10-req-01--austrian-oil-use-validated-against-the-energiebilanz) (HT households, IN industry), and its distribution to regions without a gas
  grid is not depicted ([F-GG-17-REQ-01](gasgrid.md#f-gg-17-req-01--no-gas-demand-in-regions-without-a-gas-grid) crit. 6).
- **Synthetic ethanol.** No plant and no pathway in the cost data. Reason: ethanol is kept as
  oil, and only bioethanol is modelled.
- **Strategic oil stocks.** Austria keeps 90 days of net imports, about 2.4 Mt at the end of 2025
  (EBG 2012; BMWET III-384). Reason: the stocks are held, not used; a store with a fixed level
  changes no investment or dispatch on an annually balanced copper-plate bus.
- **Bitumen and lubricants.** Non-energy oil without combustion (4.20 and 0.52 TWh in 2024).
  Reason: no effect on energy or CO2 flows in the model; reported in the oil validation table
  only.
- **Booking of emissions and removals.** Reason: CA owns it (§4.14).

## Known shortcomings

- **No ammonia trade or synthesis siting.** Ammonia is counted at the plant gate as hydrogen
  for industry plus electricity ([F-SF-09-REQ-01](#f-sf-09-req-01--ammonia-is-counted-at-the-plant-gate-in-every-country)), so the model cannot import ammonia
  or choose where it is synthesised, and hydrogen demand for ammonia stays at today's plant
  locations. The candidate EU-wide NH3 bus with endogenous industry would remove it.
- **No carbon-neutral fuel imports.** Carbon-neutral imports of oil, methanol and methane are
  0 in every horizon ([F-SF-08-REQ-01](#f-sf-08-req-01--volume-limits-for-carbon-neutral-imports)), so EU e-fuel import supply may be understated and
  domestic PtX overstated. A scenario with sourced import caps shows the effect.
- **Free disposal of pyrolysis carbon.** When methane pyrolysis is switched on, its solid carbon
  leaves the model without cost or bound ([F-SF-01-REQ-01](#f-sf-01-req-01--free-disposal-of-pyrolysis-carbon-as-a-documented-mvp-limitation)), which favours pyrolysis outside
  Austria. The candidate solid-carbon store or [F-SF-03](../FEATURE-MAP.md#f-sf-03) would remove it.
- **Ethanol replaces any oil use.** Ethanol is mixed into `EU oil` without blend walls
  ([F-SF-04-REQ-01](#f-sf-04-req-01--ethanol-mixed-into-oil)), so by cost it can replace any oil use, not only petrol. Separate
  oil buses or blend walls (candidates) would remove it.
- **EU biofuel production follows the upstream proxy.** Outside Austria, liquid biofuel
  production is the `unsustainable bioliquids` proxy with its phase-out to 0 by 2040
  ([F-SF-10-REQ-02](#f-sf-10-req-02--biofuel-consumption-in-austria-and-production-in-the-eu)), not a forecast. The candidate EU biofuel brownfield would remove it.
- **No EU synthetic-fuel brownfield until the size threshold is set.** Without the threshold of
  [F-SF-07-REQ-01](#f-sf-07-req-01--existing-sf-plants-as-brownfield), the few operating EU e-methanol, Fischer-Tropsch and methanation plants
  (tens of kt/a) are absent before 2030. The research check on the threshold removes it.

## Candidates

| Candidate | Source | Owner |
|---|---|---|
| Austrian oil and methanol buses: a country-parametrised version of PyPSA-DE's `unravel_carbonaceous_fuels` (`scripts/pypsa-de/modify_prenetwork.py:355`), which hard-codes `DE` and a single DE node, and must not collide with the Austrian nodal gas network. It would include transport modes once the copper plate is gone: the crude pipeline AWP (8.29 Mt in 2025) fed by TAL; the product pipeline West to St. Valentin (0.84 Mt); the 19 lines to the Lobau tank farm (FVEK 2025/26, industry source) | [F-SF-02-REQ-01](#f-sf-02-req-01--supply-mix-of-the-pooled-buses-and-node-balances-of-liquid-fuels) | SF |
| Solid-carbon store with cost and bound: carbon goes to a store with a sourced landfill or storage cost and a configurable bound; sale is an option with a sourced price and a market-size bound. Carbon black sells at about 1,000–1,550 USD/t in Europe (Intratec 2025, IMARC 2025, commercial sources). Prerequisite for a sold share of pyrolysis carbon ([F-SF-01-REQ-02](#f-sf-01-req-02--sold-share-of-pyrolysis-carbon-is-correct-or-rejected)); coupled with [F-SF-03](../FEATURE-MAP.md#f-sf-03) | [F-SF-01-REQ-01](#f-sf-01-req-01--free-disposal-of-pyrolysis-carbon-as-a-documented-mvp-limitation) | CA / SF |
| Pyrolysis heat output: the unused `heat-output` row (0.2444 MWh_th/MWh_H2 in 2030) as a heat port, with the solid-carbon store | — | SF |
| Ethanol-to-jet and ethanol as a chemical feedstock | [F-SF-04-REQ-01](#f-sf-04-req-01--ethanol-mixed-into-oil) | SF |
| Blend walls as an option, if RG needs them for quotas | [F-SF-02-REQ-02](#f-sf-02-req-02--use-of-synthetic-and-bio-fuels-per-purpose) | SF / RG |
| EU biofuel brownfield from Eurostat or EBB capacity, replacing the `unsustainable bioliquids` proxy and its phase-out outside Austria | [F-SF-10-REQ-02](#f-sf-10-req-02--biofuel-consumption-in-austria-and-production-in-the-eu) | SF |
| EU-wide NH3 bus with Haber-Bosch (existing plants in 2025 as brownfield), fossil and carbon-neutral NH3 imports and the siting of synthesis, tied to endogenous industry ([F-IN-04](../FEATURE-MAP.md#f-in-04)) | [F-SF-09-REQ-01](#f-sf-09-req-01--ammonia-is-counted-at-the-plant-gate-in-every-country) | SF |

## Main sources

| Source | Used for | Retrieved |
|---|---|---|
| BMIMI / Umweltbundesamt, *Erneuerbare Kraftstoffe und Energieträger im Verkehrssektor in Österreich 2025* (reporting year 2024, status 13.01.2026; successor of the Biokraftstoffbericht), https://www.bmimi.gv.at/dam/jcr:838cb1dc-e753-4327-a0d4-a55fe64ad20f/2026-01-15_EEB_2025.pdf | [F-SF-04-REQ-01](#f-sf-04-req-01--ethanol-mixed-into-oil), [F-SF-07-REQ-03](#f-sf-07-req-03--austrian-liquid-biofuel-production-as-brownfield), [F-SF-10-REQ-02](#f-sf-10-req-02--biofuel-consumption-in-austria-and-production-in-the-eu) | 2026-10-19 |
| Statistik Austria, Energiebilanz Österreich 1970–2024 (published 31.10.2025; the final 2025 balance is due on 2026-10-30), https://www.statistik.at/fileadmin/pages/99/Austria_Daten_Publikation.ods | [F-SF-04-REQ-01](#f-sf-04-req-01--ethanol-mixed-into-oil), [F-SF-07-REQ-03](#f-sf-07-req-03--austrian-liquid-biofuel-production-as-brownfield), [F-SF-10-REQ-01](#f-sf-10-req-01--austrian-oil-use-validated-against-the-energiebilanz), [F-SF-10-REQ-02](#f-sf-10-req-02--biofuel-consumption-in-austria-and-production-in-the-eu) | 2026-10-19 |
| Umweltbundesamt, *Austria's National Inventory Document 2026* (REP-1031), https://www.umweltbundesamt.at/fileadmin/site/publikationen/rep1031.pdf; covers the refinery (1.A.1.b), ammonia (2.B.1), urea, CO2 recovery and CCS ("not occurring") | [F-SF-05-REQ-02](#f-sf-05-req-02--co2-capture-and-ccu-in-austria-in-2025-at-the-level-of-reality), [F-SF-07-REQ-01](#f-sf-07-req-01--existing-sf-plants-as-brownfield), [F-SF-09-REQ-01](#f-sf-09-req-01--ammonia-is-counted-at-the-plant-gate-in-every-country), [F-SF-09-REQ-02](#f-sf-09-req-02--co2-bound-in-urea) | 2026-10-19 |
| Eurostat `nrg_cb_rw` (renewables, latest 2025), `nrg_cb_oil` (latest 2025), `nrg_bal_c` (latest 2024), `nrg_ti_bio` / `nrg_te_bio` and `nrg_ti_oil` / `nrg_te_oil` (latest 2024) | [F-SF-08-REQ-01](#f-sf-08-req-01--volume-limits-for-carbon-neutral-imports), [F-SF-10-REQ-01](#f-sf-10-req-01--austrian-oil-use-validated-against-the-energiebilanz), [F-SF-10-REQ-02](#f-sf-10-req-02--biofuel-consumption-in-austria-and-production-in-the-eu) | 2026-10-19 |
| Eurostat `nrg_ind_ren` REN_TRA: RED transport share, AT 14.59 % in 2024 | [F-SF-02-REQ-02](#f-sf-02-req-02--use-of-synthetic-and-bio-fuels-per-purpose) | 2026-10-19 |
| Eurostat Comext DS-045409 for HS 2814, 290511, 3826, 2207 and 310210 (data as of 2026-10-16) | [F-SF-09-REQ-01](#f-sf-09-req-01--ammonia-is-counted-at-the-plant-gate-in-every-country), [F-SF-10-REQ-03](#f-sf-10-req-03--austrian-methanol-and-ammonia-supply-validated) | 2026-10-19 |
| EASA, First ReFuelEU Aviation Annual Technical Report (22 Oct 2025; 2024 data: SAF 0.60 %, synthetic fuel 0), https://www.easa.europa.eu/en/downloads/142606/en | [F-SF-02-REQ-02](#f-sf-02-req-02--use-of-synthetic-and-bio-fuels-per-purpose), [F-SF-08-REQ-01](#f-sf-08-req-01--volume-limits-for-carbon-neutral-imports) | 2026-10-19 |
| RIS, Kraftstoffverordnung 2012, consolidated text as of 19.10.2026 (latest amendment BGBl. II 285/2026); still based on RED II, no RED III transport transposition found | [F-SF-02-REQ-02](#f-sf-02-req-02--use-of-synthetic-and-bio-fuels-per-purpose) | 2026-10-19 |
| Regulation (EU) 2023/2405 (ReFuelEU Aviation), Annex I | [F-SF-02-REQ-02](#f-sf-02-req-02--use-of-synthetic-and-bio-fuels-per-purpose) | — |
| Regulation (EU) 2023/1805 (FuelEU Maritime) | [F-SF-02-REQ-02](#f-sf-02-req-02--use-of-synthetic-and-bio-fuels-per-purpose) | — |
| Directive (EU) 2023/2413 (RED III), Art. 25 | [F-SF-02-REQ-02](#f-sf-02-req-02--use-of-synthetic-and-bio-fuels-per-purpose) | — |
| Regulation (EU) 2024/3012 (carbon removal framework) and its methodologies of 3 Feb 2026 | [F-SF-01-REQ-01](#f-sf-01-req-01--free-disposal-of-pyrolysis-carbon-as-a-documented-mvp-limitation) | — |
| PyPSA technology-data v0.15.0 (2026-06-28) | [F-SF-06-REQ-01](#f-sf-06-req-01--sourced-first-years-for-new-sf-capacity), [F-SF-06-REQ-02](#f-sf-06-req-02--provenance-of-cost-and-efficiency-data) | 2026-10-19 |
| DEA Technology Data for Renewable Fuels (update 02/2026, which removed the methane pyrolysis chapter) | [F-SF-06-REQ-01](#f-sf-06-req-01--sourced-first-years-for-new-sf-capacity), [F-SF-06-REQ-02](#f-sf-06-req-02--provenance-of-cost-and-efficiency-data) | 2026-10-19 |
| IEA Hydrogen Production and Infrastructure Projects Database (18 Jun 2026, CC BY 4.0) | [F-SF-07-REQ-01](#f-sf-07-req-01--existing-sf-plants-as-brownfield) | 2026-10-19 |
| EEA Industrial Reporting database (IED / E-PRTR) and the EU Transaction Log (EUTL): CO2 point sources | [F-SF-07-REQ-02](#f-sf-07-req-02--configurable-regional-potentials-for-new-sf-capacity) | — |
| Hampp et al. 2023, PLOS ONE, doi:10.1371/journal.pone.0281380 | [F-SF-08-REQ-02](#f-sf-08-req-02--sourced-import-prices-and-the-effective-price) | — |
| LAT Nitrogen, Linz site, https://www.lat-nitrogen.com/de/at/company/locations/linz-austria-16 | [F-SF-09-REQ-01](#f-sf-09-req-01--ammonia-is-counted-at-the-plant-gate-in-every-country) | — |
| AGRANA 2010, Pischelsdorf CO2 recovery (company source) | [F-SF-05-REQ-02](#f-sf-05-req-02--co2-capture-and-ccu-in-austria-in-2025-at-the-level-of-reality) | — |
| RAG, Underground Sun Conversion (no 2024–26 status found) | [F-SF-05-REQ-02](#f-sf-05-req-02--co2-capture-and-ccu-in-austria-in-2025-at-the-level-of-reality) | — |
| Plant operators Kassø, INERATEC, Audi Werlte; Monolith; BASF (plausibility only) | [F-SF-05-REQ-01](#f-sf-05-req-01--no-synthetic-fuel-or-ccu-plants-in-2025-beyond-existing-ones), [F-SF-06-REQ-01](#f-sf-06-req-01--sourced-first-years-for-new-sf-capacity) | 2026-10-19 |
| Industry sources, plausibility only: FVEK (formerly FVMI) *Energierohstoff & Kraftstoff 2025/26*, OMV and AGRANA press releases, ePURE, EBB | [F-SF-07-REQ-03](#f-sf-07-req-03--austrian-liquid-biofuel-production-as-brownfield), candidate Austrian oil and methanol buses | 2026-10-19 |
| Intratec 2025, IMARC 2025 (carbon black prices, commercial sources) | candidate solid-carbon store | — |
| Erdölbevorratungsgesetz 2012 (EBG 2012); BMWET III-384 | non-goal strategic oil stocks | — |
