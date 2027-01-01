"""Values used only to link households with the accounts. Sources and ranges: docs/DYNAMIC.md.

[read] = the passage or table was read; [assumption] = no source found."""

from france_2040.shared_assumptions import shared_value

# --- From GDP to pay ----------------------------------------------------------------------------
# Real pay per job for +1 % of GDP through productivity or investment, by years since the gain.
# Calculated from Insee's Mésange model (Klein and Simon, G2010/03, pp. 75-97) [read].
PAY_AFTER_PRODUCTIVITY = ((0, 0.0), (5, 0.35), (10, 0.65), (20, 0.90))
# Capital income of households for +1 % of GDP, whatever the cause: stable labour share [assumption]
CAPITAL_PER_GDP = 1.0
CAPITAL_TAX_RATE = 0.30  # flat tax and social levies, on the extra capital income
# Until pay catches up, what it does not get stays in profits, taxed at the corporate rate
PROFIT_TAX_RATE = 0.25
PAY_OF_EMPLOYEES_MD = shared_value(
    "emploi.remuneration_salaries.2025"
)  # employees' compensation, shared value

# --- Employers' contributions ----------------------------------------------------------------
# Share of a cut that reaches gross pay. First years: 6 to 21 %, not different from zero (Bozio,
# Breda and Grenet, PSE 2019-43; mean of 11 estimates 15 %) [read]. Long run: 50 %, decided by Patrick
# for the household table (``EMPLOYER_SSC_WAGE_PASS_THROUGH``).
PASS_THROUGH_FIRST_YEARS = 0.15
PASS_THROUGH_YEARS = (6, 15)
# Nothing at the minimum wage, whose level is set by law; in full from this multiple of it
PASS_THROUGH_FULL_FROM_SMIC = 1.6
SMIC_GROSS_YEAR_2025 = 21_622.0

# --- Pay near the minimum wage ----------------------------------------------------------------
# How far pay follows the minimum wage, by multiple of it: nearly in full up to 1.1, half at 1.4 to 1.5
# (Koubi and Lhommeau, Insee-Dares 2007, after a year, same firm) [read]; almost nothing above 2. Upper end of
# the evidence: after a year, Goarant and Muller (Insee 2011) find no effect above 1.1 [read].
# The rest follows a common pace that keeps average pay unchanged.
# People who earn less than a full-year minimum wage work few hours, but not all at the minimum: among the
# lowest-paid fifth over the year, 19 % are paid less than 1.05 times the minimum wage by the hour, 48 % from
# there to 1.3, 22 % to 1.6 and 11 % more (Insee-Dares, Emploi, chômage, revenus du travail 2024, dossier 3,
# table 1) [read]. With the shares above, that makes 0.75 [calculated]
FOLLOWS_MINIMUM_WAGE = ((0.9, 0.75), (1.0, 1.0), (1.1, 1.0), (1.45, 0.5), (2.0, 0.0))

# --- New jobs -----------------------------------------------------------------------------------
# Share of the new jobs that goes to people on unemployment benefit or working part of the year; the
# others were out of work without benefit [assumption, guided by evaluations]
NEW_JOBS_FROM_UNEMPLOYMENT = {
    "travail_assurance_chomage": 1.0,
    "cotis_patronales_delta": 0.75,
    "csg_activite_delta": 0.5,
    "ir_bareme_delta": 0.5,
    "tva_normal": 0.5,
}
NEW_JOB_PAY_SMIC = (
    1.2  # full-year pay of someone without a recent job, multiple of the minimum wage
)
# Mean full-time pay of the months gained by people on benefit or working part of the year, multiple of the
# minimum wage. From the mean benefit right of September 2025, 1,337 € gross a month (France Travail, quoted by
# Unédic): with the rule of 40.4 % of daily pay plus 13.18 €, pay of 78 € a day before losing the job
# [calculated on the mean]. The spread between people stays that of their own pay
NEW_JOB_PAY_UNEMPLOYED_SMIC = 1.3
NEW_JOB_PAY_SPREAD = 0.5
BENEFIT_OF_FORMER_PAY = 0.57  # unemployment benefit, share of former gross pay (rule)
OUTPUT_OF_NEW_JOBS = shared_value(
    "emploi.productivite_retour"
)  # shared assumption: 0.85 of the average

# --- Later retirement ---------------------------------------------------------------------------
# People kept from retiring by a later legal age: who works, who does not (population/retirement.py)
HELD_BACK_CASE = "central"
