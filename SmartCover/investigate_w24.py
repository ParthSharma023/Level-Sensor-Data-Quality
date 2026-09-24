import pandas as pd

dqs = pd.read_csv(r'E:\processed\data_quaility_checker\dqs_smartcover_output\A_LONG_YRyyW_AllSCsites.csv')
EXCLUDE = {'33130'}
dqs = dqs[~dqs['site_id'].astype(str).isin(EXCLUDE)]

w24 = dqs[dqs['WeekKey'] == 'YR26W24'].copy()

aliases = {
    'No Data': 'No_Data', 'No_Data': 'No_Data', 'No Data (0)': 'No_Data',
    'Good (>=90)': 'Good', 'Good (>=90)': 'Good',
    'Moderate (75-90)': 'Moderate', 'Moderate (75-90)': 'Moderate',
    'Critical (1-75)': 'Critical', 'Critical (1-75)': 'Critical',
}
def clean_class(v):
    if pd.isna(v): return 'No_Data'
    t = str(v).strip()
    return aliases.get(t, t if t in {'Good','Moderate','Critical','No_Data'} else 'No_Data')

def dqs_score_class(val):
    try: v = float(val)
    except: return 'No_Data'
    if v <= 0 or pd.isna(v): return 'No_Data'
    if v >= 90: return 'Good'
    if v >= 75: return 'Moderate'
    return 'Critical'

w24['clean_Class']    = w24['Class'].map(clean_class)
w24['computed_Class'] = w24['DQS'].map(dqs_score_class)

print('=== WEEK_CLASS_COUNTS (KPI cards — uses Class column) ===')
print(w24['clean_Class'].value_counts().to_string())

print()
print('=== TREND_WEEK_COUNTS (trend chart — uses numeric DQS) ===')
print(w24['computed_Class'].value_counts().to_string())

print()
print('=== Sites where Class column disagrees with numeric DQS ===')
diff = w24[w24['clean_Class'] != w24['computed_Class']][['site_id','site_name','DQS','Class','clean_Class','computed_Class']]
print(diff.to_string())

print()
print('=== Duplicate site_names in W24 ===')
dup = w24[w24.duplicated('site_name', keep=False)][['site_id','site_name','DQS','Class']].sort_values('site_name')
n_dup = len(dup)
n_names = dup['site_name'].nunique()
print(str(n_dup) + ' rows with duplicated site_names (' + str(n_names) + ' unique names)')
if not dup.empty:
    print(dup.to_string())

print()
print('=== DQS_ROWS count (unique site_names across all weeks) ===')
all_sites = dqs['site_name'].dropna().astype(str).unique()
print('Total unique site_names:', len(all_sites))
print('W24 unique site_ids:   ', w24['site_id'].nunique())
print('W24 unique site_names: ', w24['site_name'].nunique())
