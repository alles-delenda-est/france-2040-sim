"""Values used only to link households with the accounts. Sources and ranges: docs/DYNAMIC.md.

[read] = the passage or table was read; [assumption] = no source found."""

# --- From GDP to pay ----------------------------------------------------------------------------
# Real pay per job for +1 % of GDP through productivity or investment, by years since the gain.
# Calculated from Insee's Mésange model (Klein and Simon, G2010/03, pp. 75-97) [read].
PAY_AFTER_PRODUCTIVITY = ((0, 0.0), (5, 0.35), (10, 0.65), (20, 0.90))
# Capital income of households for +1 % of GDP, whatever the cause: stable labour share [assumption]
CAPITAL_PER_GDP = 1.0
CAPITAL_TAX_RATE = 0.30  # flat tax and social levies, on the extra capital income
# Until pay catches up, what it does not get stays in profits, taxed at the corporate rate
PROFIT_TAX_RATE = 0.25
PAY_SHARE_OF_GDP = "emploi.remuneration_salaries.2025"  # employees' compensation, shared value

# --- Employers' contributions ----------------------------------------------------------------
# Share of a cut that reaches gross pay. First years: 6 to 21 %, not different from zero (Bozio,
# Breda and Grenet, PSE 2019-43; mean of 11 estimates 15 %) [read]. Long run: 50 %, decided by Patrick
# for the household table (``EMPLOYER_SSC_WAGE_PASS_THROUGH``).
PASS_THROUGH_FIRST_YEARS = 0.15
PASS_THROUGH_YEARS = (6, 15)
# Nothing at the minimum wage, whose level is set by law; in full from this multiple of it
PASS_THROUGH_FULL_FROM_SMIC = 1.6
SMIC_GROSS_YEAR_2025 = 21_622.0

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
BENEFIT_OF_FORMER_PAY = 0.57  # unemployment benefit, share of former gross pay (rule)
OUTPUT_OF_NEW_JOBS = "emploi.productivite_retour"  # shared assumption: 0.85 of the average

# --- Later retirement ---------------------------------------------------------------------------
PAY_BEFORE_RETIREMENT = 0.60  # first pension as a share of the last gross pay [assumption]
# Of 100 people the 2010 reform kept from retiring: 64 at work, 28 unemployed, 8 without either
# (calculated from published studies, second-hand)
HELD_BACK_AT_WORK = 0.64
HELD_BACK_ON_BENEFIT = 0.78  # among the others, share with unemployment benefit

# --- Demand -------------------------------------------------------------------------------------
# Share of a lasting change of income spent within about a year, by tenth. No French table was
# found: shaped by Boehm, Fize and Jaravel (2024) and Garbinti and Lamarche (2014) [assumption]
SPENT_BY_TENTH = (0.96, 0.96, 0.92, 0.92, 0.77, 0.77, 0.70, 0.70, 0.66, 0.66)
