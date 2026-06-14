import json
import urllib.request
import urllib.error
import os

API_KEY = os.getenv("API_KEY")


def print_header(text):
    print("\n" + "=" * 60)
    print(f" {text} ".center(60, "="))
    print("=" * 60)


def fetch_mystery():
    prompt = """
    Create a highly unique murder mystery game dataset.
    Provide exactly 3 suspects. One of them must be the explicitly named murderer.
    The contradictions should be subtle hints that tie into the crime scene clues.
    """

    json_schema = {
        "type": "OBJECT",
        "properties": {
            "victim": {
                "type": "OBJECT",
                "properties": {
                    "name": {"type": "STRING"},
                    "description": {"type": "STRING"}
                },
                "required": ["name", "description"]
            },
            "crime_scene": {
                "type": "OBJECT",
                "properties": {
                    "location": {"type": "STRING"},
                    "description": {"type": "STRING"},
                    "clues": {
                        "type": "ARRAY",
                        "items": {"type": "STRING"}
                    }
                },
                "required": ["location", "description", "clues"]
            },
            "suspects": {
                "type": "ARRAY",
                "items": {
                    "type": "OBJECT",
                    "properties": {
                        "name": {"type": "STRING"},
                        "alibi": {"type": "STRING"},
                        "motive": {"type": "STRING"},
                        "clue_left_behind": {"type": "STRING"},
                        "contradiction": {"type": "STRING"}
                    },
                    "required": ["name", "alibi", "motive", "clue_left_behind", "contradiction"]
                }
            },
            "murderer": {"type": "STRING"}
        },
        "required": ["victim", "crime_scene", "suspects", "murderer"]
    }

    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={API_KEY}"

    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "responseMimeType": "application/json",
            "responseSchema": json_schema
        }
    }

    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=15) as response:
            result = json.loads(response.read().decode("utf-8"))
        
        raw_text = result["candidates"][0]["content"]["parts"][0]["text"]
        return json.loads(raw_text)

    except urllib.error.HTTPError as e:
        error_body = e.read().decode("utf-8")
        print(f"\n[API HTTP Error {e.code}]: {e.reason}")
        try:
            parsed_error = json.loads(error_body)
            print("Server Message:", json.dumps(parsed_error, indent=2))
        except:
            print("Raw Server Message:", error_body)
        raise e
    except Exception as e:
        print(f"\n[Unexpected Network Error]: {e}")
        raise e


def fallback_game():
    return {
        "victim": {
            "name": "Mr. Green",
            "description": "A wealthy, eccentric art collector found dead in his study."
        },
        "crime_scene": {
            "location": "Willow Mansion Study",
            "description": "The victim lies near the fireplace. A broken teacup rests on the hearth.",
            "clues": ["Broken ceramic shards", "A faint smell of bitter almonds", "A mud-stained rug"]
        },
        "suspects": [
            {
                "name": "Alex (The Butler)",
                "alibi": "Serving tea to guests in the drawing room all evening.",
                "motive": "Recently written out of the victim's will.",
                "clue_left_behind": "A missing silver tea tray element.",
                "contradiction": "Claims he never entered the study, but his unique pocket watch was found there."
            },
            {
                "name": "Nina (The Gardener)",
                "alibi": "Trimming hedges outside in the formal gardens.",
                "motive": "Owed the victim a massive sum of unpaid gambling debts.",
                "clue_left_behind": "Freshly cut rose thorns near the desk.",
                "contradiction": "Claims she stayed entirely outdoors, but mud matching the greenhouse was found by the fireplace."
            },
            {
                "name": "Sam (The Business Partner)",
                "alibi": "Working late on structural blueprints in the home office.",
                "motive": "The victim threatened to expose corporate fraud tomorrow morning.",
                "clue_left_behind": "An expensive fountain pen ink stain.",
                "contradiction": "Claims he didn't see the victim today, but the victim's appointment logbook has Sam's name signed in ink."
            }
        ],
        "murderer": "Nina (The Gardener)"
    }


def get_game():
    try:
        print("Connecting to Gemini AI to generate a unique mystery...")
        return fetch_mystery()
    except Exception:
        print("\n[System Notice] Live generation unavailable. Loading offline game instead.\n")
        return fallback_game()


def show_intro(victim):
    print_header("THE CASE FILE")
    print(f"Victim: {victim['name']}")
    print(f"Details: {victim['description']}")


def inspect_scene(scene, discovered_clues):
    print_header("CRIME SCENE INVESTIGATION")
    print(f"Location: {scene['location']}")
    print(f"Scene Notes: {scene['description']}")

    print("\n[!] Discovered physical evidence items:")
    for clue in scene["clues"]:
        print(f" - {clue}")
        if clue not in discovered_clues:
            discovered_clues.append(clue)


def list_suspects(suspects):
    for i, s in enumerate(suspects, start=1):
        print(f"{i}. {s['name']}")


def interrogate(suspects, discovered_clues, score):
    print_header("INTERROGATION ROOM")
    list_suspects(suspects)
    
    try:
        choice = int(input("\nSelect a suspect number to question: ")) - 1
        if choice < 0 or choice >= len(suspects):
            print("Invalid suspect number.")
            return score
        suspect = suspects[choice]
    except ValueError:
        print("Please enter a valid numeric choice.")
        return score

    print(f"\nInterrogating: {suspect['name']}")
    print(f"Alibi:  {suspect['alibi']}")
    print(f"Motive: {suspect['motive']}")
    
    intel = f"Statement analysis from {suspect['name']}"
    if intel not in discovered_clues:
        discovered_clues.append(intel)
        discovered_clues.append(f"Clue left behind by {suspect['name']}: {suspect['clue_left_behind']}")
        discovered_clues.append(f"Contradiction hint for {suspect['name']}: {suspect['contradiction']}")

    return score + 10


def show_clues(clues):
    print_header("INVESTIGATOR NOTEBOOK")
    if not clues:
        print("Your notebook is currently blank. Inspect scenes and run interrogations first!")
        return

    for i, clue in enumerate(clues, start=1):
        print(f"{i}. {clue}")


def accuse(suspects, murderer, score):
    print_header("FINAL ACCUSATION")
    list_suspects(suspects)
    
    try:
        choice = int(input("\nWho committed this crime? (Select number): ")) - 1
        if choice < 0 or choice >= len(suspects):
            print("Invalid choice.")
            return False
        selected_suspect = suspects[choice]["name"]
    except ValueError:
        print("Invalid entry.")
        return False

    if selected_suspect.lower() in murderer.lower() or murderer.lower() in selected_suspect.lower():
        print("\n" + "*" * 60)
        print(" CASE CLOSED: GUILTY VERDICT RENDERED! ".center(60, "*"))
        print("*" * 60)
        print(f"Excellent work! You successfully cornered {murderer}.")
        print(f"Final Score: {score} points.")
    else:
        print("\n" + "x" * 60)
        print(" WRONG ACCUSATION - THE SUSPECT WALKS FREE ".center(60, "x"))
        print("x" * 60)
        print(f"Your evidence fell apart in court. The actual mastermind was: {murderer}")
        print(f"Final Score: {max(0, score - 20)} points.")

    return True


def main():
    game = get_game()

    victim = game["victim"]
    suspects = game["suspects"]
    scene = game["crime_scene"]
    murderer = game["murderer"]

    discovered_clues = []
    score = 0

    show_intro(victim)

    while True:
        print_header("MAIN MENU")
        print("1. Inspect Crime Scene")
        print("2. Interrogate Suspects")
        print("3. Review Investigator Notebook")
        print("4. File Final Accusation")
        print("5. Resign from Case (Exit)")

        choice = input("\nAction Selection: ").strip()

        if choice == "1":
            inspect_scene(scene, discovered_clues)
        elif choice == "2":
            score = interrogate(suspects, discovered_clues, score)
        elif choice == "3":
            show_clues(discovered_clues)
        elif choice == "4":
            if accuse(suspects, murderer, score):
                break
        elif choice == "5":
            print("\nYou handed your badge over. The case goes cold.")
            break
        else:
            print("Invalid selection. Choose an action between 1 and 5.")


if __name__ == "__main__":
    main()