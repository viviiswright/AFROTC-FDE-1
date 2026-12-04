from dataclasses import dataclass, field
from drafter import (
    route,
    start_server,
    set_website_title,
    set_site_information,
    hide_debug_information,
    set_website_framed,
    Page,
    TextBox,
    CheckBox,
    Button,
    Row,
    Header,
    Text,
    LineBreak,
)

set_website_title("AFROTC Flight Drill Evaluation (FDE) Game")
set_site_information(
    author="Viviana Wright",
    description="AFROTC FDE game to train cadets.",
    sources="DAFPAM 34-1203.",
    planning=["Message_to_the_TA.pdf", "Final_Project_1_Design.pdf", "Final_Project_0_Pick_a_Problem.pdf", "Final_Project_3_Feedback.pdf", "Final_Project_4_Update.pdf"],
    links=["https://github.com/viviiswright/AFROTC-FDE-1"],
)
set_website_framed(False)


from dataclasses import dataclass
from drafter import (
    route,
    start_server,
    assert_equal,
    set_website_title,
    set_site_information,
    hide_debug_information,
    set_website_framed,
    Page,
    TextBox,
    CheckBox,
    Button,
    Row,
    Header,
    Text,
    LineBreak,
    Table,
    HorizontalRule,
)

set_website_title("AFROTC Flight Drill Evaluation (FDE) Game")
set_site_information(
    author="Viviana Wright",
    description="AFROTC FDE game to train cadets.",
    sources="DAFPAM 34-1203.",
    planning=["Message_to_the_TA.pdf", "Final_Project_1_Design.pdf", "Final_Project_0_Pick_a_Problem.pdf"],
    links=["https://github.com/viviiswright/your-repository"],
)
set_website_framed(False)

# these are ordered clockwise, to better adjust to commands that turn 90 degrees
cardinal_directions: tuple[str, ...] = ("NORTH", "EAST", "SOUTH", "WEST")

# this stores the 20 commands as five part tuples, outlined in DrillMovement below
command_data: tuple[tuple[int, str, str, str, str], ...] = (
    (1, "Left Face", "Halted", "ANY", "NONE"),
    (2, "Right Face", "Halted", "ANY", "NONE"),
    (3, "About Face", "Halted", "ANY", "NONE"),
    (4, "Parade Rest", "Halted", "ANY", "Attention"),
    (5, "Attention", "Halted", "ANY", "NONE"),
    (6, "Cover", "Halted", "Column Formation", "NONE"),
    (7, "Forward March", "ANY", "ANY", "NONE"),
    (8, "Half Step", "Marching", "ANY", "NONE"),
    (9, "Mark Time", "Marching", "ANY", "NONE"),
    (10, "Change Step", "Marching", "ANY", "NONE"),
    (11, "Flight Halt", "Marching", "ANY", "Cover"),
    (12, "Left Flank", "Marching", "ANY", "NONE"),
    (13, "Right Flank", "Marching", "ANY", "NONE"),
    (14, "To the Rear", "Marching", "ANY", "NONE"),
    (15, "Column Left", "Marching", "Column Formation", "Forward March"),
    (16, "Column Right", "Marching", "Column Formation", "Forward March"),
    (17, "Present Arms", "Halted", "ANY", "Order Arms"),
    (18, "Order Arms", "Halted", "ANY", "NONE"),
    (19, "Left Step", "Halted", "ANY", "Flight Halt"),
    (20, "Right Step", "Halted", "ANY", "Flight Halt"),
)
# WAY easier than writing 20 if statements with all the rules

@dataclass
class DrillMovement:
    """The blueprint for one drill command on the checklist, and its completion state."""
    number: int
    name: str
    required_stance: str
    required_formation: str
    mandatory_followup: str
    completed: bool #this tracks if it has been called or not (✅ or ⬜)


@dataclass
class State:
    """Stores the flight's orientation, score, feedback, and command checklist."""
    flight_name: str #tracks flight name
    score: int #tracks current score (out of 100)
    stance: str
    facing: str
    formation: str
    required_next_command: str #tracks if there's a required "next command" or NONE
    feedback: str #contains the infraction message at the top of the FDE page
    show_hints: bool #tracks if the HINT button highlights correct options
    movements: list[DrillMovement] #contains all 20 command objects

# Below are the orientation helper functions!

def build_initial_movements() -> list[DrillMovement]: #takes no inputs, returns list of dataclass objects
    """Loops through command_data and make a new list of 20 uncompleted DrillMovements."""
    movements: list[DrillMovement] = [] #creates empty list named movements to store objects
    for num, name, stance, formation, followup in command_data:
        movements.append(
            DrillMovement(
                number=num,
                name=name,
                required_stance=stance,
                required_formation=formation,
                mandatory_followup=followup,
                completed=False,
            )
        )
    return movements #after 20 passes, movements holds all 20 DrillMovement objects
#purpose = to check if .completed is ⬜ or ✅, and to verify the rules

def create_initial_state() -> State:
    """Makes a new default starting State for a new FDE session."""
    return State(
        flight_name="Alpha",
        score=100,
        stance="Halted",
        facing="NORTH",
        formation="Line Formation",
        required_next_command="NONE",
        feedback="Enter a command number (1-20) to begin.",
        show_hints=False,
        movements=build_initial_movements(),
    )
#this resets the score, the flight_name, the orientation, etc for a fresh start.

def rotate_facing(current_facing: str, degrees: int) -> str:
    """Return the new cardinal direction after turning by 90, 180, or 270 degrees."""
    index = cardinal_directions.index(current_facing)
    steps = degrees // 90
    new_index = (index + steps) % 4
    return cardinal_directions[new_index]
#this updates the facing direction after facing movements are called

def flip_formation(current_formation: str) -> str:
    """Toggle between Line Formation and Column Formation."""
    if current_formation == "Line Formation":
        return "Column Formation"
    return "Line Formation"
#this switches from line to column formation (only left/right face + left/right flank)

def find_movement(movements: list[DrillMovement], cmd_num: int) -> DrillMovement:
    """Locate and return the DrillMovement matching the given command number."""
    for movement in movements:
        if movement.number == cmd_num:
            return movement
    return movements[0]
#loops through state.movements to find the DrillMovement that matches the input number (1-20).

def is_command_valid(state: State, movement: DrillMovement) -> tuple[bool, str]:
    """Verify whether a movement matches the flight's current orientation rules/if it is legal."""
    if state.required_next_command != "NONE":
        if movement.name != state.required_next_command:
            msg = (
                f"Infraction (-5 pts): You must call "
                f"'{state.required_next_command}' immediately next!"
            )
            return False, msg
        return True, ""
#checks if command called requires a mandatory follow-up, if follow-up is correct, True, if follow-up is wrong, instant feedback
    if movement.name in ("Attention", "Order Arms"): #redacts 
        msg = (
            f"Infraction (-5 pts): '{movement.name}' can only be called "
            f"to release the flight from a locked posture."
        )
        return False, msg
#stops player from calling Attention or Order Arms when the flight isn't in Parade Rest or Present Arms
    if movement.required_stance != "ANY" and state.stance != movement.required_stance:
        msg = (
            f"Infraction (-5 pts): '{movement.name}' requires Stance = "
            f"{movement.required_stance}, but Stance = {state.stance}."
        )
        return False, msg
#first checks if the required_stance is ANY (Forward March bypasses), then checks if state.stance is different than movement.required_stance
    if (
        movement.required_formation != "ANY"
        and state.formation != movement.required_formation
    ):
        msg = (
            f"Infraction (-5 pts): '{movement.name}' requires Formation = "
            f"{movement.required_formation}, but Formation = {state.formation}."
        )
        return False, msg
#checks if the flight's current formation matches the commands allowed formation
    return True, ""
#when a command passes through the 4 if statements, without returning False, the command is legal

def apply_movement_effects(state: State, movement: DrillMovement) -> None:
    """Modifies flight stance, facing, formation, and lock-ins after the command is verified legal."""
    name = movement.name
    state.required_next_command = movement.mandatory_followup
    if name == "Left Face":
        state.facing = rotate_facing(state.facing, 270)
        state.formation = flip_formation(state.formation)
    elif name == "Right Face":
        state.facing = rotate_facing(state.facing, 90)
        state.formation = flip_formation(state.formation)
    elif name == "About Face":
        state.facing = rotate_facing(state.facing, 180)
    elif name == "Forward March":
        state.stance = "Marching"
    elif name == "Flight Halt":
        state.stance = "Halted"
    elif name == "Left Flank":
        state.facing = rotate_facing(state.facing, 270)
        state.formation = flip_formation(state.formation)
    elif name == "Right Flank":
        state.facing = rotate_facing(state.facing, 90)
        state.formation = flip_formation(state.formation)
    elif name == "To the Rear":
        state.facing = rotate_facing(state.facing, 180)
    elif name == "Column Left":
        state.facing = rotate_facing(state.facing, 270)
    elif name == "Column Right":
        state.facing = rotate_facing(state.facing, 90)
    elif name in ("Left Step", "Right Step"):
        state.stance = "Side-Stepping" #easiest way to visually describe this. only stance changes.
#this function updates the 3 orientation facets after legal command is called

def build_checklist_rows(state: State) -> list[list[str]]:
    """Build table rows for all 20 commands, highlighting valid ones when HINT is on."""
    rows: list[list[str]] = [["Status", "#", "Drill Command", "Hint"]]
    for movement in state.movements:
        box = "✅" if movement.completed else "⬜"
        valid_now, _ = is_command_valid(state, movement)
        hint_marker = "HIGHLIGHTED (Valid Now)" if (state.show_hints and valid_now) else ""
        rows.append([box, str(movement.number), movement.name, hint_marker])
    return rows
#loops through the 20 DrillMovement objects. makes rows for the Table (+ new section: Hint)

def all_commands_completed(movements: list[DrillMovement]) -> bool:
    """Return True if all 20 drill movements have been completed."""
    for movement in movements:
        if not movement.completed:
            return False
    return True
#loops through state.movements to see if all the commands are completed + auto-ends the game.

def count_incomplete_commands(movements: list[DrillMovement]) -> int:
    """Count how many drill movements still have a ⬜ checkbox."""
    remaining = 0
    for movement in movements:
        if not movement.completed:
            remaining += 1
    return remaining
#loops through, tracks how many ⬜'s remain, -5 points for each if game ends early.

@route
def index(state: State) -> Page:
    """Page 1 TITLE: Display the welcome screen and INSTRUCTIONS button."""
    return Page(state, [
            Header("AFROTC Flight Drill Evaluation Game"),
            LineBreak(),
            Text("Welcome cadet! Practice calling all 20 FDE movements. "
                'Click "INSTRUCTIONS" to learn more about your objective.'),
            LineBreak(),
            LineBreak(),
            Button("INSTRUCTIONS", instructions),
        ],)

@route
def instructions(state: State) -> Page:
    """Page 2 TITLE -> INSTRUCTIONS: Explain mission, terms, and 3 orientation facets."""
    return Page(state, [
            Header("Instructions"),
            LineBreak(),
            Text(
                "Mission: correctly call 20 drill commands, based on the current "
                '"orientation" of the Flight. Click "DRILL RULES" to learn more '
                "about the 20 commands, and when they can be called based on the "
                "Flight's Current Orientation."),
            LineBreak(),
            "Flight: people who follow your drill commands.",
            LineBreak(),
            "FDE: a graded examination to test your drill knowledge.",
            LineBreak(),
            LineBreak(),
            "### 3 Facets of Flight Orientation:",
            LineBreak(),
            (
                "1. Stance: If the Flight is moving, Stance = Marching. "
                "If the Flight is standing still, Stance = Halted."
            ),
            LineBreak(),
            "2. Facing: Is the Flight facing North, South, East, or West?",
            LineBreak(),
            (
                "3. Formation: The shape of the Flight. Column formation = troops "
                "line up behind one another. Line formation = troops are side-by-side."
            ),
            LineBreak(),
            LineBreak(),
            ('Feeling confident? Click "SETUP FLIGHT" to skip the Drill Rules, '
                "and get ready to call commands!"
            ),
            LineBreak(),
            LineBreak(),
            Button("DRILL RULES", drill_rules),
            Button("SETUP FLIGHT", setup_flight),
        ],
    )


@route
def drill_rules(state: State) -> Page:
    """Page 3 INSTRUCTIONS -> DRILL RULES: Organized reference for all 20 commands."""
    return Page(state, [
            Header("Drill Rules"),
            LineBreak(),
            Text(
                "To call commands, type a number between 1-20 in the textbox. "
                "Each number corresponds to a different command."
            ),
            LineBreak(),
            HorizontalRule(),
            "Stationary Facing and Posture (6 commands):",
            "1.Left Face, 2.Right Face, 3.About Face, 4.Parade Rest, 5.Attention, 6.Cover",
            LineBreak(),
            "When to call: when Stance = Halted",
            LineBreak(),
            Table(
                [
                    ["#", "Command", "How They Work"],
                    [
                        "1-2",
                        "Left Face / Right Face",
                        "Pivots the flight 90 degrees left or right. Flips Formation between Line and Column.",
                    ],
                    [
                        "3",
                        "About Face",
                        "Pivots the flight 180 degrees. Keeps the current formation the same.",
                    ],
                    [
                        "4",
                        "Parade Rest",
                        "Relaxes the flight from Attention. You must call Attention before calling any other command.",
                    ],
                    [
                        "5",
                        "Attention",
                        "Snaps the flight back to attention from Parade Rest.",
                    ],
                    [
                        "6",
                        "Cover",
                        "Aligns cadets front-to-back. Can only be called when Formation = Column.",
                    ],
                ]
            ),
            LineBreak(),
            "Basic Marching and Pace Control (5 commands):",
            "7.Forward March, 8.Half Step, 9.Mark Time, 10.Change Step, 11.Flight Halt",
            LineBreak(),
            "When to call: when Stance = Marching (Forward March also works from Halted)",
            LineBreak(),
            Table(
                [
                    ["#", "Command", "How They Work"],
                    [
                        "7",
                        "Forward March",
                        "Steps into normal marching from Attention (or returns to normal steps from Half Step, Mark Time, or a Column turn). Stance can be Marching or Halted.",
                    ],
                    [
                        "8",
                        "Half Step",
                        "Cuts marching pace in half, to 12-inch steps.",
                    ],
                    [
                        "9",
                        "Mark Time",
                        "Marches in place. Has no affect on orientation.",
                    ],
                    [
                        "10",
                        "Change Step",
                        "Adjusts footwork to get back in step. Has no affect on Stance/Facing/Formation.",
                    ],
                    [
                        "11",
                        "Flight Halt",
                        "Stops any marching or side-stepping movement and returns the flight Stance to Halted.",
                    ],
                ]
            ),
            LineBreak(),
            "Marching Turns — Flanks vs. Columns (5 commands):",
            "12.Left Flank, 13.Right Flank, 14.To the Rear, 15.Column Left, 16.Column Right",
            LineBreak(),
            "When to call: when Stance = Marching",
            LineBreak(),
            Table(
                [
                    ["#", "Command", "How They Work"],
                    [
                        "12-13",
                        "Left Flank / Right Flank",
                        "Every cadet turns 90 degrees at the same time in any formation. Flips Formation between Line and Column, and Stance = Marching.",
                    ],
                    [
                        "14",
                        "To the Rear",
                        "Every cadet turns 180 degrees at the same time in any formation, and Stance = Marching.",
                    ],
                    [
                        "15-16",
                        "Column Left / Column Right",
                        "Wheels the flight 90 degrees around a corner. Can only be called when Formation = Column, Stance = Marching, and you must call Forward March immediately afterward, before any other command.",
                    ],
                ]
            ),
            LineBreak(),
            'Paired "Lock-In" Commands (4 commands):',
            "17.Present Arms, 18.Order Arms, 19.Left Step, 20.Right Step",
            LineBreak(),
            "When to call: when Stance = Halted",
            LineBreak(),
            Table(
                [
                    ["#", "Command", "How They Work"],
                    [
                        "17",
                        "Present Arms",
                        "Commands the Flight to salute. You must call Order Arms before doing anything else.",
                    ],
                    [
                        "18",
                        "Order Arms",
                        "Ends the salute and returns the flight to Attention.",
                    ],
                    [
                        "19-20",
                        "Left Step / Right Step",
                        "The entire Flight starts side-stepping left or right. You must call Flight Halt next to stop them.",
                    ],
                ]
            ),
            LineBreak(),
            LineBreak(),
            LineBreak(),
            LineBreak(),
            HorizontalRule(),
            (
                'To reduce confusion, a checklist with all 20 commands, and a button '
                'called "HINT" will be available at all times throughout the FDE. '
                'If you are stuck, clicking "HINT" will highlight the possible '
                "commands (for example, when Stance = Halted, Facing/Posture). "
                "When there is a command with a mandatory followup, such as Parade "
                "Rest, the next command to be highlighted will be Attention."
            ),
            LineBreak(),
            LineBreak(),
            Button("BACK", instructions),
            Button("SETUP FLIGHT", setup_flight),
        ],
    )


@route
def setup_flight(state: State) -> Page:
    """Page 4 INSTRUCTIONS -> SETUP FLIGHT: Configure Flight Name and review rules."""
    return Page(state, [
            Header("Setup Flight"),
            LineBreak(),
            Text("Flight Name:"),
            TextBox("flight_name", state.flight_name),
            LineBreak(),
            Text("Enable HINT highlights at start:"),
            CheckBox("show_hints", state.show_hints),
            LineBreak(),
            LineBreak(),
            Text("Below is your starting orientation."),
            LineBreak(),
            Text("Stance = Halted     |     Facing = NORTH     |     Formation = Line Formation"),
            LineBreak(),
            LineBreak(),
            (
                "Remember, the mission is to correctly issue all 20 Drill Commands! "
                "If you call a command incorrectly, 5 points will be redacted from "
                "your Final Score. There is no way to earn points back, so try to "
                'limit your mistakes. Click the "HINT" button if you are stuck!'
            ),
            LineBreak(),
            LineBreak(),
            Button("DRILL RULES", drill_rules),
            Button("BEGIN FDE", start_fde),
        ],
    )

@route
def start_fde(state: State, flight_name: str, show_hints: bool) -> Page:
    """Save the chosen Flight Name and hint toggle, then open BEGIN FDE."""
    cleaned_name = flight_name.strip()
    if cleaned_name != "":
        state.flight_name = cleaned_name
    else:
        state.flight_name = "Alpha"
    state.show_hints = show_hints
    return begin_fde(state)


@route
def begin_fde(state: State) -> Page:
    """Page 5 SETUP FLIGHT -> BEGIN FDE: Main evaluation screen and 20-item checklist."""
    status_line = (
        f"Score: {state.score}/100     |     Stance = {state.stance}     |     "
        f"Facing = {state.facing}     |     Formation = {state.formation}"
    )
    checklist_table = Table(build_checklist_rows(state))

    return Page(state, [
            Header(f" {state.flight_name} Flight — FDE"),
            LineBreak(),
            status_line,
            LineBreak(),
            f"Feedback: {state.feedback}",
            LineBreak(),
            LineBreak(),
            Text("Enter Command Number (1-20):"),
            TextBox("command_input", ""),
            Button("SUBMIT COMMAND", submit_command),
            Button("HINT", activate_hint),
            Button("Finish Evaluation", finish_evaluation),
            LineBreak(),
            LineBreak(),
            checklist_table,
        ],
    )


@route
def activate_hint(state: State) -> Page:
    """Highlight valid commands in the checklist and show targeted follow-up feedback."""
    state.show_hints = True
    if state.required_next_command == "Forward March":
        state.feedback = (
            "HINT: Forward March (7) must be called immediately after every "
            "Column Left and Column Right!"
        )
    elif state.required_next_command != "NONE":
        state.feedback = (
            f"HINT: Mandatory follow-up required! Call '{state.required_next_command}' next."
        )
    else:
        state.feedback = (
            f"HINT: Highlighted commands below match Stance = {state.stance} "
            f"and Formation = {state.formation}."
        )
    return begin_fde(state)


@route
def submit_command(state: State, command_input: str) -> Page:
    """Process the entered command number (1-20), update checkboxes, or deduct 5 pts."""
    cleaned = command_input.strip()
    if not cleaned.isdigit():
        state.feedback = "Invalid input: Please enter a number between 1 and 20."
        return begin_fde(state)

    cmd_num = int(cleaned)
    if cmd_num < 1 or cmd_num > 20:
        state.feedback = f"Out of range: {cmd_num} is not between 1 and 20."
        return begin_fde(state)

    movement = find_movement(state.movements, cmd_num)
    valid, error_msg = is_command_valid(state, movement)

    if not valid:
        state.score = max(0, state.score - 5)
        state.feedback = error_msg
        return begin_fde(state)

    apply_movement_effects(state, movement)
    movement.completed = True
    state.show_hints = False
    state.feedback = f"Correct! Executed '{movement.name}'."

    if all_commands_completed(state.movements):
        return final_score(state)

    return begin_fde(state)


@route
def finish_evaluation(state: State) -> Page:
    """Redact 5 points for every ⬜ remaining and travel to the FINAL SCORE page."""
    remaining = count_incomplete_commands(state.movements)
    if remaining > 0:
        state.score = max(0, state.score - (remaining * 5))
    return final_score(state)


@route
def final_score(state: State) -> Page:
    """Page 6 BEGIN FDE -> FINAL SCORE: Display final score and pass/fail message."""
    if state.score >= 75:
        result_message = (
            f"Congratulations {state.flight_name} Flight! "
            "You have passed the examination."
        )
    else:
        result_message = (
            f"Oh no! {state.flight_name} Flight received a score below 75. "
            "Play again for a better score."
        )

    return Page(state, [
            Header(f"{state.flight_name} Flight has completed the Flight Drill Evaluation."),
            LineBreak(),
            Text(f"final_score: {state.score}/100"),
            LineBreak(),
            result_message,
            LineBreak(),
            LineBreak(),
            Button("PLAY AGAIN", play_again),
        ],
    )


@route
def play_again(state: State) -> Page:
    """Reset the State to defaults and travel back to the TITLE page."""
    clean = create_initial_state()
    state.flight_name = clean.flight_name
    state.score = clean.score
    state.stance = clean.stance
    state.facing = clean.facing
    state.formation = clean.formation
    state.required_next_command = clean.required_next_command
    state.feedback = clean.feedback
    state.show_hints = clean.show_hints
    state.movements = clean.movements
    return index(state)



assert_equal(rotate_facing("NORTH", 90), "EAST")
assert_equal(rotate_facing("NORTH", 180), "SOUTH")
assert_equal(rotate_facing("NORTH", 270), "WEST")
assert_equal(flip_formation("Line Formation"), "Column Formation")
assert_equal(flip_formation("Column Formation"), "Line Formation")
assert_equal(count_incomplete_commands(build_initial_movements()), 20)
assert_equal(all_commands_completed(build_initial_movements()), False)

test_state = create_initial_state()
assert_equal(isinstance(index(test_state), Page), True)
assert_equal(isinstance(instructions(test_state), Page), True)
assert_equal(isinstance(drill_rules(test_state), Page), True)
assert_equal(isinstance(setup_flight(test_state), Page), True)

start_fde(test_state, "Bravo", False)
assert_equal(test_state.flight_name, "Bravo")
assert_equal(isinstance(begin_fde(test_state), Page), True)

# Valid Right Face (turns EAST, flips to Column Formation)
submit_command(test_state, "2")
assert_equal(test_state.facing, "EAST")
assert_equal(test_state.formation, "Column Formation")
assert_equal(test_state.score, 100)

# Invalid Column Left while Halted (-5 pts)
submit_command(test_state, "15")
assert_equal(test_state.score, 95)

# Valid Forward March -> Column Left -> HINT -> Forward March
submit_command(test_state, "7")
assert_equal(test_state.stance, "Marching")
submit_command(test_state, "15")
assert_equal(test_state.required_next_command, "Forward March")
activate_hint(test_state)
assert_equal(test_state.show_hints, True)
submit_command(test_state, "7")
assert_equal(test_state.required_next_command, "NONE")

# Early finish penalty and reset check
finish_evaluation(test_state)
assert_equal(isinstance(final_score(test_state), Page), True)
play_again(test_state)
assert_equal(test_state.score, 100)
assert_equal(test_state.facing, "NORTH")

start_server(create_initial_state())
