# Flanker Experiment: Proportion Congruent 
The following repository is a complete PsychoPy experiment testing whether people adjust their attention to how often distractors appear within the task. Participants are to complete an arrow flanker task in blocks that are either mostly congruent or mostly incongruent. 

## 1. Background
In Eriksen & Eriksen (1974)’s flanker test, participants see a row of five arrows. They are then instructed to respond to the direction of the middle arrow, while ignoring the outer arrows, referred to as the flankers. There are two trials: On congruent trials, the flankers will point the same way as the middle arrow (`<<<<<`). On incongruent trials, the flankers will point the opposite way (`>><>>`). Participants are usually slower at determining the direction of the middle arrow on incongruent trials. This difference is called the congruency effect. 

### Proportion Congruent 
The congruency effect is not fixed. When conflict rarely appears, individuals are less likely to center their full attention and the effect is large. However, when conflict is common, individuals stay more alert and the effect is smaller (Gratton, Coles, & Donchin, 1992; Bugg & Crump, 2012). For this reason, this suggests that one’s attention span adjusts and varies depending on the situation. This experiment tests that idea by changing how often incongruent trials will occur. 

## 2. Hypotheses 
- Main hypothesis: Participants will show a smaller difference in reaction times between congruent and incongruent trials in mostly incongruent blocks than in mostly congruent blocks.
- Reaction times will be slower and accuracy will be lower on incongruent than on congruent trials in both block types. 
- Possible exploration: Participants who report more on their mind today (1 = little, 5 = a lot) may show a larger congruency effect. 

## 3. Task Design 
### Variables 
**Independent Variables**: 
- Congruency (congruent vs. incongruent trials) 
- Block type (mostly congruent: consists of 80% congruent trials vs. mostly incongruent: 20% congruent trials) 

**Dependent Variables:** 
- Reaction time (RT) on correct trials
- Accuracy 

### Task Structure 
1. Instructions/Welcoming screen (press Space to continue) 
2. Practice trial: 8 trials with reflected feedback (“Correct”, “Incorrect”, “Speed up”) 
3. Main task: 4 blocks with 2 mostly congruent and 2 mostly incongruent trial. There is no feedback (in a random order, break between blocks)
4. End/Results screen: Reveals participants accuracy and average RT on congruent and incongruent trials 

### Trial Sequence 
Each trial has a sequence of: fixation cross ‘+’ (300 ms), arrows (until a response or recorded as a miss with no response after 800 ms), feedback (500 ms, practice trials only), and a blank screen (200-400 ms). 

### Trials from CSV Files 
All trial information is loaded from the conditions files placed in `experiment/`:
- `conditions_practice.csv` (8 trials, half of them are congruent) 
- `conditions_mostly_congruent.csv` (10 trials: 8 congruent, 2 incongruent) 
- `conditions_mostly_incongruent.csv` (10 trials: 2 congruent, 8 incongruent) 

The two block files (`conditions_mostly_congruent.csv` and `conditions_mostly_incongruent.csv`) are repeated as many times as needed to reach the number of trials chosen in the dialog. 

### Parameters
- **FIXATION TIME** = 0.3 
- **RESPONSE WINDOW** = 0.8 
- **FEEDBACK TIME** = 0.5 
- **ITI_MIN** / **ITI_MAX** = 0.2/0.4
- **N_BLOCKS_PER_TYPE** = 2 (4 blocks total) 
- **TRIAL_CHOICES** = 10, 30, 50, 70 
- **LEFT KEY** = ‘left’
- **RIGHT KEY** = ‘right’

### Parameter Customization 
The experiment was designed with the ability to easily adjust or change any of the parameters based on the experimental design. 

### Randomization
- The order of trials inside each of the 4 blocks is shuffled every time. 
- The order of the 4 blocks is shuffled every time. 
- Left and right targets are balanced in every block 

## 4. Installation
- PsychoPy (standalone version v2026.2.3)
- Python 3.10
- A computer with a screen and keyboard

The analysis requires `pandas` and `matplotlib`, not PsychoPy.

To install the analysis dependencies: 
```bash
pip install -r requirements.txt
```

## 5. Running the Experiment
1. In PsychoPy, open the flanker_task.py file from the experiment folder.
2. Keep the three conditions_*.csv files in the same folder as `flanker_task.py`
3. Enter participant information in the dialog box (ID, Session, Age, Gender, How much is on your mind today) 
4. Set the desired number of trials per block (10, 30, 50, or 70) 
5. Follow the on-screen instructions

**A note on the number of trials per block:** 
The number of trials chosen in the dialog box is used for each of the 4 blocks (10, 30, 50, or 70 gives 40, 120, 200, or 280 trials). For full experimental use to grant real data, it is recommended to use 30 or more trials per block. The default of 10 is used for a quick test. 

### During the Experiment
- **Left arrow key**: the middle arrow points left 
- **Right arrow key**: the middle arrow points right 
- **Space**: continue on instruction and break screens
- **Escape**: quit at any time during the experiment

## 6. Data Dictionary 
One row per trial (practice and main) is saved in `data/`.

| Column | Description |
|---|---|
| `participant` | Participant ID from the dialog |
| `session` | Session number from the dialog |
| `age` | Age from the dialog |
| `gender` | Gender from the dialog |
| `on_mind_rating` | "How much is on your mind today?" from 1 (little) to 5 (a lot), or `Prefer not to say` |
| `date` | Date and time the run started |
| `phase` | `practice` or `main` |
| `block_number` | 0 for practice, 1–4 for the main blocks in the order they were run |
| `block_type` | `practice`, `mostly_congruent` or `mostly_incongruent` |
| `trials_per_block` | Number of trials per block chosen in the dialog |
| `trial_in_block` | Trial number inside its block |
| `trial_number` | Running trial number across the session |
| `stimulus` | The arrows shown (e.g. `> > < > >`) |
| `congruency` | `congruent` or `incongruent` |
| `target_direction` | Direction of the middle arrow (`left` or `right`) |
| `correct_key` | The correct key |
| `response` | The key pressed, or `none` if there was no response |
| `correct` | 1 if the response was correct, otherwise 0 |
| `miss` | 1 if there was no response in time, otherwise 0 |
| `rt_ms` | Reaction time in milliseconds (empty on misses) |

## 7. Running the Analysis
After collecting data in `data/`, open terminal and run this from the project folder:
```bash
python analysis/analyze.py
```
### Organization 
- Practice trials are excluded from the results 
- Misses that count as no response and trials with a RT that is recorded under 200 ms are excluded from the results
- Errors are excluded from the RT analysis but they will still count toward the accuracy 

### Files Produced 
**Tables** are saved in `results/`
- `summary_by_condition.csv`: mean RT, SD, sample size (n), and accuracy for each block type and trial type
- `congruency_effects_by_participant.csv`: each participant’s congruency effect (incongruent RT minus congruent RT) in each block type, plus their “on your mind” rating

**Figures** are saved in results/figures/:
- `fig1_congruency_effect_by_condition.png`: the congruency effect in each condition (the test of the main hypothesis). The bars show the mean, error bars show 1 SD across participants, and the dots are individual participants. 
- `fig2_rt_distribution.png`: overlapping histogram of single-trial RTs on congruent and incongruent trials. 

## 8. Results 

**A note on the data: 3 participants (one completed 30 trials per block and two completed 10). 196 of 200 main trials were used for RT. Results are descriptive.** 

### Reaction time by congruency and block type 
Participants' RT was slower on incongruent (arrows pointed in different directions) than on congruent (arrows pointed in the same direction) trials in both block types (mostly congruent: 444.9 vs. 368.4 ms while mostly incongruent: 440.0 vs. 368.9 ms). 
Participants were also highly accurate:

- 100% on congruent trials
- 97.2% on incongruent trials in mostly congruent blocks
- 96.5% on incongruent trials in mostly incongruent blocks

### Congruency effect by condition
The difference between reaction times for congruent and incongruent trials was: 
- Mostly congruent blocks had an average time of 76.6 ms (SD = 18.2). 
- Mostly incongruent blocks had an average time of 71.1 ms (SD = 7.1). 
As predicted in the main hypothesis, 2 out of 3 participants showed a smaller effect in the mostly incongruent condition. 
(Participant 1: 88.3 vs 66.0 ms; Participant 3: 85.8 vs 68.2 ms; Participant 2 revealed the opposite: 55.6 vs 79.2 ms)
However, because there were only 3 participants and a small number of trials, the results should be treated as suggestive, not conclusive. 

![Congruency effect by condition](results/figures/fig1_congruency_effect_by_condition.png)

### Distribution of reaction times 
Participants' reaction times were generally between 322 and 610 milliseconds, with the middle half of responses during the experiment taking between 364 and 429 milliseconds. 
Participants tended to respond more slowly to incongruent arrows than congruent arrows. There were also a few particularly slow responses in incongruent trials.

![Distribution of reaction time](results/figures/fig2_rt_distribution.png)

### On-your-mind rating
Ratings were either 2 or 3, so there was too little range to conclusively determine anything about whether it relates to the congruency effect.

**Thank you, enjoy the experiment!**

## References
- Bugg, J. M., & Crump, M. J. (2012). In Support of a Distinction between Voluntary and Stimulus-Driven Control: A Review of the Literature on Proportion Congruent Effects. Frontiers in psychology, 3, 367. https://doi.org/10.3389/fpsyg.2012.00367
- Eriksen, B. A., & Eriksen, C. W. (1974). Effects of Noise Letters Upon the Identification of a Target Letter in a Nonsearch Task. Perception & Psychophysics, 16(1), 143–149. https://doi.org/10.3758/BF03203267
- Gratton, G., Coles, M. G. H., & Donchin, E. (1992). Optimizing the use of information: Strategic control of activation of responses. Journal of Experimental Psychology: General, 121(4), 480–506. https://doi.org/10.1037/0096-3445/121.4.480
