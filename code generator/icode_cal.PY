def number_to_alpha(num_str):
    mapping = {
        "0": "0",
        "1": "G",
        "2": "R",
        "3": "I",
        "4": "H",
        "5": "A",
        "6": "E",
        "7": "L",
        "8": "C",
        "9": "T",
    }
    return "".join(mapping.get(ch, "?") for ch in num_str)


def calculate_final_price():
    while True:
        # Step 1: Input selling price
        selling_price = float(input("Enter the selling price: "))

        # Step 2: Ask if discount applies
        discount_choice = input("Is there a discount? (yes/no): ").strip().lower()

        if discount_choice == "yes" or discount_choice == "y":
            discount_percent = float(input("Enter discount percentage: "))
            discount_amount = (discount_percent / 100) * selling_price
            selling_price -= discount_amount

        # Step 3: Apply 13% VAT
        vat = 0.13 * selling_price
        total_price = selling_price + vat

        # Step 4: Convert final price to alpha code
        total_str = (
            f"{int(round(total_price))}"  # round to nearest integer for conversion
        )
        alpha_code = number_to_alpha(total_str)

        # Step 5: Show results
        print(f"Price after discount: {selling_price:.2f}")
        print(f"VAT (13%): {vat:.2f}")
        print(f"Final total price: {total_price:.2f}")
        print(f"Alpha code for final price: {alpha_code}")


# Run the program
if __name__ == "__main__":
    calculate_final_price()
