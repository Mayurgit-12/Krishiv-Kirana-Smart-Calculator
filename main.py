import datetime
import os
import tkinter as tk
from tkinter import messagebox, ttk

# Libraries check
try:
    from reportlab.lib.pagesizes import letter
    from reportlab.pdfgen import canvas
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    pass

root = tk.Tk()
root.title("Krishiv Smart Kirana Billing System")
root.geometry("600x670")
root.configure(bg="#f4f4f9")

items_list = []
total_bill = 0.0

def add_item():
    global total_bill
    name = entry_name.get().strip()
    price_str = entry_price.get().strip()
    qty_str = entry_qty.get().strip()
    
    if not name or not price_str or not qty_str:
        messagebox.showerror("Error", "Please fill all fields!")
        return
        
    try:
        price = float(price_str)
        qty = float(qty_str)
        item_total = price * qty
        
        tree.insert("", "end", values=(name, f"Rs. {price:.2f}", qty, f"Rs. {item_total:.2f}"))
        items_list.append({"name": name, "price": price, "qty": qty, "total": item_total})
        
        total_bill += item_total
        lbl_subtotal_val.config(text=f"Rs. {total_bill:.2f}")
        update_final_total()
        
        entry_name.delete(0, tk.END)
        entry_price.delete(0, tk.END)
        entry_qty.delete(0, tk.END)
        entry_name.focus()
        
    except ValueError:
        messagebox.showerror("Error", "Price and Quantity must be numbers!")

def update_final_total(*args):
    try:
        disc_str = entry_discount.get().strip()
        discount = float(disc_str) if disc_str else 0.0
        final_amt = max(0.0, total_bill - discount)
        lbl_final_val.config(text=f"Rs. {final_amt:.2f}")
        
        cash_str = entry_cash.get().strip()
        if cash_str:
            cash = float(cash_str)
            change = max(0.0, cash - final_amt)
            lbl_change_val.config(text=f"Rs. {change:.2f}")
        else:
            lbl_change_val.config(text="Rs. 0.00")
    except ValueError:
        pass

def save_advanced_formats(receipt_lines, file_time_str):
    if not os.path.exists("Kirana_Bills/PDFs"): os.makedirs("Kirana_Bills/PDFs")
    if not os.path.exists("Kirana_Bills/Images"): os.makedirs("Kirana_Bills/Images")
    
    pdf_path = f"Kirana_Bills/PDFs/Bill_{file_time_str}.pdf"
    img_path = f"Kirana_Bills/Images/Bill_{file_time_str}.png"
    
    try:
        c = canvas.Canvas(pdf_path, pagesize=letter)
        c.setFont("Courier", 10)
        y = 750
        for line in receipt_lines:
            c.drawString(50, y, line)
            y -= 15
        c.save()
    except Exception as e:
        print(f"PDF Save Error: {e}")

    try:
        line_height = 20
        img_height = len(receipt_lines) * line_height + 40
        img = Image.new("RGB", (450, img_height), color="white")
        draw = ImageDraw.Draw(img)
        font = ImageFont.load_default()
        
        y_img = 20
        for line in receipt_lines:
            draw.text((20, y_img), line, fill="black", font=font)
            y_img += line_height
            
        img.save(img_path)
    except Exception as e:
        print(f"Image Save Error: {e}")

def generate_bill():
    if not items_list:
        messagebox.showwarning("Warning", "No items added to generate a bill!")
        return

    disc_str = entry_discount.get().strip()
    discount = float(disc_str) if disc_str else 0.0
    final_amt = max(0.0, total_bill - discount)
    
    cash_str = entry_cash.get().strip()
    cash_received = float(cash_str) if cash_str else 0.0
    change_returned = max(0.0, cash_received - final_amt) if cash_received >= final_amt else 0.0

    bill_window = tk.Toplevel(root)
    bill_window.title("Retail Invoice")
    bill_window.geometry("450x600")
    bill_window.configure(bg="white")

    bill_text = tk.Text(bill_window, font=("Courier", 10), bg="white", bd=0, padx=20, pady=20)
    bill_text.pack(fill=tk.BOTH, expand=True)

    now = datetime.datetime.now()
    time_str = now.strftime("%Y-%m-%d %H:%M:%S")
    file_time_str = now.strftime("%Y%m%d_%H%M%S")

    receipt_lines = [
        "=========================================",
        "          *KRISHIV KIRANA STORE*         ",
        "       ANU NAGAR BADNAWAR, DHAR ( M.P.)  ",
        "=========================================",
        f"Date & Time: {time_str}",
        "-----------------------------------------",
        f"{'Item Name':<18}{'Price':<8}{'Qty':<6}{'Total':<8}",
        "-----------------------------------------"
    ]

    for item in items_list:
        receipt_lines.append(f"{item['name']:<18}{item['price']:<8.2f}{item['qty']:<6.1f}Rs.{item['total']:<8.2f}")

    receipt_lines.extend([
        "-----------------------------------------",
        f"Sub Total:                      Rs.{total_bill:.2f}",
        f"Discount Allowed:               Rs.{discount:.2f}",
        "-----------------------------------------",
        f"TOTAL PAYABLE:                  Rs.{final_amt:.2f}",
        f"Cash Received:                  Rs.{cash_received:.2f}",
        f"Change Returned:                Rs.{change_returned:.2f}",
        "=========================================",
        "  Thank you for shopping with us!       ",
        "          Have a Great Day!             ",
        "========================================="
    ])

    full_receipt_text = "\n".join(receipt_lines)
    bill_text.insert(tk.END, full_receipt_text)
    bill_text.config(state=tk.DISABLED)

    if not os.path.exists("Kirana_Bills"): os.makedirs("Kirana_Bills")
    with open(f"Kirana_Bills/Bill_{file_time_str}.txt", "w", encoding="utf-8") as file:
        file.write(full_receipt_text)
        
    save_advanced_formats(receipt_lines, file_time_str)
    messagebox.showinfo("Success", "Bill Generated!\nSaved as TXT, PDF, and PNG Image in 'Kirana_Bills' folder!")

def clear_all():
    global total_bill, items_list
    if messagebox.askyesno("Reset", "Are you sure you want to clear the current bill?"):
        items_list = []
        total_bill = 0.0
        for item in tree.get_children():
            tree.delete(item)
        lbl_subtotal_val.config(text="Rs. 0.00")
        lbl_final_val.config(text="Rs. 0.00")
        lbl_change_val.config(text="Rs. 0.00")
        entry_discount.delete(0, tk.END)
        entry_cash.delete(0, tk.END)

# Header Section
lbl_title = tk.Label(root, text="🏪 KRISHIV KIRANA STORE", font=("Arial", 18, "bold"), bg="#4A90E2", fg="white", pady=10)
lbl_title.pack(fill=tk.X)

# Input Section
frame_input = tk.LabelFrame(root, text=" Add New Item ", font=("Arial", 10, "bold"), padx=10, pady=10, bg="#f4f4f9")
frame_input.pack(fill=tk.X, padx=15, pady=5)

tk.Label(frame_input, text="Item Name:", bg="#f4f4f9").grid(row=0, column=0, sticky="w", padx=5)
entry_name = tk.Entry(frame_input, width=15)
entry_name.grid(row=0, column=1, padx=5, pady=5)

tk.Label(frame_input, text="Price:", bg="#f4f4f9").grid(row=0, column=2, sticky="w", padx=5)
entry_price = tk.Entry(frame_input, width=8)
entry_price.grid(row=0, column=3, padx=5, pady=5)

tk.Label(frame_input, text="Qty/Kg:", bg="#f4f4f9").grid(row=0, column=4, sticky="w", padx=5)
entry_qty = tk.Entry(frame_input, width=6)
entry_qty.grid(row=0, column=5, padx=5, pady=5)

btn_add = tk.Button(frame_input, text="➕ Add Item", command=add_item, bg="#2ECC71", fg="white", font=("Arial", 10, "bold"), padx=10)
btn_add.grid(row=0, column=6, padx=10)

# Table Section
frame_table = tk.Frame(root)
frame_table.pack(fill=tk.BOTH, expand=True, padx=15, pady=5)

columns = ("name", "price", "qty", "total")
tree = ttk.Treeview(frame_table, columns=columns, show="headings", height=8)
tree.heading("name", text="Item Name")
tree.heading("price", text="Price")
tree.heading("qty", text="Quantity")
tree.heading("total", text="Total Price")

tree.column("name", width=180)
tree.column("price", width=100, anchor="center")
tree.column("qty", width=80, anchor="center")
tree.column("total", width=120, anchor="center")
tree.pack(fill=tk.BOTH, expand=True)

# Calculation Section
frame_bill = tk.LabelFrame(root, text=" Summary & Payment ", font=("Arial", 10, "bold"), padx=15, pady=10, bg="#f4f4f9")
frame_bill.pack(fill=tk.X, padx=15, pady=5)

tk.Label(frame_bill, text="Sub Total:", font=("Arial", 11), bg="#f4f4f9").grid(row=0, column=0, sticky="w", pady=5)
lbl_subtotal_val = tk.Label(frame_bill, text="Rs. 0.00", font=("Arial", 11, "bold"), bg="#f4f4f9")
lbl_subtotal_val.grid(row=0, column=1, sticky="w", padx=10)

tk.Label(frame_bill, text="Discount (Rs.):", font=("Arial", 11), bg="#f4f4f9").grid(row=0, column=2, sticky="w", pady=5)
entry_discount = tk.Entry(frame_bill, width=10)
entry_discount.grid(row=0, column=3, padx=10)
entry_discount.bind("<KeyRelease>", update_final_total)

tk.Label(frame_bill, text="TOTAL PAYABLE:", font=("Arial", 12, "bold"), fg="#D35400", bg="#f4f4f9").grid(row=1, column=0, sticky="w", pady=10)
lbl_final_val = tk.Label(frame_bill, text="Rs. 0.00", font=("Arial", 12, "bold"), fg="#D35400", bg="#f4f4f9")
lbl_final_val.grid(row=1, column=1, sticky="w", padx=10)

tk.Label(frame_bill, text="Cash Received:", font=("Arial", 11), bg="#f4f4f9").grid(row=1, column=2, sticky="w", pady=10)
entry_cash = tk.Entry(frame_bill, width=10)
entry_cash.grid(row=1, column=3, padx=10)
entry_cash.bind("<KeyRelease>", update_final_total)

tk.Label(frame_bill, text="Return Change:", font=("Arial", 11, "bold"), fg="#27AE60", bg="#f4f4f9").grid(row=2, column=2, sticky="w", pady=5)
lbl_change_val = tk.Label(frame_bill, text="Rs. 0.00", font=("Arial", 11, "bold"), fg="#27AE60", bg="#f4f4f9")
lbl_change_val.grid(row=2, column=3, sticky="w", padx=10)

# Bottom Action Buttons Section
frame_buttons = tk.Frame(root, bg="#f4f4f9")
frame_buttons.pack(fill=tk.X, padx=15, pady=10)

btn_clear = tk.Button(frame_buttons, text="🔄 Clear/New Bill", command=clear_all, bg="#E74C3C", fg="white", font=("Arial", 11, "bold"), padx=15, pady=5)
btn_clear.pack(side=tk.LEFT, padx=5)
btn_generate = tk.Button(
    frame_buttons,
    text="🧾 Generate Bill",
    command=generate_bill,
    bg="#8E44AD",
    fg="white",
    font=("Arial", 11, "bold"),
    padx=15,
    pady=5
)
btn_generate.pack(side=tk.RIGHT, padx=5)

# Cursor starts on Item Name
entry_name.focus()

# Start the application
root.mainloop()


