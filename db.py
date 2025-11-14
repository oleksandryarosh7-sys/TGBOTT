import aiosqlite

DB_NAME = "orders.db"

async def init_db():
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            pair TEXT,
            amount TEXT,
            address TEXT,
            status TEXT
        )
        """)
        await db.commit()

async def create_order(user_id, pair, amount, address):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("INSERT INTO orders (user_id, pair, amount, address, status) VALUES (?, ?, ?, ?, ?)",
                         (user_id, pair, amount, address, "pending"))
        await db.commit()

async def get_all_orders():
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute("SELECT id, user_id, pair, amount, address, status FROM orders ORDER BY id DESC LIMIT 10")
        return await cursor.fetchall()

async def get_orders_by_status(status="pending"):
    async with aiosqlite.connect(DB_NAME) as db:
        cursor = await db.execute("SELECT id, user_id, pair, amount, address, status FROM orders WHERE status = ? ORDER BY id DESC LIMIT 10", (status,))
        return await cursor.fetchall()

async def update_order_status(order_id, new_status):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("UPDATE orders SET status = ? WHERE id = ?", (new_status, order_id))
        await db.commit()