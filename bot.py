import logging
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes, MessageHandler, filters, ConversationHandler

# ========== KONFIGURASI ==========
TOKEN = "8613106283:AAHmqtaEXV6Gzp5EZQFXJULjsiT4F5iUcjc"
ADMIN_CHAT_ID = 7834043149  # ID Telegram @Digitalinkaja Anda
ADMIN_USERNAME = "Digitalinkaja"

# ========== STATE UNTUK CONVERSATION ==========
WAITING_DESCRIPTION = 1

# ========== DATA PRICELIST ==========
PRICELIST_TEXT = """📋 *Price List Jasa Digitalink* 💼

🎨 *Desain Visual*
• Desain Poster (Rp20.000)
• Banner (Rp20.000)

📸 *Konten Digital*
• Desain Feeds & Story Instagram (Rp10.000–15.000)
• Desain Postingan TikTok (Rp20.000)

📚 *Layouting*
• E-Book/Wattpad Cover (Rp25.000)
• Excel, Proposal, E-book template (Rp20.000/item)

✨ *Ilustrasi Kustom*
• Mulai dari Rp50.000 (harga tergantung kompleksitas)

Untuk pemesanan, gunakan /order"""

PRODUCTS = {
    "1": {"name": "Desain Poster", "price": 20000},
    "2": {"name": "Desain Feeds & Story Instagram", "price": 10000},
    "3": {"name": "Desain Postingan TikTok", "price": 20000},
    "4": {"name": "E-Book/Wattpad Cover", "price": 25000},
    "5": {"name": "Banner", "price": 20000},
    "6": {"name": "Excel, Proposal, E-book template", "price": 20000},
    "7": {"name": "Ilustrasi Kustom", "price": 50000}
}

# ========== DATA PEMBAYARAN ==========
PAYMENT_METHODS = """
💰 *Metode Pembayaran:*

1️⃣ *Dana*: 0882021231523
2️⃣ *GoPay*: 0882021231523  
3️⃣ *ShopeePay*: 0882021231523
4️⃣ *Bank Mandiri*: 310021578284
   a.n. Muhammad Daffa F.

📌 *Total pembayaran sesuai dengan pesanan Anda*
🖼️ Kirim FOTO bukti transfer setelah melakukan pembayaran
✅ Pesanan akan diproses setelah bukti diterima
"""

# ========== PENYIMPANAN PESANAN ==========
orders_db = {}

def save_order(user_id, username, first_name, product_name, price, description=""):
    """Simpan pesanan baru dengan deskripsi"""
    if user_id not in orders_db:
        orders_db[user_id] = []
    order_id = len(orders_db[user_id]) + 1
    order = {
        "order_id": order_id,
        "username": username,
        "first_name": first_name,
        "product_name": product_name,
        "price": price,
        "description": description,
        "status": "menunggu_pembayaran",
        "date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "payment_proof": None
    }
    orders_db[user_id].append(order)
    return order

def update_order_status(user_id, order_id, status, payment_proof_file_id=None):
    """Update status pesanan"""
    for order in orders_db.get(user_id, []):
        if order["order_id"] == order_id:
            order["status"] = status
            if payment_proof_file_id:
                order["payment_proof"] = payment_proof_file_id
            return order
    return None

def get_user_orders(user_id):
    return orders_db.get(user_id, [])

def get_latest_order(user_id):
    """Ambil pesanan terakhir user"""
    orders = orders_db.get(user_id, [])
    if orders:
        return orders[-1]
    return None

# ========== FUNGSI KIRIM PESAN KE ADMIN ==========
async def notify_admin(context: ContextTypes.DEFAULT_TYPE, text, photo_file_id=None, caption=None):
    """Kirim notifikasi ke admin @Digitalinkaja"""
    try:
        if photo_file_id:
            await context.bot.send_photo(chat_id=ADMIN_CHAT_ID, photo=photo_file_id, caption=caption or text, parse_mode="Markdown")
        else:
            await context.bot.send_message(chat_id=ADMIN_CHAT_ID, text=text, parse_mode="Markdown")
        print(f"✅ Notifikasi terkirim ke admin")
    except Exception as e:
        print(f"❌ Gagal kirim notifikasi: {e}")

# ========== MENU UTAMA ==========
async def main_menu(update: Update, context: ContextTypes.DEFAULT_TYPE, message=None):
    keyboard = [
        [InlineKeyboardButton("📋 Price List", callback_data="pricelist")],
        [InlineKeyboardButton("🛍️ Order", callback_data="order_menu")],
        [InlineKeyboardButton("📦 My Order", callback_data="myorder")],
        [InlineKeyboardButton("💳 Metode Pembayaran", callback_data="payment")],
        [InlineKeyboardButton("📞 Kontak Admin", callback_data="contacts")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    text = "🌟 *Selamat datang di Digitalinkbot* 🌟\n\nKami menyediakan jasa:\n✅ Desain Visual\n✅ Konten Digital\n✅ Layouting\n✅ Ilustrasi Kustom\n\nSilakan pilih menu di bawah:"
    if message:
        await message.edit_text(text, reply_markup=reply_markup, parse_mode="Markdown")
    else:
        await update.message.reply_text(text, reply_markup=reply_markup, parse_mode="Markdown")

# ========== COMMAND HANDLERS ==========
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await main_menu(update, context)

async def cmd_pricelist(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [[InlineKeyboardButton("🛒 Pesan Sekarang", callback_data="order_menu")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    if update.callback_query:
        await update.callback_query.message.edit_text(PRICELIST_TEXT, reply_markup=reply_markup, parse_mode="Markdown")
    else:
        await update.message.reply_text(PRICELIST_TEXT, reply_markup=reply_markup, parse_mode="Markdown")

async def cmd_payment(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [[InlineKeyboardButton("✅ Saya Sudah Bayar", callback_data="upload_payment")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    if update.callback_query:
        await update.callback_query.message.edit_text(PAYMENT_METHODS, reply_markup=reply_markup, parse_mode="Markdown")
    else:
        await update.message.reply_text(PAYMENT_METHODS, reply_markup=reply_markup, parse_mode="Markdown")

async def cmd_contacts(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = f"📞 *Hubungi Admin*\n\nSilakan hubungi admin untuk pertanyaan lebih lanjut:\n👉 @{ADMIN_USERNAME}\n\nAtau langsung chat via tombol di bawah."
    keyboard = [[InlineKeyboardButton("💬 Chat Admin", url=f"https://t.me/{ADMIN_USERNAME}")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    if update.callback_query:
        await update.callback_query.message.edit_text(text, reply_markup=reply_markup, parse_mode="Markdown")
    else:
        await update.message.reply_text(text, reply_markup=reply_markup, parse_mode="Markdown")

async def cmd_myorder(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    orders = get_user_orders(user_id)
    if not orders:
        text = "🚫 Anda belum memiliki pesanan.\nGunakan /order untuk memesan jasa."
    else:
        text = "📦 *Daftar Pesanan Anda:*\n\n"
        total = 0
        for idx, ord in enumerate(orders, 1):
            status_emoji = "⏳" if ord['status'] == "menunggu_pembayaran" else "🟢" if ord['status'] == "on_progres" else "✅"
            text += f"{idx}. {ord['product_name']}\n"
            text += f"   💰 Harga: Rp{ord['price']:,}\n"
            text += f"   📌 Status: {status_emoji} {ord['status']}\n"
            if ord.get('description'):
                desc_preview = ord['description'][:50] + "..." if len(ord['description']) > 50 else ord['description']
                text += f"   📝 Catatan: {desc_preview}\n"
            text += f"   📅 Tanggal: {ord['date']}\n\n"
            total += ord['price']
        text += f"*Total: Rp{total:,}*"
    keyboard = [[InlineKeyboardButton("🛒 Order Lagi", callback_data="order_menu")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    if update.callback_query:
        await update.callback_query.message.edit_text(text, reply_markup=reply_markup, parse_mode="Markdown")
    else:
        await update.message.reply_text(text, reply_markup=reply_markup, parse_mode="Markdown")

async def cmd_order(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = "🛍️ *Pilih jasa yang ingin dipesan:*\n\n"
    keyboard = []
    for pid, prod in PRODUCTS.items():
        keyboard.append([InlineKeyboardButton(f"{prod['name']} - Rp{prod['price']:,}", callback_data=f"order_{pid}")])
    keyboard.append([InlineKeyboardButton("🔙 Kembali ke Menu", callback_data="main_menu")])
    reply_markup = InlineKeyboardMarkup(keyboard)
    if update.callback_query:
        await update.callback_query.message.edit_text(text, reply_markup=reply_markup, parse_mode="Markdown")
    else:
        await update.message.reply_text(text, reply_markup=reply_markup, parse_mode="Markdown")

# ========== FUNGSI MENERIMA DESKRIPSI ==========
async def get_description(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Menerima deskripsi pesanan dari pelanggan"""
    description = update.message.text
    product = context.user_data.get('temp_product')
    
    if not product:
        await update.message.reply_text("❌ Sesi pesanan habis. Silakan pesan ulang dengan /order")
        return ConversationHandler.END
    
    # Simpan pesanan dengan deskripsi
    user = update.effective_user
    order = save_order(
        user_id=user.id,
        username=user.username,
        first_name=user.first_name,
        product_name=product['name'],
        price=product['price'],
        description=description
    )
    
    # Notifikasi ke admin
    admin_text = f"🆕 *PESANAN BARU!*\n\n"
    admin_text += f"👤 Pelanggan: {user.first_name} (@{user.username})\n"
    admin_text += f"🆔 User ID: {user.id}\n"
    admin_text += f"📦 Produk: {product['name']}\n"
    admin_text += f"💰 Harga: Rp{product['price']:,}\n"
    admin_text += f"🆔 Order ID: {order['order_id']}\n"
    admin_text += f"📝 *Deskripsi Pesanan:*\n{description}\n\n"
    admin_text += f"📅 Waktu: {order['date']}"
    await notify_admin(context, admin_text)
    
    # Konfirmasi ke pelanggan
    text = f"✅ *Pesanan berhasil dibuat!*\n\n"
    text += f"📦 Produk: {product['name']}\n"
    text += f"💰 Harga: Rp{product['price']:,}\n"
    text += f"🆔 Order ID: {order['order_id']}\n"
    text += f"📝 *Deskripsi yang Anda berikan:*\n{description}\n\n"
    text += f"📌 Status: Menunggu Pembayaran\n\n"
    text += "Silakan lakukan pembayaran ke:\n"
    text += "💰 *Dana/GoPay/ShopeePay*: 0882021231523\n"
    text += "🏦 *Bank Mandiri*: 310021578284 a.n. Muhammad Daffa F.\n\n"
    text += f"📸 Setelah bayar, kirimkan FOTO bukti transfer ke bot ini.\n\n"
    text += "Gunakan /myorder untuk cek status pesanan"
    
    keyboard = [[InlineKeyboardButton("✅ Saya Sudah Bayar", callback_data="upload_payment")]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    await update.message.reply_text(text, reply_markup=reply_markup, parse_mode="Markdown")
    
    # Hapus data temporary
    context.user_data.pop('temp_product', None)
    
    return ConversationHandler.END

async def cancel_description(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Batalkan input deskripsi"""
    await update.message.reply_text("❌ Pemesanan dibatalkan. Ketik /order untuk memesan ulang.")
    context.user_data.pop('temp_product', None)
    return ConversationHandler.END

# ========== PROSES ORDER (Memilih Produk) ==========
async def process_order(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    if data == "main_menu":
        await main_menu(update, context, message=query.message)
    elif data == "pricelist":
        await cmd_pricelist(update, context)
    elif data == "order_menu":
        await cmd_order(update, context)
    elif data == "myorder":
        await cmd_myorder(update, context)
    elif data == "payment":
        await cmd_payment(update, context)
    elif data == "contacts":
        await cmd_contacts(update, context)
    elif data == "upload_payment":
        text = "📸 *Kirim Bukti Pembayaran*\n\nSilakan kirimkan FOTO bukti transfer Anda.\n\n✅ Cukup kirim fotonya saja, tidak perlu format apapun.\n\n📌 Bot akan otomatis menghubungkan bukti dengan pesanan terakhir Anda."
        await query.message.edit_text(text, parse_mode="Markdown")
        context.user_data['waiting_payment'] = True
    elif data.startswith("order_"):
        product_id = data.split("_")[1]
        product = PRODUCTS.get(product_id)
        if product:
            # Simpan produk sementara
            context.user_data['temp_product'] = product
            
            # Minta deskripsi pesanan
            text = f"🛍️ *Anda memilih: {product['name']}*\n"
            text += f"💰 Harga: Rp{product['price']:,}\n\n"
            text += "✏️ *Silakan tuliskan detail pesanan Anda:*\n\n"
            text += "Contoh deskripsi:\n"
            text += "• Warna yang diinginkan: Biru dan Putih\n"
            text += "• Ukuran: 1080x1080 px\n"
            text += "• Referensi: (bisa kirim link atau jelaskan)\n"
            text += "• Teks yang harus dimuat: ...\n\n"
            text += "Atau ketik /cancel untuk membatalkan pesanan."
            
            await query.message.edit_text(text, parse_mode="Markdown")
            return WAITING_DESCRIPTION

# ========== HANDLE BUKTI PEMBAYARAN ==========
async def handle_payment_proof(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Menerima bukti pembayaran - cukup kirim foto saja"""
    user = update.effective_user
    message = update.effective_message
    
    # Cek apakah user sedang dalam mode upload bukti
    if not context.user_data.get('waiting_payment'):
        if message.photo:
            user_orders = get_user_orders(user.id)
            if not user_orders:
                await message.reply_text("❌ Anda belum memiliki pesanan. Silakan pesan dulu dengan /order")
                return
        else:
            return
    
    # Pastikan yang dikirim adalah foto
    if not message.photo:
        await message.reply_text("❌ Silakan kirimkan FOTO bukti pembayaran.")
        return
    
    # Ambil pesanan terakhir user
    latest_order = get_latest_order(user.id)
    
    if not latest_order:
        await message.reply_text("❌ Anda belum memiliki pesanan. Silakan pesan dulu dengan /order")
        context.user_data['waiting_payment'] = False
        return
    
    order_id = latest_order['order_id']
    
    # Update status jadi on_progres
    update_order_status(user.id, order_id, "on_progres")
    
    # Ambil file ID foto
    photo_file_id = message.photo[-1].file_id
    
    # Ambil caption jika ada
    caption_text = message.caption or "Tidak ada keterangan"
    
    # Kirim notifikasi ke admin dengan foto
    admin_text = f"💵 *BUKTI PEMBAYARAN DITERIMA*\n\n"
    admin_text += f"👤 Pelanggan: {user.first_name} (@{user.username})\n"
    admin_text += f"🆔 User ID: {user.id}\n"
    admin_text += f"📦 Produk: {latest_order['product_name']}\n"
    admin_text += f"💰 Harga: Rp{latest_order['price']:,}\n"
    admin_text += f"🆔 Order ID: {order_id}\n"
    admin_text += f"📝 *Deskripsi Pesanan:*\n{latest_order.get('description', 'Tidak ada deskripsi')}\n\n"
    admin_text += f"📅 Tanggal Order: {latest_order['date']}\n\n"
    admin_text += f"📝 Keterangan pelanggan: {caption_text}\n\n"
    admin_text += f"✅ Segera proses pesanan ini dan hubungi pelanggan jika diperlukan."
    
    await notify_admin(context, admin_text, photo_file_id)
    
    # Konfirmasi ke pelanggan
    await message.reply_text(
        f"✅ *Bukti pembayaran diterima!*\n\n"
        f"📦 Pesanan: {latest_order['product_name']}\n"
        f"🆔 Order ID: {order_id}\n"
        f"📌 Status: *On Progres*\n\n"
        f"Terima kasih sudah mempercayakan jasa kami! 🎉\n"
        f"Admin akan segera memproses pesanan Anda.\n\n"
        f"Gunakan /myorder untuk cek status terbaru.",
        parse_mode="Markdown"
    )
    
    context.user_data['waiting_payment'] = False

# ========== MAIN ==========
def main():
    app = Application.builder().token(TOKEN).build()
    
    # Conversation handler untuk deskripsi pesanan
    conv_handler = ConversationHandler(
        entry_points=[CallbackQueryHandler(process_order, pattern="^order_")],
        states={
            WAITING_DESCRIPTION: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_description)],
        },
        fallbacks=[CommandHandler("cancel", cancel_description)],
    )
    
    # Command handlers
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("pricelist", cmd_pricelist))
    app.add_handler(CommandHandler("payment", cmd_payment))
    app.add_handler(CommandHandler("contacts", cmd_contacts))
    app.add_handler(CommandHandler("myorder", cmd_myorder))
    app.add_handler(CommandHandler("order", cmd_order))
    app.add_handler(CommandHandler("cancel", cancel_description))
    
    # Callback handler untuk menu (selain order_)
    app.add_handler(CallbackQueryHandler(process_order, pattern="^(?!order_).*"))
    
    # Conversation handler untuk proses order dengan deskripsi
    app.add_handler(conv_handler)
    
    # Handler untuk bukti pembayaran
    app.add_handler(MessageHandler(filters.PHOTO, handle_payment_proof))
    
    print("=" * 50)
    print("✅ Bot Digitalinkbot sedang berjalan...")
    print(f"📨 Notifikasi akan dikirim ke @{ADMIN_USERNAME} (ID: {ADMIN_CHAT_ID})")
    print("=" * 50)
    print("📝 FITUR DESKRIPSI PESANAN:")
    print("   Pelanggan akan diminta menulis detail pesanan")
    print("   Contoh: warna, ukuran, referensi, teks yang dimuat")
    print("=" * 50)
    print("📸 FITUR BUKTI PEMBAYARAN:")
    print("   Pelanggan CUKUP KIRIM FOTO, tanpa format apapun")
    print("=" * 50)
    print("Bot siap digunakan! Testing di Telegram: @Digitalinkbot")
    print("=" * 50)
    
    app.run_polling()

if __name__ == "__main__":
    main()