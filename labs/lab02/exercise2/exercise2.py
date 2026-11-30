# Lab 02 Exercise 2: Kedai Order

# Order 1
item_price1 = 12.50
quantity1 = 4
distance_km1 = 8

subtotal1 = item_price1 * quantity1

if subtotal1 >= 200:
    discount1 = subtotal1 * 0.15
elif subtotal1 >= 100:
    discount1 = subtotal1 * 0.10
elif subtotal1 >= 50:
    discount1 = subtotal1 * 0.05
else:
    discount1 = 0
after_discount1 = subtotal1 - discount1

if after_discount1 >= 80:
    delivery_fee1 = 0
elif distance_km1 <= 5:
    delivery_fee1 = 5
else:
    delivery_fee1 = 5 + (distance_km1 - 5) * 1.50

total1 = after_discount1 + delivery_fee1
print(f"Order 1: RM{total1:.2f}")

# Order 2
item_price2 = 35.00
quantity2 = 3
distance_km2 = 8

subtotal2 = item_price2 * quantity2

if subtotal2 >= 200:
    discount2 = subtotal2 * 0.15
elif subtotal2 >= 100:
    discount2 = subtotal2 * 0.10
elif subtotal2 >= 50:
    discount2 = subtotal2 * 0.05
else:
    discount2 = 0
after_discount2 = subtotal2 - discount2

if after_discount2 >= 80:
    delivery_fee2 = 0
elif distance_km2 <= 5:
    delivery_fee2 = 5
else:
    delivery_fee2 = 5 + (distance_km2 - 5) * 1.50

total2 = after_discount2 + delivery_fee2
print(f"Order 2: RM{total2:.2f}")

# Order 3
item_price3 = 18.90
quantity3 = 12
distance_km3 = 6

subtotal3 = item_price3 * quantity3

if subtotal3 >= 200:
    discount3 = subtotal3 * 0.15
elif subtotal3 >= 100:
    discount3 = subtotal3 * 0.10
elif subtotal3 >= 50:
    discount3 = subtotal3 * 0.05
else:
    discount3 = 0
after_discount3 = subtotal3 - discount3

if after_discount3 >= 80:
    delivery_fee3 = 0
elif distance_km3 <= 5:
    delivery_fee3 = 5
else:
    delivery_fee3 = 5 + (distance_km3 - 5) * 1.50

total3 = after_discount3 + delivery_fee3
print(f"Order 3: RM{total3:.2f}")
