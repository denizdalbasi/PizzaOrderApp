import tkinter as tk
from tkinter import messagebox
from tkinter import ttk

class PizzaOrderApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Pizza Order")
        self.root.geometry("600x600")

        self.order_file = "orders.txt"
        self.order_number = self.get_order_number()

        self.create_widgets()

    def get_order_number(self):
        try:
            with open(self.order_file, "r", encoding="utf-8") as f:
                lines = f.readlines()
        except FileNotFoundError:
            return 0

        nums = []
        for line in lines:
            if line.startswith("Order No:"):
                try:
                    nums.append(int(line.split(":")[1].strip()))
                except:
                    pass
        return max(nums) if nums else 0

    def open_mobile_payment_screen(self):
        window = tk.Toplevel(self.root)
        window.title("Mobile Payment - Card Information")
        window.geometry("300x180")
        window.grab_set()

        tk.Label(window, text="Card Number:").grid(row=0, column=0, padx=10, pady=5, sticky="w")
        card_entry = tk.Entry(window)
        card_entry.grid(row=0, column=1, padx=10, pady=5)

        tk.Label(window, text="Expiration Date (MM/YY):").grid(row=1, column=0, padx=10, pady=5, sticky="w")
        exp_entry = tk.Entry(window)
        exp_entry.grid(row=1, column=1, padx=10, pady=5)

        tk.Label(window, text="CVV:").grid(row=2, column=0, padx=10, pady=5, sticky="w")
        cvv_entry = tk.Entry(window, show="*")
        cvv_entry.grid(row=2, column=1, padx=10, pady=5)

        def confirm():
            card_no = card_entry.get().strip()
            exp = exp_entry.get().strip()
            cvv = cvv_entry.get().strip()
            if not card_no or not exp or not cvv:
                messagebox.showwarning("Missing Information", "Please enter all card details.")
                return
            window.card_info = (card_no, exp, cvv)
            window.destroy()

        tk.Button(window, text="Confirm", command=confirm).grid(row=3, column=0, columnspan=2, pady=10)
        self.root.wait_window(window)
        return getattr(window, "card_info", None)

    def submit_order(self):
        first_name = self.first_name_entry.get().strip()
        last_name = self.last_name_entry.get().strip()
        payment = self.payment_var.get()
        pizza = self.pizza_combo.get()
        size = self.size_spin.get()

        selected_extras = [name for var, name in self.extras if var.get()]
        selected_drinks = [name for var, name in self.drinks if var.get()]

        if not first_name or not last_name:
            messagebox.showwarning("Missing Information", "Please enter first and last name.")
            return

        card_info = None
        if payment == "Mobile Payment":
            card_info = self.open_mobile_payment_screen()
            if not card_info:
                messagebox.showwarning("Cancelled", "Card details not entered. Order not submitted.")
                return

        self.order_number += 1

        masked_card = ""
        if card_info:
            card_no = card_info[0]
            masked_card = "*" * (len(card_no) - 4) + card_no[-4:] if len(card_no) > 4 else card_no

        message = (
            f"Order No: {self.order_number}\n"
            f"Name: {first_name} {last_name}\n"
            f"Payment Type: {payment}\n"
            f"Pizza Type: {pizza}\n"
            f"Size: {size}\n"
            f"Extras: {', '.join(selected_extras) if selected_extras else 'None'}\n"
            f"Drinks: {', '.join(selected_drinks) if selected_drinks else 'None'}"
        )

        if card_info:
            message += f"\nCard Number: {masked_card}\nExpiration Date: {card_info[1]}"

        with open(self.order_file, "a", encoding="utf-8") as f:
            f.write(message + "\n" + "-" * 50 + "\n")

        messagebox.showinfo("Order Saved", message)
        self.new_order()

    def new_order(self):
        self.first_name_entry.delete(0, tk.END)
        self.last_name_entry.delete(0, tk.END)
        self.payment_var.set("Cash")
        self.pizza_combo.set("Classic")
        self.size_spin.delete(0, tk.END)
        self.size_spin.insert(0, "Medium")
        for var, _ in self.extras:
            var.set(False)
        for var, _ in self.drinks:
            var.set(False)

    def exit_app(self):
        self.root.destroy()

    def create_widgets(self):
        customer_frame = tk.LabelFrame(self.root, text="Customer Information", padx=10, pady=10)
        customer_frame.grid(row=0, column=0, columnspan=3, sticky="ew", padx=10, pady=5)

        tk.Label(customer_frame, text="First Name:").grid(row=0, column=0, sticky="w")
        self.first_name_entry = tk.Entry(customer_frame)
        self.first_name_entry.grid(row=0, column=1, sticky="ew")

        tk.Label(customer_frame, text="Last Name:").grid(row=1, column=0, sticky="w")
        self.last_name_entry = tk.Entry(customer_frame)
        self.last_name_entry.grid(row=1, column=1, sticky="ew")

        tk.Label(customer_frame, text="Payment Type:").grid(row=2, column=0, sticky="w")
        self.payment_var = tk.StringVar(value="Cash")
        payment_frame = tk.Frame(customer_frame)
        payment_frame.grid(row=2, column=1, sticky="w")
        for i, option in enumerate(["Cash", "Credit Card", "Mobile Payment"]):
            tk.Radiobutton(payment_frame, text=option, variable=self.payment_var, value=option).grid(row=0, column=i)

        customer_frame.columnconfigure(1, weight=1)

        pizza_frame = tk.LabelFrame(self.root, text="Pizza Type", padx=10, pady=10)
        pizza_frame.grid(row=1, column=0, columnspan=3, sticky="ew", padx=10, pady=5)

        self.pizza_combo = ttk.Combobox(
            pizza_frame,
            values=[
                "Mushroom", "Margherita", "Sucuk", "Pepperoni", "Four Cheese", "Vegetarian",
                "BBQ Chicken", "Mediterranean", "Pineapple", "Capricciosa", "Napoli",
                "Zucchini", "Tuna", "Meat Lovers", "Seafood", "White Cheese",
                "Ranch Sauce", "Jalapeno", "Spinach", "Sausage"
            ],
            state="readonly"
        )
        self.pizza_combo.current(0)
        self.pizza_combo.grid(row=0, column=0, sticky="ew")
        pizza_frame.columnconfigure(0, weight=1)

        size_frame = tk.LabelFrame(self.root, text="Size", padx=10, pady=10)
        size_frame.grid(row=2, column=0, columnspan=3, sticky="ew", padx=10, pady=5)

        self.size_spin = tk.Spinbox(
            size_frame,
            values=("Slice", "Small", "Medium", "Large", "Family", "Giant", "XXXXXXL"),
            wrap=True,
            width=10
        )
        self.size_spin.delete(0, tk.END)
        self.size_spin.insert(0, "Medium")
        self.size_spin.grid(row=0, column=0, sticky="w")

        options_frame = tk.Frame(self.root)
        options_frame.grid(row=3, column=0, columnspan=3, sticky="ew", padx=10, pady=5)

        extras_frame = tk.LabelFrame(options_frame, text="Extras", padx=10, pady=10)
        extras_frame.grid(row=0, column=0, sticky="nsew", padx=5)

        self.extras = [
            (tk.BooleanVar(), "Cheese"),
            (tk.BooleanVar(), "Mushroom"),
            (tk.BooleanVar(), "Onion"),
            (tk.BooleanVar(), "Olives"),
            (tk.BooleanVar(), "Corn"),
            (tk.BooleanVar(), "Pepper"),
        ]
        for i, (var, name) in enumerate(self.extras):
            tk.Checkbutton(extras_frame, text=name, variable=var).grid(row=i // 2, column=i % 2, sticky="w")

        drinks_frame = tk.LabelFrame(options_frame, text="Drinks", padx=10, pady=10)
        drinks_frame.grid(row=0, column=1, sticky="nsew", padx=5)

        self.drinks = [
            (tk.BooleanVar(), "Cola"),
            (tk.BooleanVar(), "Ayran"),
            (tk.BooleanVar(), "Water"),
        ]
        for i, (var, name) in enumerate(self.drinks):
            tk.Checkbutton(drinks_frame, text=name, variable=var).grid(row=i, column=0, sticky="w")

        button_frame = tk.Frame(self.root)
        button_frame.grid(row=4, column=0, columnspan=3, pady=15)

        tk.Button(button_frame, text="New Order", command=self.new_order, width=15).grid(row=0, column=0, padx=10)
        tk.Button(button_frame, text="Submit Order", command=self.submit_order, width=15).grid(row=0, column=1, padx=10)
        tk.Button(button_frame, text="Exit", command=self.exit_app, width=15).grid(row=0, column=2, padx=10)

        self.root.columnconfigure(0, weight=1)
        self.root.columnconfigure(1, weight=1)
        self.root.columnconfigure(2, weight=1)
