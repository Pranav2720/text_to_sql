few_shots = [
    {
        "Question": "How many t-shirts are available in size L?",
        "SQLQuery": "SELECT COUNT(*) FROM t_shirts WHERE size = 'L';",
        "SQLResult": "150",
        "Answer": "There are 150 t-shirts available in size L."
    },
    {
        "Question": "What are the top 5 most expensive t-shirts?",
        "SQLQuery": "SELECT name, price FROM t_shirts ORDER BY price DESC LIMIT 5;",
        "SQLResult": "[('Premium Cotton', 29.99), ('Designer Edition', 24.99), ('Limited Edition', 22.99), ('Sports Performance', 19.99), ('Classic Fit', 18.99)]",
        "Answer": "The top 5 most expensive t-shirts are: Premium Cotton ($29.99), Designer Edition ($24.99), Limited Edition ($22.99), Sports Performance ($19.99), and Classic Fit ($18.99)."
    },
    {
        "Question": "How many medium size Puma t-shirts are in stock?",
        "SQLQuery": "SELECT stock_quantity FROM t_shirts WHERE brand = 'Puma' AND size = 'M';",
        "SQLResult": "75",
        "Answer": "There are 75 medium size Puma t-shirts in stock."
    },
    {
        "Question": "What is the average price of t-shirts by brand?",
        "SQLQuery": "SELECT brand, AVG(price) as average_price FROM t_shirts GROUP BY brand;",
        "SQLResult": "[('Nike', 19.99), ('Adidas', 18.50), ('Puma', 17.75), ('Under Armour', 21.25)]",
        "Answer": "The average prices by brand are: Nike $19.99, Adidas $18.50, Puma $17.75, and Under Armour $21.25."
    },
    {
        "Question": "Which t-shirts have less than 50 items in stock?",
        "SQLQuery": "SELECT name, brand, stock_quantity FROM t_shirts WHERE stock_quantity < 50;",
        "SQLResult": "[('Limited Edition', 'Nike', 25), ('Vintage Collection', 'Adidas', 30)]",
        "Answer": "The t-shirts with less than 50 items in stock are: Limited Edition (Nike) with 25 items and Vintage Collection (Adidas) with 30 items."
    }
]