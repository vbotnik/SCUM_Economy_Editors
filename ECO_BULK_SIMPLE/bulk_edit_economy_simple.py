import json
from decimal import Decimal, InvalidOperation
from pathlib import Path

create_backup = True


def _multiply_base_purchase_prices(node, factor):
    """Recursively multiply all 'base-purchase-price' values in a JSON structure."""
    modified_count = 0

    if isinstance(node, dict):
        for key, value in node.items():
            if key == "base-purchase-price":
                try:
                    numeric_value = Decimal(str(value))
                    new_value = numeric_value * factor

                    # Always write as a JSON string so the value is quoted in the file.
                    if new_value == new_value.to_integral_value():
                        value_as_text = str(new_value.quantize(Decimal("1")))
                    else:
                        value_as_text = format(new_value.normalize(), "f").rstrip("0").rstrip(".")

                    node[key] = value_as_text if value_as_text else "0"

                    modified_count += 1
                except (InvalidOperation, TypeError, ValueError):
                    # Skip non-numeric values safely.
                    pass
            else:
                modified_count += _multiply_base_purchase_prices(value, factor)

    elif isinstance(node, list):
        for item in node:
            modified_count += _multiply_base_purchase_prices(item, factor)

    return modified_count


def _prompt_for_file_path():
    while True:
        user_input = input("Enter path to economy JSON file: ").strip().strip('"')
        if not user_input:
            print("Path cannot be empty. Try again.")
            continue

        file_path = Path(user_input)
        if not file_path.exists():
            print("File not found. Try again.")
            continue

        if not file_path.is_file():
            print("That path is not a file. Try again.")
            continue

        return file_path


def _prompt_for_multiplier():
    min_value = Decimal("0.1")
    max_value = Decimal("1000")

    while True:
        user_input = input("Enter multiplier (0.1 to 1000): ").strip()
        try:
            multiplier = Decimal(user_input)
        except InvalidOperation:
            print("Invalid number. Enter an integer or decimal value.")
            continue

        if multiplier < min_value or multiplier > max_value:
            print("Multiplier out of range. Use a value from 0.1 to 1000.")
            continue

        return multiplier


def change_all_prices_by_factor(economy_file_path, multiply_value_by):
    file_path = Path(economy_file_path)

    if not file_path.exists():
        raise FileNotFoundError(f"JSON file not found: {file_path}")

    with file_path.open("r", encoding="utf-8") as eco_file:
        read_eco_file = json.load(eco_file)

    if create_backup:
        backup_path = file_path.with_suffix(file_path.suffix + ".bak")
        backup_path.write_text(
            json.dumps(read_eco_file, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        print(f"Backup created: {backup_path}")

    updated_count = _multiply_base_purchase_prices(read_eco_file, multiply_value_by)

    with file_path.open("w", encoding="utf-8") as eco_file:
        json.dump(read_eco_file, eco_file, ensure_ascii=False, indent=2)

    print(f"Done. Updated {updated_count} base-purchase-price entries.")


if __name__ == "__main__":
    selected_file_path = _prompt_for_file_path()
    selected_multiplier = _prompt_for_multiplier()
    change_all_prices_by_factor(selected_file_path, selected_multiplier)
