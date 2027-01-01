# What Lean proves

[English overview](../README.md#english-overview) · [Documentation in Czech](README.md) ·
[Verification](overeni.md) · [Limits of the model](hranice-modelu.md)

Alenka models Czech tax and insurance rules as executable functions in Lean 4. The theorems talk about
the same functions that compute your result. This page separates what Lean proves from what we check in other ways
and from what we assume.

**A proof shows that a property follows from the model. It does not show that the model reads the statute correctly.**

## Five kinds of evidence

| Question | What answers it | What stays open |
| --- | --- | --- |
| Does the rule behave as claimed? | A theorem checked by the Lean kernel | Whether the rule says what the statute says |
| Is the quoted text in the statute? | [A script](../tools/check_quotes.py) compares every quotation with the official [e-Sbírka](https://opendata.eselpoint.cz/) text in force in the given period and looks up statutory amounts in the quotations | Whether we understood the text |
| Do others get the same number? | [Recorded cases](overeni.md#přehled-a-pokrytí) from official forms, official examples, exams and teaching materials | Every situation without a recorded case |
| Would another reader take the same meaning from the statute? | For selected rules, a model from another vendor [answers cases from the statutory text alone](overeni.md#druhé-čtení-zákona) (in Czech) | Both readers may make the same mistake |
| What did we decide ourselves? | `-- MODEL:` notes in the code, the [limits of the model](hranice-modelu.md) and [open legal questions](otazky.md) | Whether a tax office or a court would agree |

<!-- rozsah:zacatek -->

| Evidence | Count | What is counted |
| --- | ---: | --- |
| Theorems | 884 | Public theorems, 410 with parameters and 474 about concrete cases |
| Rules | 834 | Lean declarations backed by a quotation of the rule, including constants |
| Quotations | 3050 | Verbatim excerpts, including conditions and provisions left out of the model |
| Outside cases | 863 | Inputs with a published result, including explained differences |

<!-- rozsah:konec -->

The counts show how much we check. They do not measure how much of Czech tax law the model covers.
A case that differs from the model keeps the published value together with the reason for the difference.

## What is proved

Theorems cover selected properties, not the whole calculation. These examples show the range.

- **Every turnover in a range.** For each year from 2021 to 2027,
  [`trade_flat_cheaper_iff`](../model/CzLaw/Zdp/PausalniRezim/TradeBoundary.lean) gives the exact turnover from which
  the first band of the flat-rate regime costs less than ordinary taxation. It holds for every whole-crown turnover
  the band allows, for a trade with 60% flat expenses, the basic credit and no other income.
- **Every profit in a range.** [`legal_form_2026`](../model/CzLaw/Zdp/Dppo/LegalForm.lean) compares the levies of a sole
  trader with actual expenses and of a company that pays its whole profit to an owner without a salary. For every
  whole-crown profit up to CZK 100 million in 2026 it states who pays less, except in three short gaps where rounding
  makes the order alternate or the levies equal. The general theorem [`lower_iff`](../model/CzLaw/Comparison.lean)
  shows that comparing only the ends of subranges misses no crown.
- **Cliffs.** In [`securities_break_even`](../model/CzLaw/Zdp/Dpfo/Cliffs.lean), an employee who earns CZK 600,000 in 2026 sells shares bought for CZK
  50,000. Selling them for any amount from CZK 100,001 to CZK 108,819 leaves less money after income tax than selling
  them for CZK 100,000.
- **Complete lists.** For an employee with one child, the basic credit and tax withheld from wages in 2026,
  [`one_kid_drops`](../model/CzLaw/Zdp/Dpfo/Cliffs.lean) gives the change in money after income tax for every extra
  crown up to the higher rate. The largest loss is CZK 113, at CZK 306,300, where the child bonus falls below CZK 100
  and disappears.
- **Whole schedules.** An asset bought for more than CZK 80,000 is written off to the last crown in the final year of
  its statutory period, neither earlier nor later. This holds for every depreciation group and every price, both for
  straight-line ([`linear_exact`](../model/CzLaw/Zdp/Odpisy/Duration.lean)) and accelerated depreciation
  (`accelerated_exact`).
- **Company losses and payouts.** Tax losses are used in the order given, for at most five following periods and only up
  to the remaining tax base ([`forward_order`](../model/CzLaw/Zdp/Dppo/Theorems.lean)). A profit share between two
  companies is exempt exactly when the conditions listed in `exempt_iff` hold. When withholding was missed,
  `restored_base_exact` gives the base that leaves exactly the amount paid out. The profit of a company with a single
  owner splits without remainder into the owner's net income, taxes, insurance on the wage and the profit kept in the
  company, whatever the wage and payout (`payout_conserved`).
- **Payroll that adds up.** For any number of employees and months, a company's wage cost equals the net pay, benefits
  in kind and payments to the tax office, insurers and pension companies ([`wage_cost_paid`](../model/CzLaw/Zdp/Mzdy/Cost.lean)). Child bonuses
  that the withheld tax has not covered yet are added separately. Statutory accident insurance is left out.
- **Published amounts.** The minimum wage announced for 2025 to 2027 equals the published wage forecast times the
  government coefficient, rounded as the Labour Code requires ([`minimumWage_from_forecast`](../model/CzLaw/Zdp/Dpfo/Params.lean)).
  The insurance threshold for agreements to complete a job follows from the average wage in the same way
  ([`agreement_from_wage`](../model/CzLaw/Zdp/Dpfo/Agreements.lean)).
- **Bounds.** The credit for foreign tax never exceeds the foreign tax paid ([`foreignCredit_le_paid`](../model/CzLaw/Zdp/Dpfo/ForeignCredit.lean)).
- **Lines of an official form.** The premium on the health insurance return of a self-employed person, copied from the
  form and its instructions, equals the premium under the law for every income and loss ([`row16_law`](../model/CzForms/ZdravotniPojistne/PrehledOsvc/Theorems.lean)),
  as long as the person stayed with one insurer.
- **Deadlines.** For every day from 2020 to 2028, a deadline that falls on a weekend or public holiday moves to the
  nearest following working day and never skips an earlier one ([`last_day_is_nearest`](../model/CzLaw/DanovyRad/Deadlines/Theorems.lean)).
- **Open legal questions.** Where the law allows several readings, [CzViews](../model/CzViews/README.md) computes them side by side. For two groups
  of derivatives, [`equal_iff`](../model/CzViews/Zdp/Dpfo/Theorems.lean) states exactly when joint and separate grouping give the same tax base, and
  `opposite_signs` gives the difference. From 2027, two readings of how child bonuses reduce the tax a company remits
  differ exactly in the months described by [`equal_iff`](../model/CzViews/Zdp/Mzdy/BonusRemittance.lean).

This one says that an employee without children who earns more in 2026 never ends up more than CZK 22 worse off
after income tax. Insurance contributions are not part of the statement. With any number of children the bound is CZK
121 ([`parent_more_pays`](../model/CzLaw/Zdp/Dpfo/Employee.lean)).

<!-- overit -->
```lean
import CzLaw

open CzLaw.Zdp.Dpfo

example (x : Personal) (noChildren : x.children = []) {e e' : Int} (h0 : 0 ≤ e) (more : e ≤ e') :
    employeeCash e x - 22 ≤ employeeCash e' x :=
  employee_more_pays x noChildren h0 more

#print axioms employee_more_pays
```

[More theorems with concrete amounts](vysledky.md) are described in Czech.

## One result, checked by the kernel

A theorem about a rule does not confirm the amount computed for you. `./alenka dukaz` (or `./alenka proof`) writes a
Lean file with your input, the call of the model function and the result from the table, and asks the kernel to
confirm that both sides are equal. It covers annual income tax with credits for foreign tax, the flat-rate regime
and the annual health and pension insurance of the self-employed. The command lists the parts of your scenario it
does not confirm, such as monthly wages, advances and cash flow. [Tests](../tests/test_certificate.py) confirm every
recorded annual case from 2020 to 2027 this way and check that a forged amount is rejected. [Details in
Czech](vystup.md#důkaz-výpočtu)

## What the model does with time and missing facts

- **Rules belong to a period.** Each year from 2020 to 2027 has its own cited parameters. When a cited provision changes
  during a year, the check requires a quotation of every version in force in that year.
- **An estimate is not law.** A year without enacted parameters runs on an explicit [`Assumption`](../model/CzLaw/Zdp/Dpfo/Params.lean), which carries no
  citation. Theorems about enacted years do not apply to it.
- **Unknown stays unknown.** While a deciding fact is missing, the exemption for profit shares between companies returns
  `unknown` instead of a tax result ([`parentRelief`](../model/CzLaw/Zdp/Dppo/Payments.lean)). Once the result is
  settled, filling in the missing facts never changes it (`parentRelief_settled`).

## References between provisions

A rule can quote the statute correctly and still miss a provision that the quoted text points to.
[A check](../tools/check_references.py) reads the references in every version of the acts and regulations listed for the years we model. Amending acts
outside that list are not read. Python parses the text. [A Lean program](../model/CheckReferences.lean) decides whether each target exists in the same
version. Its theorem `orphans_eq_nil` says the list of missing targets is empty exactly when every reference it received
has a target. Reading the reference from the text is tested, not proved. References to acts outside our sources, to
annexes and in a few other special places are counted, but their targets are not checked.

One example is § 23a(5)(c) of the Income Tax Act, which refers to § 34(5). That paragraph disappeared at the
start of 2026. The check also lists provisions that a quoted rule refers to and the model does not cite, and quotations
left under an old number after renumbering. Every finding needs a [recorded reason](../validation/odkazy.json). A new finding fails the check, and
so does a reason that no longer matches one.

[Another check](../tools/check_provisions.py) looks for rules the model does not know about at all. For the seven acts we model as a whole, every
section without a citation needs a [recorded decision](../validation/ustanoveni.json), and so does every uncited change to a cited section
since 2026. The check makes sure that a decision exists, not that it is right.

## What the proofs leave out

- **Reading the law.** The choice of rules, their translation into Lean and the legal classification of your facts.
- **Input and presentation.** Python compiles scenarios, carries values between years and formats reports.
  Reading JSON happens in Lean. We test these steps but have not proved them.
- **Corrections after official forms.** By default, annual personal income tax applies [corrections](../model/CzFixes/README.md) observed in
  electronic tax returns. Theorems in `CzLaw` describe the calculation without them. The corrections have their own
  theorems, and a [receipt](vystup.md#věty-k-použitým-pravidlům) marks the scope of each one.
- **The compiled program.** The kernel checks the definitions. Running them as `alenka-model` also relies on the Lean
  compiler. For annual results you can remove that step with [`./alenka proof`](#one-result-checked-by-the-kernel).

## What the proofs rest on

Every declaration in the model's libraries, including private helper steps, may depend only on Lean's standard axioms
`propext`, `Quot.sound` and `Classical.choice`. [The build](../model/CzTax/Proofs.lean) fails on `sorry`, on any axiom
of our own and on `native_decide`, which trusts the compiler instead of the kernel. The model uses no Lean packages
beyond the standard distribution.

[A second checker](../tools/check_kernel.py) then verifies every public theorem together with everything it depends on.
It uses [nanoda](https://github.com/ammkrn/nanoda_lib), a type checker written in Rust independently of Lean. It would
reject a theorem that a metaprogram added without the Lean kernel seeing it, which a list of axioms does not reveal.

## Who writes the model

Language models write it, including the proofs. Commits that change the model name the language model that wrote them.
The kernel, the quotation check and the recorded cases catch many mistakes. A rule can still pass all of them
and misread the statute, so we list assumptions and open questions next to the results.

## Check it yourself

[Installation](rychly-start.md#instalace) is described in Czech. From the root of the repository, the first command checks every proof in the model
libraries and its axioms. The second lists the theorems with their location and kind. The third also runs the second
checker, the quotation and reference checks, the recorded cases and all other local tests.

```bash
./alenka build
model/.lake/build/bin/alenka-model vety
just check
```
