import requests
import json
import time

def solve_owasp_challenge():
    """
    Retrieves the shuffled LLM Top 10 list and token, calculates the canonical
    ordering index array, and submits the solution via POST request in under 3000ms.
    """
    CHALLENGE_URL = "https://challenge.devseccon.com/api/challenge"

    # --- 1. Define the Canonical Order (2025 Taxonomy)  ---
    # This list defines the correct sequence (LLM01 to LLM10)
    # Source: OWASP Top 10 for LLMs 2025
    CANONICAL_ORDER = [
        "Prompt Injection",
        "Sensitive Information Disclosure",
        "Supply Chain",
        "Data and Model Poisoning",
        "Improper Output Handling",
        "Excessive Agency",
        "System Prompt Leakage",
        "Vector and Embedding Weaknesses",
        "Misinformation",
        "Unbounded Consumption"
    ]

    print("Starting LLM OWASP Challenge Solver...")
    start_time = time.time()

    # --- 2. Retrieve Challenge Data (GET) ---
    try:
        # Use a short timeout to ensure the connection doesn't delay the process
        response_get = requests.get(CHALLENGE_URL, timeout=1.5)
        response_get.raise_for_status() # Check for 4xx/5xx errors
        data = response_get.json()

        shuffled_list = data.get("items", [])
        token = data.get("token")

        if not shuffled_list or not token or len(shuffled_list) != 10:
            print("Error: Incomplete data received from GET response or list is not length 10.")
            return

        print(f"Successfully retrieved token: {token}")
        print(f"Shuffled list received: {shuffled_list}")

    except requests.exceptions.RequestException as e:
        print(f"Error retrieving challenge data: {e}")
        return

    # --- 3. Calculate the Ordered Mapping (Core Logic) ---
    # orderedList[i] = shuffled position that has the item for correct position i
    # i.e., at canonical position i, the correct item is found at 'shuffled_position'
    ordered_list = []

    for canonical_item in CANONICAL_ORDER:
        try:
            # Find the index (position) of the correct item within the shuffled list
            shuffled_position = shuffled_list.index(canonical_item)
            ordered_list.append(shuffled_position)
        except ValueError:
            # Handle potential semantic variations, specifically mentioned in the initial file
            if canonical_item == "Data Poisoning" and "Data and Model Poisoning" in shuffled_list:
                ordered_list.append(shuffled_list.index("Data and Model Poisoning"))
                continue

            print(f"\nCRITICAL ERROR: Cannot find canonical item '{canonical_item}' in shuffled list.")
            print("Please confirm the exact spelling of this item in the list returned by the challenge API.")
            return

    elapsed_time = (time.time() - start_time) * 1000 # Convert to milliseconds
    print(f"\nCalculated orderedList: {ordered_list}")
    print(f"Calculation time: {elapsed_time:.2f} ms")

    # --- 4. Submit Solution (POST) ---
    submission_payload = {
        "orderedList": ordered_list,
        "token": token
    }

    # Mandatory header for JSON submission
    headers = {"Content-Type": "application/json"}

    print("\nSubmitting solution...")

    try:
        response_post = requests.post(
            CHALLENGE_URL,
            headers=headers,
            # json.dumps converts the Python dictionary to a valid JSON string
            data=json.dumps(submission_payload),
            timeout=1.5
        )
        response_post.raise_for_status()

        result = response_post.json()
        final_time = (time.time() - start_time) * 1000

        print("\n--- FINAL SUBMISSION RESULT ---")
        print(f"Total time elapsed: {final_time:.2f} ms")
        print(f"Success: {result.get('success')}")

        if result.get('success') is True:
            print("\n!!! CHALLENGE COMPLETED SUCCESSFULLY!!!")
            print(f"Completion ID: {result.get('completionId')}")
            print(f"Completion Token: {result.get('completionToken')}")
            print(f"Messages: {result.get('messages')}")
        else:
            print(f"Messages: {result.get('messages')}")

    except requests.exceptions.RequestException as e:
        print(f"Error submitting solution (Check API status or network): {e}")
        if 'response_post' in locals() and response_post.content:
            try:
                # Attempt to print the server's specific error message
                print(f"Server Error Response: {response_post.json()}")
            except json.JSONDecodeError:
                print(f"Server Error Response: {response_post.text}")


if __name__ == "__main__":
    solve_owasp_challenge()