import csv

# from specialists.scenario_generator import scenerio_generator
# from specialization import specializations

from kb_scenario_generator import scenerio_generator
from specialization import specializations

# Difficulty levels
difficulty_levels = ["Beginner", "Intermediate", "Advanced"]

# difficulty_levels = ["Advanced"]

# Function to generate scenarios using the provided tool
def generate_scenarios(start_id, end_id): 
    stop_flag = False
    scenarios = []
    scenario_id = start_id

    for specialization in specializations:
        if stop_flag == False :
            for sub_level in specialization["sub_levels"]:
                if stop_flag == False:
                    for difficulty in difficulty_levels:
                        try:
                            # Generate scenario for the given specialization, sub_level, and difficulty
                            print(specialization["specialization"]+"\n" + sub_level["sub_level"] + " - " + sub_level["description"])
                            scenario = scenerio_generator(specialization=specialization["specialization"]+"\n" + sub_level["sub_level"] + " - " + sub_level["description"], 
                                                        difficulty_level=difficulty)
                            print("Created for scenario: ", scenario_id)
                            scenarios.append({
                                "id": scenario_id,
                                "difficulty": difficulty,
                                "specialization": specialization["specialization"],
                                "sub_level": sub_level["sub_level"] + " - " + sub_level["description"],
                                "scenario": scenario
                            })
                            scenario_id += 1

                            print("\n", scenario)

                            # Stop once we've generated the specified number of scenarios
                            if scenario_id > end_id:
                                stop_flag = True
                                break
                        except Exception as e:
                            print(f"Error occurred while generating scenario for ID {scenario_id}: {e}")
                            print(f"Stopping after ID {scenario_id-1}")
                            return scenarios  # Return the generated scenarios up to this point

    return scenarios

# Save the generated scenarios into a CSV file
def save_scenarios_to_csv(scenarios, filename=r"C:\Workspace\CrimeDetectionMentor\aml_crime_scenarios.csv"):
    fieldnames = ["id", "difficulty", "specialization", "sub_level", "scenario"]
    with open(filename, mode="a",encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames, quoting=csv.QUOTE_MINIMAL, quotechar='"')
        writer.writeheader()
        writer.writerows(scenarios)


# Running the script to generate scenarios
start_id = 1
end_id = 100 # You can adjust this to generate fewer scenarios if needed

generated_scenarios = generate_scenarios(start_id=start_id, end_id=end_id)
save_scenarios_to_csv(generated_scenarios)
