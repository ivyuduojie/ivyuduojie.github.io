# Digital Product Adoption & Retention Intelligence: Power BI build notes
Status: import-ready data and proposed DAX measures, not an actual Power BI report. No PBIX has been created or verified.
Source: Kuzilek, Hlosta & Zdrahal, OULAD, UCI DOI 10.24432/C5KK69, CC BY 4.0. Original file: https://archive.ics.uci.edu/dataset/349/open+university+learning+analytics+dataset

## Import
1. Open Power BI Desktop or an authorized Power BI workspace. Import cohort_metrics.csv and feature_adoption.csv. Rename the first table Cohorts and second Features.
2. Verify data types for all count columns as whole numbers; module, presentation, region, and activity_type as text.
3. Create separate Module, Presentation and Region dimension tables and 1-to-many relationships to each fact table, with single-direction filtering; do not connect facts directly. All three slicers should use the dimension tables. Feature counts are unique student-module-presentation per activity type; never sum across activity types to count users.
4. Build report pages: Executive overview, Onboarding, Cohort retention, Region, Viability. Add data source and metric definitions.

## DAX measures (create individually)
Registrations = SUM(Cohorts[registrations])
Eligible Starts = SUM(Cohorts[eligible])
Activated = SUM(Cohorts[activated])
Adopted 28d = SUM(Cohorts[adopted28])
Retained W4 = SUM(Cohorts[retained4])
Withdrawn = SUM(Cohorts[withdrawn])
Activation Rate = DIVIDE([Activated], [Eligible Starts])
Adoption 28d Rate = DIVIDE([Adopted 28d], [Eligible Starts])
Week 4 Retention = DIVIDE([Retained W4], [Activated])
Withdrawal Rate = DIVIDE([Withdrawn], [Registrations])
Withdrawal W1 Active = DIVIDE(SUM(Cohorts[withdrawn_activated]), [Activated])
Withdrawal W1 Inactive = DIVIDE(SUM(Cohorts[withdrawn_unactivated]), [Eligible Starts] - [Activated])
Feature Users = SUM(Features[users])
Feature Adoption Rate = DIVIDE([Feature Users], [Eligible Starts])
Average First Engagement Day = DIVIDE(SUM(Cohorts[first_day_sum]),SUM(Cohorts[first_day_count]))

Create a separate unpivoted cohort-week fact from active_w1..12 and retention_w1..12, using Power Query, with one row per region/module/presentation/week. Preserve eligible and activated denominators on each row. Filter to a single week when summing the weekly denominator; never sum it across different weeks. Visualize retention against week number. Validate the week-four output against Retained W4 / Activated.

## Baseline verification (all selected)
- Registrations 32,593
- Eligible starts 29,671
- Activated 23,430; activation 78.97%
- Active by day 28 27,386; adoption 92.30%
- Retained W4 19,200; retention 81.95% (81.9% to one decimal using the unrounded ratio in JavaScript).
- Withdrawals 10,156; withdrawal 31.16%.

Warning: withdrawal is an education domain measure, not subscription churn. Usage does not prove revenue or sustainable margins. The cohort data is historical, selected-course data and not current university performance. No Power BI screenshots may be attributed to this project until the report is genuinely created in Power BI.
