# restaurant_ordering.py
import datetime
import os
import re

class User:
    def __init__(self, user_id, username, password, role):
        self.user_id = user_id
        self.username = username
        self.password = password
        self.role = role
    
    def __str__(self):
        return f"{self.user_id},{self.username},{self.password},{self.role}"

class MenuItem:
    def __init__(self, item_id, name, category, price, available=True):
        self.item_id = item_id
        self.name = name
        self.category = category
        self.price = price
        self.available = available
    
    def __str__(self):
        status = "Available" if self.available else "Unavailable"
        return f"{self.item_id},{self.name},{self.category},{self.price:.2f},{status}"

class Order:
    def __init__(self, order_id, customer_id, items, total_amount, status="Pending", timestamp=None):
        self.order_id = order_id
        self.customer_id = customer_id
        self.items = items  # List of tuples: (item_id, quantity, price)
        self.total_amount = total_amount
        self.status = status
        self.timestamp = timestamp or datetime.datetime.now()
    
    def __str__(self):
        items_str = ";".join([f"{item[0]}:{item[1]}:{item[2]:.2f}" for item in self.items])
        return f"{self.order_id},{self.customer_id},{items_str},{self.total_amount:.2f},{self.status},{self.timestamp}"

class RestaurantSystem:
    def __init__(self):
        self.users = []
        self.menu = []
        self.orders = []
        self.current_user = None
        self.load_data()
    
    def load_data(self):
        # Load users
        if os.path.exists("users.txt"):
            with open("users.txt", "r") as f:
                for line in f:
                    if line.strip():
                        user_id, username, password, role = line.strip().split(",")
                        self.users.append(User(user_id, username, password, role))
        
        # Load menu
        if os.path.exists("menu.txt"):
            with open("menu.txt", "r") as f:
                for line in f:
                    if line.strip():
                        parts = line.strip().split(",")
                        if len(parts) >= 4:
                            item_id, name, category, price = parts[0], parts[1], parts[2], parts[3]
                            available = True
                            if len(parts) > 4:
                                available = parts[4].lower() == "available"
                            self.menu.append(MenuItem(item_id, name, category, float(price), available))
        
        # Load orders
        if os.path.exists("orders.txt"):
            with open("orders.txt", "r") as f:
                for line in f:
                    if line.strip():
                        parts = line.strip().split(",")
                        if len(parts) >= 5:
                            order_id, customer_id, items_str, total_amount, status = parts[0], parts[1], parts[2], parts[3], parts[4]
                            timestamp = datetime.datetime.now()
                            if len(parts) > 5:
                                try:
                                    timestamp = datetime.datetime.strptime(parts[5], "%Y-%m-%d %H:%M:%S")
                                except:
                                    pass
                            
                            # Parse items
                            items = []
                            for item_str in items_str.split(";"):
                                item_parts = item_str.split(":")
                                if len(item_parts) >= 3:
                                    items.append((item_parts[0], int(item_parts[1]), float(item_parts[2])))
                            
                            self.orders.append(Order(order_id, customer_id, items, float(total_amount), status, timestamp))
    
    def save_data(self):
        # Save users
        with open("users.txt", "w") as f:
            for user in self.users:
                f.write(f"{user}\n")
        
        # Save menu
        with open("menu.txt", "w") as f:
            for item in self.menu:
                f.write(f"{item}\n")
        
        # Save orders
        with open("orders.txt", "w") as f:
            for order in self.orders:
                f.write(f"{order}\n")
    
    def login(self):
        print("\n=== Login ===")
        username = input("Username: ")
        password = input("Password: ")
        
        for user in self.users:
            if user.username == username and user.password == password:
                self.current_user = user
                print(f"Welcome, {user.username} ({user.role})!")
                return True
        
        print("Invalid username or password.")
        return False
    
    def logout(self):
        self.current_user = None
        print("Logged out successfully.")
    
    def run(self):
        while True:
            if not self.current_user:
                if not self.login():
                    continue
            
            if self.current_user.role == "Admin":
                self.admin_menu()
            elif self.current_user.role == "Staff":
                self.staff_menu()
            elif self.current_user.role == "Customer":
                self.customer_menu()
    
    def admin_menu(self):
        while True:
            print("\n=== Admin Menu ===")
            print("1. View Menu")
            print("2. Add Menu Item")
            print("3. Edit Menu Item")
            print("4. Remove Menu Item")
            print("5. View All Orders")
            print("6. Generate Sales Report")
            print("7. Logout")
            
            choice = input("Enter your choice: ")
            
            if choice == "1":
                self.view_menu()
            elif choice == "2":
                self.add_menu_item()
            elif choice == "3":
                self.edit_menu_item()
            elif choice == "4":
                self.remove_menu_item()
            elif choice == "5":
                self.view_all_orders()
            elif choice == "6":
                self.generate_sales_report()
            elif choice == "7":
                self.logout()
                break
            else:
                print("Invalid choice. Please try again.")
    
    def staff_menu(self):
        while True:
            print("\n=== Staff Menu ===")
            print("1. View Menu")
            print("2. View Pending Orders")
            print("3. Update Order Status")
            print("4. Logout")
            
            choice = input("Enter your choice: ")
            
            if choice == "1":
                self.view_menu()
            elif choice == "2":
                self.view_pending_orders()
            elif choice == "3":
                self.update_order_status()
            elif choice == "4":
                self.logout()
                break
            else:
                print("Invalid choice. Please try again.")
    
    def customer_menu(self):
        while True:
            print("\n=== Customer Menu ===")
            print("1. View Menu")
            print("2. Place Order")
            print("3. View My Order History")
            print("4. Logout")
            
            choice = input("Enter your choice: ")
            
            if choice == "1":
                self.view_menu()
            elif choice == "2":
                self.place_order()
            elif choice == "3":
                self.view_my_order_history()
            elif choice == "4":
                self.logout()
                break
            else:
                print("Invalid choice. Please try again.")
    
    def view_menu(self):
        print("\n=== Menu ===")
        if not self.menu:
            print("No menu items available.")
            return
        
        categories = {}
        for item in self.menu:
            if item.category not in categories:
                categories[item.category] = []
            categories[item.category].append(item)
        
        for category, items in categories.items():
            print(f"\n{category.upper()}:")
            for item in items:
                status = " (Available)" if item.available else " (Unavailable)"
                print(f"  {item.item_id}: {item.name} - ${item.price:.2f}{status}")
    
    def add_menu_item(self):
        print("\n=== Add Menu Item ===")
        
        # Generate a new item ID
        if self.menu:
            last_id = max([int(item.item_id[1:]) for item in self.menu])
            new_id = f"I{last_id + 1:03d}"
        else:
            new_id = "I001"
        
        name = input("Item name: ")
        if not name:
            print("Item name cannot be empty.")
            return
        
        category = input("Category (Entree/Main/Dessert/Beverage): ")
        if category not in ["Entree", "Main", "Dessert", "Beverage"]:
            print("Invalid category. Please choose from Entree, Main, Dessert, or Beverage.")
            return
        
        try:
            price = float(input("Price: "))
            if price <= 0:
                print("Price must be positive.")
                return
        except ValueError:
            print("Invalid price. Please enter a number.")
            return
        
        self.menu.append(MenuItem(new_id, name, category, price))
        self.save_data()
        print(f"Menu item '{name}' added successfully with ID {new_id}.")
    
    def edit_menu_item(self):
        print("\n=== Edit Menu Item ===")
        item_id = input("Enter item ID to edit: ")
        
        item = None
        for menu_item in self.menu:
            if menu_item.item_id == item_id:
                item = menu_item
                break
        
        if not item:
            print("Item not found.")
            return
        
        print(f"Editing item: {item.name} (Current price: ${item.price:.2f})")
        
        name = input(f"New name (current: {item.name}): ")
        if name:
            item.name = name
        
        category = input(f"New category (current: {item.category}): ")
        if category:
            if category not in ["Entree", "Main", "Dessert", "Beverage"]:
                print("Invalid category. Please choose from Entree, Main, Dessert, or Beverage.")
                return
            item.category = category
        
        price_str = input(f"New price (current: {item.price:.2f}): ")
        if price_str:
            try:
                price = float(price_str)
                if price <= 0:
                    print("Price must be positive.")
                    return
                item.price = price
            except ValueError:
                print("Invalid price. No changes made to price.")
        
        availability = input("Available? (y/n): ")
        if availability.lower() == 'y':
            item.available = True
        elif availability.lower() == 'n':
            item.available = False
        
        self.save_data()
        print("Item updated successfully.")
    
    def remove_menu_item(self):
        print("\n=== Remove Menu Item ===")
        item_id = input("Enter item ID to remove: ")
        
        for i, item in enumerate(self.menu):
            if item.item_id == item_id:
                confirm = input(f"Are you sure you want to remove '{item.name}'? (y/n): ")
                if confirm.lower() == 'y':
                    del self.menu[i]
                    self.save_data()
                    print("Item removed successfully.")
                return
        
        print("Item not found.")
    
    def view_all_orders(self):
        print("\n=== All Orders ===")
        if not self.orders:
            print("No orders found.")
            return
        
        for order in self.orders:
            print(f"\nOrder ID: {order.order_id}")
            print(f"Customer: {order.customer_id}")
            print(f"Date: {order.timestamp.strftime('%Y-%m-%d %H:%M')}")
            print(f"Status: {order.status}")
            print("Items:")
            for item_id, quantity, price in order.items:
                item_name = "Unknown"
                for menu_item in self.menu:
                    if menu_item.item_id == item_id:
                        item_name = menu_item.name
                        break
                print(f"  {item_name} x{quantity} - ${price:.2f}")
            print(f"Total: ${order.total_amount:.2f}")
    
    def generate_sales_report(self):
        print("\n=== Sales Report ===")
        if not self.orders:
            print("No orders found.")
            return
        
        # Calculate total sales
        total_sales = sum(order.total_amount for order in self.orders)
        print(f"Total Sales: ${total_sales:.2f}")
        
        # Sales by category
        category_sales = {}
        for order in self.orders:
            for item_id, quantity, price in order.items:
                for menu_item in self.menu:
                    if menu_item.item_id == item_id:
                        category = menu_item.category
                        if category not in category_sales:
                            category_sales[category] = 0
                        category_sales[category] += price * quantity
                        break
        
        print("\nSales by Category:")
        for category, sales in category_sales.items():
            print(f"  {category}: ${sales:.2f}")
        
        # Most popular items
        item_sales = {}
        for order in self.orders:
            for item_id, quantity, price in order.items:
                if item_id not in item_sales:
                    item_sales[item_id] = {"quantity": 0, "revenue": 0}
                item_sales[item_id]["quantity"] += quantity
                item_sales[item_id]["revenue"] += price * quantity
        
        print("\nMost Popular Items (by quantity):")
        sorted_items = sorted(item_sales.items(), key=lambda x: x[1]["quantity"], reverse=True)
        for item_id, data in sorted_items[:5]:  # Top 5
            item_name = "Unknown"
            for menu_item in self.menu:
                if menu_item.item_id == item_id:
                    item_name = menu_item.name
                    break
            print(f"  {item_name}: {data['quantity']} sold, ${data['revenue']:.2f} revenue")
    
    def view_pending_orders(self):
        print("\n=== Pending Orders ===")
        pending_orders = [order for order in self.orders if order.status == "Pending"]
        
        if not pending_orders:
            print("No pending orders.")
            return
        
        for order in pending_orders:
            print(f"\nOrder ID: {order.order_id}")
            print(f"Customer: {order.customer_id}")
            print(f"Date: {order.timestamp.strftime('%Y-%m-%d %H:%M')}")
            print("Items:")
            for item_id, quantity, price in order.items:
                item_name = "Unknown"
                for menu_item in self.menu:
                    if menu_item.item_id == item_id:
                        item_name = menu_item.name
                        break
                print(f"  {item_name} x{quantity} - ${price:.2f}")
            print(f"Total: ${order.total_amount:.2f}")
    
    def update_order_status(self):
        print("\n=== Update Order Status ===")
        order_id = input("Enter order ID: ")
        
        order = None
        for o in self.orders:
            if o.order_id == order_id:
                order = o
                break
        
        if not order:
            print("Order not found.")
            return
        
        print(f"Current status: {order.status}")
        print("New status options: Pending, Preparing, Ready, Completed, Cancelled")
        new_status = input("Enter new status: ")
        
        if new_status not in ["Pending", "Preparing", "Ready", "Completed", "Cancelled"]:
            print("Invalid status.")
            return
        
        order.status = new_status
        self.save_data()
        print("Order status updated successfully.")
    
    def place_order(self):
        print("\n=== Place Order ===")
        
        # Show available menu items
        available_items = [item for item in self.menu if item.available]
        if not available_items:
            print("No items available for ordering.")
            return
        
        categories = {}
        for item in available_items:
            if item.category not in categories:
                categories[item.category] = []
            categories[item.category].append(item)
        
        for category, items in categories.items():
            print(f"\n{category.upper()}:")
            for item in items:
                print(f"  {item.item_id}: {item.name} - ${item.price:.2f}")
        
        # Create order
        order_items = []
        while True:
            item_id = input("Enter item ID to add to order (or 'done' to finish): ")
            if item_id.lower() == 'done':
                break
            
            item = None
            for menu_item in available_items:
                if menu_item.item_id == item_id:
                    item = menu_item
                    break
            
            if not item:
                print("Invalid item ID. Please try again.")
                continue
            
            try:
                quantity = int(input(f"Quantity for {item.name}: "))
                if quantity <= 0:
                    print("Quantity must be positive.")
                    continue
            except ValueError:
                print("Invalid quantity. Please enter a number.")
                continue
            
            order_items.append((item.item_id, quantity, item.price * quantity))
            print(f"Added {quantity} x {item.name} to order.")
        
        if not order_items:
            print("No items in order. Cancelling.")
            return
        
        # Calculate total
        total = sum(price for _, _, price in order_items)
        
        # Confirm order
        print("\nOrder Summary:")
        for item_id, quantity, price in order_items:
            item_name = "Unknown"
            for menu_item in self.menu:
                if menu_item.item_id == item_id:
                    item_name = menu_item.name
                    break
            print(f"  {item_name} x{quantity} - ${price:.2f}")
        print(f"Total: ${total:.2f}")
        
        confirm = input("Confirm order? (y/n): ")
        if confirm.lower() != 'y':
            print("Order cancelled.")
            return
        
        # Generate order ID
        if self.orders:
            last_id = max([int(order.order_id[1:]) for order in self.orders])
            new_id = f"O{last_id + 1:03d}"
        else:
            new_id = "O001"
        
        # Create and save order
        new_order = Order(new_id, self.current_user.user_id, order_items, total)
        self.orders.append(new_order)
        self.save_data()
        print(f"Order placed successfully! Your order ID is {new_id}.")
    
    def view_my_order_history(self):
        print("\n=== My Order History ===")
        customer_orders = [order for order in self.orders if order.customer_id == self.current_user.user_id]
        
        if not customer_orders:
            print("No orders found.")
            return
        
        for order in customer_orders:
            print(f"\nOrder ID: {order.order_id}")
            print(f"Date: {order.timestamp.strftime('%Y-%m-%d %H:%M')}")
            print(f"Status: {order.status}")
            print("Items:")
            for item_id, quantity, price in order.items:
                item_name = "Unknown"
                for menu_item in self.menu:
                    if menu_item.item_id == item_id:
                        item_name = menu_item.name
                        break
                print(f"  {item_name} x{quantity} - ${price:.2f}")
            print(f"Total: ${order.total_amount:.2f}")

def create_sample_data():
    # Create sample users if they don't exist
    if not os.path.exists("users.txt"):
        with open("users.txt", "w") as f:
            f.write("U001,admin,admin123,Admin\n")
            f.write("U002,staff1,staff123,Staff\n")
            f.write("U003,customer1,customer123,Customer\n")
            f.write("U004,customer2,customer123,Customer\n")
    
    # Create sample menu if it doesn't exist
    if not os.path.exists("menu.txt"):
        with open("menu.txt", "w") as f:
            f.write("I001,Garlic Bread,Entree,4.50,Available\n")
            f.write("I002,Caesar Salad,Entree,6.00,Available\n")
            f.write("I003,Spaghetti Bolognese,Main,12.50,Available\n")
            f.write("I004,Grilled Salmon,Main,16.00,Available\n")
            f.write("I005,Chocolate Cake,Dessert,5.50,Available\n")
            f.write("I006,Ice Cream,Dessert,4.00,Available\n")
            f.write("I007,Coffee,Beverage,3.00,Available\n")
            f.write("I008,Orange Juice,Beverage,3.50,Available\n")
    
    # orders.txt will be created automatically when orders are placed

if __name__ == "__main__":
    create_sample_data()
    system = RestaurantSystem()
    system.run()