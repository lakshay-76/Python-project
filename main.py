"""
Campus Lost-and-Found Management System
Course: Computational Thinking and Programming
Course Code: 2026CSAE100

Run: python main.py
Data is stored in lost_items.csv and found_items.csv in this folder.
"""

import csv
import os
from datetime import datetime
from collections import Counter

LOST_FILE = "lost_items.csv"
FOUND_FILE = "found_items.csv"

FIELDS = [
    "item_id", "item_name", "category", "description",
    "location", "date", "contact", "status"
]


def load_records(filename):
    """Read records from a CSV file. Return an empty list if it does not exist."""
    if not os.path.exists(filename):
        return []
    try:
        with open(filename, "r", newline="", encoding="utf-8") as file:
            return list(csv.DictReader(file))
    except (OSError, csv.Error):
        print(f"Warning: Could not read {filename}. Starting with no records.")
        return []


def save_records(filename, records):
    """Write all records to a CSV file."""
    try:
        with open(filename, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(records)
    except OSError:
        print(f"Error: Could not save data to {filename}.")


def get_non_empty(prompt):
    """Keep asking until the user enters a non-empty value."""
    while True:
        value = input(prompt).strip()
        if value:
            return value
        print("This field cannot be empty. Please try again.")


def get_date():
    """Accept a date in YYYY-MM-DD format and validate it."""
    while True:
        value = input("Date (YYYY-MM-DD): ").strip()
        try:
            datetime.strptime(value, "%Y-%m-%d")
            return value
        except ValueError:
            print("Invalid date. Example of correct format: 2026-12-03")


def next_id(records, prefix):
    """Generate a simple unique ID based on existing records."""
    highest = 0
    for record in records:
        item_id = record.get("item_id", "")
        if item_id.startswith(prefix):
            try:
                highest = max(highest, int(item_id[len(prefix):]))
            except ValueError:
                pass
    return f"{prefix}{highest + 1:03d}"


def add_item(record_type):
    """Collect details and save a lost or found item."""
    filename = LOST_FILE if record_type == "lost" else FOUND_FILE
    records = load_records(filename)

    print(f"\n--- Add {record_type.title()} Item ---")
    item_name = get_non_empty("Item name: ")
    category = get_non_empty("Category (e.g. Electronics, ID Card, Bag,others): ")
    description = get_non_empty("Description/identifying details: ")
    location = get_non_empty(
        "Last-seen location: " if record_type == "lost" else "Found location: "
    )
    date = get_date()
    contact = get_non_empty("Contact details (email/phone): ")

    prefix = "L" if record_type == "lost" else "F"
    record = {
        "item_id": next_id(records, prefix),
        "item_name": item_name,
        "category": category,
        "description": description,
        "location": location,
        "date": date,
        "contact": contact,
        "status": "Lost" if record_type == "lost" else "Found"
    }
    records.append(record)
    save_records(filename, records)
    print(f"Success! Report saved with ID: {record['item_id']}")


def print_records(records, heading):
    """Display a list of records in a readable format."""
    print(f"\n--- {heading} ---")
    if not records:
        print("No records found.")
        return
    for record in records:
        print(
            f"ID: {record['item_id']} | {record['item_name']} | "
            f"Category: {record['category']} | Location: {record['location']}\n"
            f"Description: {record['description']} | Date: {record['date']}\n"
            f"Contact: {record['contact']} | Status: {record['status']}\n"
            + "-" * 72
        )


def view_reports():
    """Display all lost and found reports."""
    print_records(load_records(LOST_FILE), "Lost Item Reports")
    print_records(load_records(FOUND_FILE), "Found Item Reports")


def search_reports():
    """Search both files using a keyword in key text fields."""
    keyword = get_non_empty("Enter keyword to search: ").lower()
    all_records = load_records(LOST_FILE) + load_records(FOUND_FILE)
    results = []
    for record in all_records:
        searchable = " ".join([
            record.get("item_name", ""),
            record.get("category", ""),
            record.get("description", ""),
            record.get("location", ""),
            record.get("date", ""),
            record.get("status", "")
        ]).lower()
        if keyword in searchable:
            results.append(record)
    print_records(results, f"Search Results for '{keyword}'")


def calculate_match_score(lost_item, found_item):
    """
    Compare a lost report with a found report.
    Category match: +2; location match: +2; shared description words: +3.
    A score of 5 or more is a possible match, as defined in Milestone 1.
    """
    score = 0
    if lost_item["category"].strip().lower() == found_item["category"].strip().lower():
        score += 2
    if lost_item["location"].strip().lower() == found_item["location"].strip().lower():
        score += 2

    lost_words = set(lost_item["description"].lower().split())
    found_words = set(found_item["description"].lower().split())
    if lost_words.intersection(found_words):
        score += 3

    if score >= 5:
        return score, "Possible match found"
    return score, "No strong match"


def find_possible_matches():
    """Compare every active lost report with every active found report."""
    lost_records = [
        r for r in load_records(LOST_FILE)
        if r.get("status", "").lower() == "lost"
    ]
    found_records = [
        r for r in load_records(FOUND_FILE)
        if r.get("status", "").lower() == "found"
    ]

    print("\n--- Possible Matches ---")
    if not lost_records or not found_records:
        print("Add at least one active lost report and one active found report.")
        return

    matches_found = False
    for lost in lost_records:
        for found in found_records:
            score, result = calculate_match_score(lost, found)
            if score >= 5:
                matches_found = True
                print(
                    f"{result} | Score: {score}/7\n"
                    f"Lost: {lost['item_id']} - {lost['item_name']} "
                    f"({lost['location']})\n"
                    f"Found: {found['item_id']} - {found['item_name']} "
                    f"({found['location']})\n"
                    f"Lost description: {lost['description']}\n"
                    f"Found description: {found['description']}\n"
                    + "-" * 72
                )
    if not matches_found:
        print("No possible matches found with the current scoring rule.")


def update_status():
    """Update the status of an item using its report ID."""
    item_id = get_non_empty("Enter report ID (e.g. L001 or F001): ").upper()
    for filename in (LOST_FILE, FOUND_FILE):
        records = load_records(filename)
        for record in records:
            if record["item_id"].upper() == item_id:
                print(f"Current status: {record['status']}")
                print("1. Matched\\n2. Returned\\n3. Keep current status")
                choice = input("Choose an option: ").strip()
                if choice == "1":
                    record["status"] = "Matched"
                elif choice == "2":
                    record["status"] = "Returned"
                elif choice == "3":
                    print("Status unchanged.")
                    return
                else:
                    print("Invalid choice. Status unchanged.")
                    return
                save_records(filename, records)
                print(f"Status updated successfully to: {record['status']}")
                return
    print("No report found with that ID.")


def generate_summary():
    """Display totals, category counts, and frequently reported locations."""
    lost = load_records(LOST_FILE)
    found = load_records(FOUND_FILE)
    all_records = lost + found
    print("\n--- Project Summary ---")
    print(f"Total lost reports: {len(lost)}")
    print(f"Total found reports: {len(found)}")
    print(f"Total reports: {len(all_records)}")

    if not all_records:
        print("No data available for summary.")
        return

    category_counts = Counter(r["category"].title() for r in all_records)
    location_counts = Counter(r["location"].title() for r in all_records)

    print("\nReports by category:")
    for category, count in category_counts.most_common():
        print(f"  {category}: {count}")

    print("\nFrequently reported locations:")
    for location, count in location_counts.most_common():
        print(f"  {location}: {count}")

    status_counts = Counter(r["status"].title() for r in all_records)
    print("\nReports by status:")
    for status, count in status_counts.most_common():
        print(f"  {status}: {count}")


def main_menu():
    """Display the main menu and run the selected module."""
    while True:
        print("\n" + "=" * 48)
        print(" CAMPUS LOST-AND-FOUND MANAGEMENT SYSTEM")
        print("=" * 48)
        print("1. Add lost item")
        print("2. Add found item")
        print("3. View all reports")
        print("4. Search reports")
        print("5. Find possible matches")
        print("6. Update item status")
        print("7. Generate summary")
        print("8. Exit")

        choice = input("Enter your choice (1-8): ").strip()
        if choice == "1":
            add_item("lost")
        elif choice == "2":
            add_item("found")
        elif choice == "3":
            view_reports()
        elif choice == "4":
            search_reports()
        elif choice == "5":
            find_possible_matches()
        elif choice == "6":
            update_status()
        elif choice == "7":
            generate_summary()
        elif choice == "8":
            print("Thank you for using the Campus Lost-and-Found System!")
            break
        else:
            print("Invalid choice. Please enter a number from 1 to 8.")


if __name__ == "__main__":
    main_menu()
