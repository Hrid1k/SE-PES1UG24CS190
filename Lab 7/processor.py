def lookup_drink_code(code_string):
    if not isinstance(code_string, str):
        return None
    code_prefix = code_string.upper()[:3]
    menu_prices = {
        "LAT": 4.50,
        "CAP": 4.00,
        "ESP": 3.00,
        "AME": 3.50,
        "MOC": 5.00
    }
    return menu_prices.get(code_prefix)

def calculate_average_shot_cost(pricing_csv):
    if not isinstance(pricing_csv, str):
        return None
    try:
        prices = [float(p) for p in pricing_csv.split(',')]
    except ValueError:
        return None
    if not prices:
        return None
    return sum(prices) / len(prices)

def parse_order_modifiers(order_spec):
    modifier_dict = {}
    if not isinstance(order_spec, str):
        return modifier_dict
    for item in order_spec.split(';'):
        parts = item.split(':')
        if len(parts) != 2:
            continue  # skip malformed entries instead of crashing
        modifier_dict[parts[0].strip()] = parts[1].strip()
    return modifier_dict

def main():
    print("==== Running lookup_drink_code ====")
    drink_input = input("Enter drink code prefix (e.g. LAT, CAP, ESP): ")
    price = lookup_drink_code(drink_input)
    print("Base Price: $", price)

    print("\n==== Running calculate_average_shot_cost ====")
    shots_input = input("Enter CSV of shot prices (e.g. 1.0, 1.5, 2.0): ")
    avg_price = calculate_average_shot_cost(shots_input)
    print("Average Shot Price: $", avg_price)

    print("\n==== Running parse_order_modifiers ====")
    spec_input = input("Enter modifiers (e.g. milk:oat;syrup:vanilla): ")
    mods = parse_order_modifiers(spec_input)
    print("Parsed Modifiers:", mods)

if __name__ == "__main__":
    main()