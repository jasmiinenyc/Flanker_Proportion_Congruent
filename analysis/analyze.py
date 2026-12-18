"""
Analysis script for the flanker proportion-congruent experiment. 
Tasks: 
- Loads all the data files in the data/ folder 
- Excludes the practice trials in the final results
- Excludes incorrect trials, keeping only correct trials with RT of at least 200 ms 
- Saves summary tables to the results/ folder
- Saves two figures to results/figures
Run this analysis from the project folder with:   python analysis/analyze.py
"""
import os 
import glob 
import sys 

import pandas as pd 
import matplotlib 
matplotlib.use('Agg')  # Prevents pop-up windows 
import matplotlib.pyplot as plt 

# Parameters 
MIN_RT = 200 

# Folders
script_path = os.path.abspath(__file__)
script_dir = os.path.dirname(script_path)
parent_dir = os.path.dirname(script_dir) 
DATA_DIR = os.path.join(parent_dir, 'data') 
RESULTS_DIR = os.path.join(parent_dir, 'results')
FIGURES_DIR = os.path.join(RESULTS_DIR, 'figures')
os.makedirs(FIGURES_DIR, exist_ok=True) 

# Function 
def congruency_effect(rows): 
    # Incongruent RT minus Congruent RT 
    congruent_rows = rows[rows['congruency'] == 'congruent']
    incongruent_rows = rows[rows['congruency'] == 'incongruent']
    return incongruent_rows['rt_ms'].mean() - congruent_rows['rt_ms'].mean()
    
# 1 . Load the Data
files = glob.glob(os.path.join(DATA_DIR, '*.csv'))  # every .csv file in data/
if len(files) == 0:
    sys.exit('No data files found in the data/ folder. Run the experiment first.') 

all_files = []
for file in files:
    all_files.append(pd.read_csv(file))
data = pd.concat(all_files, ignore_index=True) 
data['participant'] = data['participant'].astype(str)
print('Loaded', len(files), 'files with', len(data), 'trials in total.')

# 2. Exclude Practice Trials 
is_main = data['phase'] == 'main'
main_data = data[is_main]
print('Main trials (practice dropped):', len(main_data))

# 3. RT of Correct Trials
is_correct = main_data['correct'] == 1
is_not_too_fast = main_data['rt_ms'] >= MIN_RT
rt_data = main_data[is_correct & is_not_too_fast]
print('Trials used for RT:', len(rt_data), 'of', len(main_data))

# 4. Data Summary 
rt_per_person = rt_data.groupby(['participant', 'block_type', 'congruency'])['rt_ms'].mean()
rt_per_person = rt_per_person.reset_index()

accuracy_per_person = main_data.groupby(['participant', 'block_type', 'congruency'])['correct'].mean()
accuracy_per_person = accuracy_per_person.reset_index()
accuracy_per_person['correct'] = accuracy_per_person['correct'] * 100

mean_rt = rt_per_person.groupby(['block_type', 'congruency'])['rt_ms'].mean().reset_index()
mean_rt = mean_rt.rename(columns={'rt_ms': 'mean_rt_ms'})

sd_rt = rt_per_person.groupby(['block_type', 'congruency'])['rt_ms'].std().reset_index()
sd_rt = sd_rt.rename(columns={'rt_ms': 'sd_rt_ms'})

n_people = rt_per_person.groupby(['block_type', 'congruency'])['rt_ms'].count().reset_index()
n_people = n_people.rename(columns={'rt_ms': 'n'})

mean_accuracy = accuracy_per_person.groupby(['block_type', 'congruency'])['correct'].mean().reset_index()
mean_accuracy = mean_accuracy.rename(columns={'correct': 'accuracy_percent'})

summary = mean_rt.merge(sd_rt, on=['block_type', 'congruency'])
summary = summary.merge(n_people, on=['block_type', 'congruency'])
summary = summary.merge(mean_accuracy, on=['block_type', 'congruency'])
summary = summary.round(1)
summary.to_csv(os.path.join(RESULTS_DIR, 'summary_by_condition.csv'), index=False)
print('\nSummary by condition:')
print(summary.to_string(index=False))

# 5. Congruency Effect Measured per Participant
person_rows = []
for participant in rt_data['participant'].unique():
    this_person = rt_data[rt_data['participant'] == participant]
    mostly_congruent_rows = this_person[this_person['block_type'] == 'mostly_congruent']
    mostly_incongruent_rows = this_person[this_person['block_type'] == 'mostly_incongruent']
    person_rows.append({
        'participant': participant,
        'on_mind_rating': this_person['on_mind_rating'].iloc[0],
        'effect_mostly_congruent_ms': congruency_effect(mostly_congruent_rows),
        'effect_mostly_incongruent_ms': congruency_effect(mostly_incongruent_rows),
        'effect_overall_ms': congruency_effect(this_person)
    })
effects = pd.DataFrame(person_rows).round(1)
effects.to_csv(os.path.join(RESULTS_DIR, 'congruency_effects_by_participant.csv'), index=False)
print('\nCongruency effect (incongruent - congruent RT, in ms) for each participant:')
print(effects.to_string(index=False))

mean_effect_mc = effects['effect_mostly_congruent_ms'].mean()
mean_effect_mi = effects['effect_mostly_incongruent_ms'].mean()
print('\nMean congruency effect, mostly congruent blocks:  ', round(mean_effect_mc, 1), 'ms')
print('Mean congruency effect, mostly incongruent blocks:', round(mean_effect_mi, 1), 'ms')

# 6. Figure 1: Congruency Effect by Condition
# Bars = mean across participants, error bars = SD across participants,
# black dots = individual participants
sd_effect_mc = effects['effect_mostly_congruent_ms'].std()
sd_effect_mi = effects['effect_mostly_incongruent_ms'].std()

plt.figure(figsize=(6, 5))
plt.bar(['Mostly congruent', 'Mostly incongruent'], [mean_effect_mc, mean_effect_mi],
        yerr=[sd_effect_mc, sd_effect_mi], capsize=6,
        color=['tab:blue', 'tab:orange'])
plt.scatter(['Mostly congruent'] * len(effects), effects['effect_mostly_congruent_ms'],
            color='black', zorder=3, label='One participant')
plt.scatter(['Mostly incongruent'] * len(effects), effects['effect_mostly_incongruent_ms'],
            color='black', zorder=3)
plt.title('Congruency effect by condition')
plt.xlabel('Condition')
plt.ylabel('Congruency effect (incongruent - congruent RT, ms)')
plt.legend()
plt.grid(axis='y', alpha=0.3)
plt.figtext(0.5, -0.02, 'Bars show the mean across participants; error bars show 1 SD across participants.',
            ha='center', fontsize=8)
plt.savefig(os.path.join(FIGURES_DIR, 'fig1_congruency_effect_by_condition.png'), dpi=200,
            bbox_inches='tight')
plt.close()

# 7. Figure 2: Distribution of RTs
congruent_rts = rt_data[rt_data['congruency'] == 'congruent']['rt_ms']
incongruent_rts = rt_data[rt_data['congruency'] == 'incongruent']['rt_ms']
bins = range(200, 820, 20)  # groups the RTs into 20 ms chunks from 200 to 800 ms

plt.figure(figsize=(7, 5))
plt.hist(congruent_rts, bins=bins, alpha=0.5, color='tab:blue', label='Congruent trials')
plt.hist(incongruent_rts, bins=bins, alpha=0.5, color='tab:orange', label='Incongruent trials')
plt.title('Distribution of reaction times')
plt.xlabel('Reaction time (ms)')
plt.ylabel('Number of trials')
plt.legend()
plt.grid(axis='y', alpha=0.3)
plt.figtext(0.5, -0.02, 'Each trial represents one correct response (all participants combined).',
            ha='center', fontsize=8)
plt.savefig(os.path.join(FIGURES_DIR, 'fig2_rt_distribution.png'), dpi=200, bbox_inches='tight')
plt.close()

print('\nTables saved in:', RESULTS_DIR)
print('Figures saved in:', FIGURES_DIR)