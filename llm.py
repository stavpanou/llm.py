import os
import json
from typing import Optional, Dict, List
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# ==============================================================================
# 1. ΟΛΕΣ ΟΙ ΠΕΡΙΠΤΩΣΕΙΣ (0 tokens: μένουν τοπικά στην Python)
# ==============================================================================
CASES = {
    0: {
        "name": "GREETING",
        "commands": [
            {"type": "say", "text": "Γεια σου! Είμαι ο βοηθός σου για την αλλαγή λάστιχου. Όταν είσαι έτοιμος, πες μου να ξεκινήσουμε από το βήμα 1."}
        ],
    },
    100: {
        "name": "FAREWELL",
        "commands": [
            {"type": "say", "text": "Μπράβο, ολοκλήρωσες την αλλαγή λάστιχου! Θυμήσου να πας σύντομα σε βουλκανιζατέρ. Καλό δρόμο!"}
        ],
    },
    1: {
        "name": "STEP_1_SAFETY",
        "step": 1,
        "commands": [
            {"type": "show_step", "step_number": 1},
            {"type": "say", "text": "Βήμα 1: Βεβαιώσου ότι είσαι σε επίπεδο έδαφος, άναψε αλάρμ, τράβα δυνατά το χειρόφρενο και βάλε πρώτη ταχύτητα ή P."}
        ],
    },
    2: {
        "name": "STEP_2_TOOLS",
        "step": 2,
        "commands": [
            {"type": "show_step", "step_number": 2},
            {"type": "say", "text": "Βήμα 2: Άνοιξε το πορτ-μπαγκάζ και βγάλε έξω τη ρεζέρβα, τον γρύλο και το κλειδί για τα μπουλόνια."}
        ],
    },
    3: {
        "name": "STEP_3_LOOSEN_BOLTS",
        "step": 3,
        "commands": [
            {"type": "show_step", "step_number": 3},
            {"type": "show_arrow", "target": "bolts"},
            {"type": "say", "text": "Βήμα 3: Πριν σηκώσεις το αμάξι, χαλάρωσε λίγο τα μπουλόνια γυρνώντας το κλειδί αριστερόστροφα. Μην τα βγάλεις τελείως ακόμα."}
        ],
    },
    4: {
        "name": "STEP_4_LIFT_CAR",
        "step": 4,
        "commands": [
            {"type": "show_step", "step_number": 4},
            {"type": "show_arrow", "target": "jack_point"},
            {"type": "say", "text": "Βήμα 4: Βάλε τον γρύλο στο μεταλλικό σημείο στήριξης κάτω από το αμάξωμα και σήκωσε μέχρι η ρόδα να απέχει 5 εκατοστά από το έδαφος."}
        ],
    },
    5: {
        "name": "STEP_5_REMOVE_TIRE",
        "step": 5,
        "commands": [
            {"type": "show_step", "step_number": 5},
            {"type": "show_arrow", "target": "bolts"},
            {"type": "say", "text": "Βήμα 5: Τώρα ξεβίδωσε τελείως τα μπουλόνια, κράτησέ τα σε ασφαλές σημείο και τράβα έξω το σκασμένο λάστιχο."}
        ],
    },
    6: {
        "name": "STEP_6_MOUNT_SPARE",
        "step": 6,
        "commands": [
            {"type": "show_step", "step_number": 6},
            {"type": "show_arrow", "target": "spare_tire"},
            {"type": "say", "text": "Βήμα 6: Τοποθέτησε τη ρεζέρβα ευθυγραμμίζοντας τις τρύπες και βίδωσε τα μπουλόνια με το χέρι μέχρι να πιάσουν."}
        ],
    },
    7: {
        "name": "STEP_7_LOWER_AND_TIGHTEN",
        "step": 7,
        "commands": [
            {"type": "show_step", "step_number": 7},
            {"type": "show_arrow", "target": "bolts"},
            {"type": "say", "text": "Βήμα 7: Κατέβασε το αμάξι με τον γρύλο, βγάλε τον γρύλο και σφίξε δυνατά τα μπουλόνια χιαστί, σε σχήμα αστεριού."}
        ],
    },
    10: {
        "name": "LOCATE_BOLTS",
        "commands": [
            {"type": "show_arrow", "target": "bolts"},
            {"type": "say", "text": "Τα μπουλόνια βρίσκονται στο κέντρο της ζάντας. Ακολούθησε το βελάκι."}
        ],
    },
    11: {
        "name": "LOCATE_JACK_POINT",
        "commands": [
            {"type": "show_arrow", "target": "jack_point"},
            {"type": "say", "text": "Ο γρύλος μπαίνει στη μεταλλική εγκοπή κάτω από το αμάξωμα, δίπλα στη ρόδα. Κοίτα το βελάκι."}
        ],
    },
    12: {
        "name": "LOCATE_WRENCH",
        "commands": [
            {"type": "show_arrow", "target": "lug_wrench"},
            {"type": "say", "text": "Το κλειδί των μπουλονιών βρίσκεται εκεί που δείχνει το βελάκι."}
        ],
    },
    13: {
        "name": "LOCATE_SPARE",
        "commands": [
            {"type": "show_arrow", "target": "spare_tire"},
            {"type": "say", "text": "Η ρεζέρβα βρίσκεται εκεί που δείχνει το βελάκι."}
        ],
    },
    20: {"name": "NEXT_STEP", "commands": []},
    21: {"name": "PREVIOUS_STEP", "commands": []},
    22: {"name": "REPEAT_STEP", "commands": []},
    30: {
        "name": "HELP_STUCK_BOLT",
        "commands": [
            {"type": "say", "text": "Αν το μπουλόνι έχει κολλήσει, βεβαιώσου ότι γυρνάς αριστερόστροφα και βάλε το βάρος του σώματός σου ή πάτα προσεκτικά με το πόδι στο κλειδί."}
        ],
    },
    31: {
        "name": "HELP_TIGHTEN_PATTERN",
        "commands": [
            {"type": "say", "text": "Σφίξε πάντα τα μπουλόνια χιαστί, δηλαδή το ένα απέναντι από το άλλο, ώστε η ρόδα να πατήσει ίσια."}
        ],
    },
    99: {
        "name": "OFF_TOPIC",
        "commands": [
            {"type": "say", "text": "Μπορώ να σε βοηθήσω μόνο με την αλλαγή λάστιχου. Πες μου σε ποιο βήμα χρειάζεσαι βοήθεια."}
        ],
    },
}

# ==============================================================================
# 2. ΚΑΝΟΝΕΣ ΠΡΟΑΠΑΙΤΟΥΜΕΝΩΝ (ΑΣΦΑΛΕΙΑ)
# ==============================================================================
PREREQUISITES = {
    3: (1, "Πριν χαλαρώσεις τα μπουλόνια, πρέπει πρώτα να τραβήξεις χειρόφρενο και να ασφαλίσεις το αμάξι (Βήμα 1)."),
    4: (3, "Περίμενε! Πριν σηκώσεις το αμάξι με τον γρύλο, πρέπει πρώτα να χαλαρώσεις λίγο τα μπουλόνια όσο η ρόδα πατάει κάτω (Βήμα 3)."),
    5: (4, "Μην βγάλεις ακόμα τα μπουλόνια! Πρέπει πρώτα να σηκώσεις το αμάξι με τον γρύλο (Βήμα 4)."),
    6: (5, "Πρέπει πρώτα να αφαιρέσεις το σκασμένο λάστιχο (Βήμα 5) πριν βάλεις τη ρεζέρβα."),
    7: (6, "Πρέπει πρώτα να τοποθετήσεις τη ρεζέρβα και να πιάσεις τα μπουλόνια με το χέρι (Βήμα 6) πριν κατεβάσεις το αμάξι."),
}

# ==============================================================================
# 3. TOOL CALLING ΓΙΑ OPENAI (ΜΟΝΟ ΑΡΙΘΜΟΣ ΠΕΡΙΠΤΩΣΗΣ)
# ==============================================================================
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "select_case",
            "description": "Selects the exact numeric case_id matching the user's request.",
            "parameters": {
                "type": "object",
                "properties": {
                    "case_id": {
                        "type": "integer",
                        "enum": [0, 1, 2, 3, 4, 5, 6, 7, 10, 11, 12, 13, 20, 21, 22, 30, 31, 99, 100],
                    }
                },
                "required": ["case_id"],
            },
        },
    }
]

SYSTEM_PROMPT = """You are an AR car-tire-change classifier. Map Greek user input to ONE case_id via select_case:
0: Greeting (hello/start)
1: Step 1 safety/handbrake
2: Step 2 get tools/spare
3: Step 3 loosen bolts
4: Step 4 lift car with jack
5: Step 5 remove bolts & flat tire
6: Step 6 mount spare tire
7: Step 7 lower car & tighten bolts
10: Where are bolts
11: Where to put jack
12: Where is wrench
13: Where is spare tire
20: Done/next step
21: Go back/previous step
22: Repeat current step
30: Bolt stuck / direction to loosen
31: How/order to tighten bolts
99: Off-topic / unrelated
100: Goodbye / finished all"""

# ==============================================================================
# 4. ΚΥΡΙΑ ΣΥΝΑΡΤΗΣΗ ΠΟΥ ΚΑΛΕΙ ΤΟ main.py
# ==============================================================================
def get_ai_commands(
    user_text: str,
    current_step: int,
    detected_objects: Optional[Dict[str, List[float]]] = None
) -> dict:
    obj_names = list(detected_objects.keys()) if detected_objects else []
    prompt = f"Current step: {current_step}. Visible objects: {obj_names}. User: {user_text}"

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
            tools=TOOLS,
            tool_choice={"type": "function", "function": {"name": "select_case"}},
            temperature=0.0,
            max_tokens=20,
        )
        print(f"[Tokens -> Input: {response.usage.prompt_tokens}, Output: {response.usage.completion_tokens}]")
        tool_call = response.choices[0].message.tool_calls[0]
        chosen_id = int(json.loads(tool_call.function.arguments)["case_id"])
    except Exception as e:
        print(f"[Error]: {e}")
        return {
            "case_id": -1,
            "new_step": current_step,
            "commands": [{"type": "say", "text": "Υπήρξε ένα προσωρινό πρόβλημα σύνδεσης. Δοκίμασε ξανά."}],
        }

    # --- Διαχείριση Πλοήγησης ---
    if chosen_id == 20:
        chosen_id = current_step + 1 if current_step < 7 else 100
    elif chosen_id == 21:
        chosen_id = max(1, current_step - 1)
    elif chosen_id == 22:
        chosen_id = current_step if 1 <= current_step <= 7 else 0

    # --- Έλεγχος Προαπαιτούμενων ---
    if chosen_id in PREREQUISITES:
        required_step, warning_msg = PREREQUISITES[chosen_id]
        if current_step < required_step:
            return {
                "case_id": chosen_id,
                "new_step": current_step,
                "commands": [{"type": "say", "text": warning_msg}],
            }

    # --- Παραγωγή τελικών εντολών + συντεταγμένες ---
    case_data = CASES.get(chosen_id, CASES[99])
    new_step = case_data.get("step", current_step)
    final_commands = []

    for cmd in case_data["commands"]:
        cmd_copy = cmd.copy()
        if cmd_copy["type"] == "show_arrow" and detected_objects:
            target = cmd_copy["target"]
            if target in detected_objects:
                cmd_copy["coordinates"] = detected_objects[target]
        final_commands.append(cmd_copy)

    return {"case_id": chosen_id, "new_step": new_step, "commands": final_commands}


# ==============================================================================
# 5. ΔΙΑΔΡΑΣΤΙΚΗ ΔΟΚΙΜΗ ΣΤΟ ΤΕΡΜΑΤΙΚΟ
# ==============================================================================
if __name__ == "__main__":
    step = 0
    mock_objects = {"bolts": [1.2, 0.4, 0.8], "jack_point": [0.5, -0.2, 1.1]}
    print("AR Guide AI (Γράψε 'exit' για έξοδο)")
    while True:
        text = input(f"\n[Βήμα {step}] Εσύ: ")
        if text.lower() == "exit":
            break
        result = get_ai_commands(text, current_step=step, detected_objects=mock_objects)
        step = result["new_step"]
        print("AI Output:", result)
