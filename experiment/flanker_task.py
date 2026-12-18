"""
Flanker task with a proportion-congruent manipulation
A row of five arrows, like  < < > < <  will be shown. Please respond with the exact direction of the
MIDDLE arrow using the LEFT or RIGHT arrow key on your keyboard. The outer arrows are distractors. They point
the same way (congruent trial) or the opposite way (incongruent trial).

Two kinds of blocks: 
1. Mostly congruent (80% congruent trials)
2. Mostly incongruent (20% congruent trials)
Session: Instructions -> Practice (with feedback) -> 4 main blocks in random order.
Press ESCAPE at any time to quit. Every trial is saved as soon when completed.
"""
import os
import random
from datetime import datetime
import pandas as pd
from psychopy import core, event, data
from psychopy.gui import DlgFromDict
from psychopy.visual import Window, TextStim

# PARAMETERS
FIXATION_TIME = 0.3  # '+' time shown on screen          
RESPONSE_WINDOW = 0.8  # Max time participant has to respond        
FEEDBACK_TIME = 0.5          
ITI_MIN = 0.2  # Blank pause in between trials               
ITI_MAX = 0.4                
LEFT_KEY = 'left'            
RIGHT_KEY = 'right'     
N_BLOCKS_PER_TYPE = 2  # 2 mostly congruent and 2 mostly incongruent = 4 blocks total    
TRIAL_CHOICES = [10, 30, 50, 70]     
UNIT_SIZE = 10  # Number of rows in each main conditions CSV file                
PRACTICE_TRIALS = 8         
GENDER_CHOICES = ['Female', 'Male', 'Other', 'Prefer not to say']
MIND_FIELD = 'How much is on your mind today? (1 = little, 5 = a lot)'
MIND_CHOICES = ['Prefer not to say', '1', '2', '3', '4', '5']     
PRACTICE_FILE = 'conditions_practice.csv'
BLOCK_FILES = {'mostly_congruent': 'conditions_mostly_congruent.csv',
               'mostly_incongruent': 'conditions_mostly_incongruent.csv'}
FULLSCREEN = True           
TEXT_HEIGHT = 0.04           
STIMULUS_HEIGHT = 0.1       
script_path = os.path.abspath(__file__)           
EXPERIMENT_DIR = os.path.dirname(script_path)  # Folder containing this script and CSVs 
parent_dir = os.path.dirname(EXPERIMENT_DIR)   
DATA_DIR = os.path.join(parent_dir, 'data')      
os.makedirs(DATA_DIR, exist_ok=True)  # Create data folder if it does not exist yet

# PARTICIPANT INFO
exp_info = {'Participant ID': '','Session': '1','Age': '','Gender': GENDER_CHOICES, MIND_FIELD: MIND_CHOICES,'Number of trials': TRIAL_CHOICES}
dlg = DlgFromDict(exp_info, title='Flanker Experiment: Proportion Congruent',
                  order=['Participant ID', 'Session', 'Age', 'Gender', MIND_FIELD,
                         'Number of trials'])
if not dlg.OK:
    core.quit()                                                                            

participant = str(exp_info['Participant ID']).strip().replace(' ', '_')
session = str(exp_info['Session']).strip()
age = str(exp_info['Age']).strip()
gender = exp_info['Gender']
on_mind_rating = exp_info[MIND_FIELD]
trials_per_block = int(exp_info['Number of trials'])

if trials_per_block % UNIT_SIZE != 0:                
    raise ValueError(f'Number of trials must be a multiple of {UNIT_SIZE}')
n_repeats = int(trials_per_block / UNIT_SIZE)           

start_time = datetime.now()
date_string = start_time.strftime('%Y-%m-%d %H:%M:%S')
file_time = start_time.strftime('%Y-%m-%d_%H%M%S')
filename = os.path.join(DATA_DIR, f'{participant}_session{session}_{file_time}.csv')  # Timestamp prevents overwriting earlier files from the same participant  

# WINDOW AND STIMULI
win = Window(size=[1000, 700], fullscr=FULLSCREEN, color='black', units='height')
win.mouseVisible = False
message = TextStim(win, text='', height=TEXT_HEIGHT, wrapWidth=1.4, color='white')
fixation = TextStim(win, text='+', height=0.06, color='white')
stimulus = TextStim(win, text='', height=STIMULUS_HEIGHT, color='white')
feedback = TextStim(win, text='', height=TEXT_HEIGHT * 1.5, color='white')
clock = core.Clock()

results = []   

block_types = []
for i in range(N_BLOCKS_PER_TYPE):
    block_types.append('mostly_congruent')
    block_types.append('mostly_incongruent')
random.shuffle(block_types)  # Builds and randomizes the order of the 4 main blocks

# FUNCTIONS
def save_data():
    if len(results) > 0:
        pd.DataFrame(results).to_csv(filename, index=False)

def quit_experiment(): 
    save_data()
    win.close()
    core.quit()  # Saves the progress thus far before closing if participant presses ESC

# Show a text screen and wait for Space to continue or Escape to quit
def show_message(text):
    message.text = text
    message.draw()
    win.flip()
    if 'escape' in event.waitKeys(keyList=['space', 'escape']):
        quit_experiment()

# Load trials from a conditions CSV file. Repeat how many times it shows to match block length. Make sure to shuffle the order
def load_trials(file_name, n_repeats=1):
    base_trials = data.importConditions(os.path.join(EXPERIMENT_DIR, file_name))
    trials = base_trials * n_repeats
    random.shuffle(trials)
    return trials
    
def run_block(trials, phase, block_number, block_type, show_feedback):
    for i in range(len(trials)):
        trial = trials[i]                       

        fixation.draw()  # Show the fixation cross 
        win.flip()
        core.wait(FIXATION_TIME)

        stimulus.text = trial['stimulus']  # Show the arrows
        stimulus.draw()
        event.clearEvents()  # Forget any key presses from before                         
        win.callOnFlip(clock.reset)  # Reset the clock to 0 when the arrows appear                 
        win.flip()  # Show the arrows on the screen                                  

        keys = event.waitKeys(maxWait=RESPONSE_WINDOW, keyList=[LEFT_KEY, RIGHT_KEY, 'escape'],
                              timeStamped=clock)  # Each key press comes with its time on our clock
        win.flip()  #  Clear arrows immediately after a response or timeout                                   

        if keys is None:  # No key press = participant missed                           
            response = 'none'
            rt_ms = None
            miss = 1  # Participant did not respond in time
        else:
            first_key = keys[0]  # Returns (key_name, time_in_seconds)                       
            response = first_key[0]
            rt_ms = round(first_key[1] * 1000, 1)  # Convert seconds to milliseconds    
            miss = 0 
        if response == 'escape':
            quit_experiment()
        if response == trial['correct_key']:
            correct = 1
        else:
            correct = 0

        if show_feedback:
            if miss == 1:
                feedback.text = 'Speed up'
                feedback.color = 'yellow'
            elif correct == 1:
                feedback.text = 'Correct'
                feedback.color = 'green'
            else:
                feedback.text = 'Incorrect'
                feedback.color = 'red'
            feedback.draw()
            win.flip()
            core.wait(FEEDBACK_TIME)  # Clear feedback before ITI 
            win.flip()

        trial_data = {  # Logs trial data and saves immediately so nothing gets lost on a crash
            'participant': participant,
            'session': session,
            'age': age,
            'gender': gender,
            'on_mind_rating': on_mind_rating,
            'date': date_string,
            'phase': phase,
            'block_number': block_number,
            'block_type': block_type,
            'trials_per_block': trials_per_block,
            'trial_in_block': i + 1,
            'trial_number': len(results) + 1,
            'stimulus': trial['stimulus'],
            'congruency': trial['congruency'],
            'target_direction': trial['target_direction'],
            'correct_key': trial['correct_key'],
            'response': response,
            'correct': correct,
            'miss': miss,
            'rt_ms': rt_ms}
        results.append(trial_data)                  
        save_data()

        core.wait(random.uniform(ITI_MIN, ITI_MAX))  # Set so that there is a random pause before the next trial. It prevents participants from anticipating timing

# INSTRUCTIONS
show_message(
    "Welcome!\n\n"
    "You will see a row consisting of five arrows, such as:  < < > < <\n\n"
    "Please look at the MIDDLE arrow only.\n"
    "Press the LEFT arrow key if it points left ( < ).\n"
    "Press the RIGHT arrow key if it points right ( > ).\n\n"
    "The other arrows are distractors, so try your best to ignore them.\n"
    "Respond as quickly and as accurately as you can: you only have\n"
    "a short time (less than one second) on each trial.\n\n"
    "Each trial starts with a + in the center. Keep your eyes on it.\n"
    "First, you will do a short practice with feedback shown.\n\n"
    "Press SPACE to start the practice.")
    
# PRACTICE (with feedback)
practice_trials = load_trials(PRACTICE_FILE)
run_block(practice_trials, phase='practice', block_number=0, block_type='practice',
          show_feedback=True)

show_message(
    "Practice finished!\n\n"
    f"Now for the real task: {len(block_types)} blocks of {trials_per_block} trials.\n"
    "There is no feedback from now on. You can take a short break between blocks.\n\n"
    "Get ready by placing your fingers on the LEFT and RIGHT arrow keys.\n\n"
    "Press SPACE to begin.")

# MAIN BLOCKS
block_number = 0
for block_type in block_types:
    block_number = block_number + 1  # Counts the blocks                  
    block_trials = load_trials(BLOCK_FILES[block_type], n_repeats)
    run_block(block_trials, phase='main', block_number=block_number, block_type=block_type,
              show_feedback=False)
    if block_number < len(block_types):  # Shows break screen between blocks, not after the last one              
        trials_done = block_number * trials_per_block
        show_message(f"You have finished {trials_done} of {len(block_types) * trials_per_block} trials.\n\n"
                     "Take a short break. Press SPACE to continue.")

# RESULTS SCREEN
save_data()                                          
main_data = pd.DataFrame(results)

is_main = main_data['phase'] == 'main'               
main_data = main_data[is_main]  # Excludes practice results and filters to main-task trials only                       

is_correct = main_data['correct'] == 1               
correct_trials = main_data[is_correct]  # Calculates the average RT using correct trials only

is_congruent = correct_trials['congruency'] == 'congruent'
congruent_df = correct_trials[is_congruent]
is_incongruent = correct_trials['congruency'] == 'incongruent'
incongruent_df = correct_trials[is_incongruent]

accuracy_text = 'no trials'
congruent_text = 'no correct trials'
incongruent_text = 'no correct trials'  # Set in case participants had 0 correct trials

# Calculates and formats the overall accuracy and mean RTs for the end screen
if len(main_data) > 0:
    accuracy_text = f"{main_data['correct'].mean() * 100:.0f}%"
if len(congruent_df) > 0:                            
    congruent_text = f"{congruent_df['rt_ms'].mean():.0f} ms"
if len(incongruent_df) > 0:
    incongruent_text = f"{incongruent_df['rt_ms'].mean():.0f} ms"

show_message(
    "All done. Thank you for your time!\n\n"
    f"Your accuracy: {accuracy_text}\n"
    f"Your average speed on congruent trials: {congruent_text}\n"
    f"Your average speed on incongruent trials: {incongruent_text}\n\n"
    "Most people react a little slower when the outer arrows point the opposite way.\n"
    "That difference is what this experiment measures.\n\n"
    "Press SPACE to exit.")
win.close()
core.quit()