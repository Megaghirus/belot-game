import asyncio
import random
import logging
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import InlineKeyboardButton
from aiogram.exceptions import TelegramBadRequest

# --- 1. CONFIGURARE ---
TOKEN = "8200600609:AAHa97WHmCNCr0U9hUnzDhuSGoFHWs1HvQo" 
logging.basicConfig(level=logging.INFO)
bot = Bot(token=TOKEN)
dp = Dispatcher()

# --- 2. LOCALIZARE & SIMBOLURI ---
TEXTS = {
    'ro': {
        'welcome': "👋 Bine ai venit la Belot Moldova!\nAlege limba / Выберите язык:",
        'lang_set': "🇷🇴 Limba setată: Română.\nScrie /join pentru a intra la masă.",
        'table_full': "⛔ Masa este plină!",
        'joined': "✅ Te-ai așezat la masă! ({count}/4)",
        'already_in': "⚠️ Ești deja la masă.",
        'game_start': "🎮 Masa e plină! Începe licitația!",
        'your_hand': "Cărțile tale:",
        'bid_phase': "📢 LICITAȚIE\nE rândul lui {name}.",
        'bid_ask': "Ce licitezi?",
        'pass': "PAS",
        'all_pass': "🔄 Toți au zis PAS. Se amestecă din nou.",
        'bid_rez': "🔔 {name} a ales: {bid}!",
        'game_on': "⚔️ JOCUL A ÎNCEPUT!\nAtu: {trump}\nCine a ales: {bidder}",
        'not_turn': "✋ Nu e rândul tău!",
        'played': "A jucat: {card}",
        'winner': "🏆 Mâna câștigată de {name}!",
    },
    'ru': {
        'welcome': "👋 Добро пожаловать!\nAlege limba / Выберите язык:",
        'lang_set': "🇷🇺 Язык установлен: Русский.\nНапишите /join чтобы сесть за стол.",
        'table_full': "⛔ Стол полон!",
        'joined': "✅ Вы сели за стол! ({count}/4)",
        'already_in': "⚠️ Вы уже за столом.",
        'game_start': "🎮 Игра начинается! Торги!",
        'your_hand': "Ваши карты:",
        'bid_phase': "📢 ТОРГИ\nХод игрока {name}.",
        'bid_ask': "Ваша ставка?",
        'pass': "ПАС",
        'all_pass': "🔄 Все ПАС. Перераздача.",
        'bid_rez': "🔔 {name} выбрал: {bid}!",
        'game_on': "⚔️ ИГРА НАЧАЛАСЬ!\nКозырь: {trump}\nЗаказал: {bidder}",
        'not_turn': "✋ Не твой ход!",
        'played': "Сыграл: {card}",
        'winner': "🏆 Взятку забрал {name}!",
    }
}

# Simboluri vizuale pentru cărți
CARD_ICONS = {
    '♣️': '♣', '♦️': '♦', '♥️': '♥', '♠️': '♠'
}

# --- 3. GAME ENGINE ---
SUITS = ['♣️', '♦️', '♥️', '♠️']
RANKS = ['7', '8', '9', '10', 'J', 'Q', 'K', 'A']
SUIT_ORDER = {'♣️': 0, '♦️': 1, '♥️': 2, '♠️': 3}
RANK_ORDER = {'7':0, '8':1, '9':2, '10':3, 'J':4, 'Q':5, 'K':6, 'A':7}

class Card:
    def __init__(self, rank, suit):
        self.rank = rank
        self.suit = suit
    
    def __str__(self):
        # Formatare frumoasă: [A♥]
        icon = CARD_ICONS.get(self.suit, self.suit)
        return f"[{self.rank}{icon}]"
        
    def sort_value(self):
        return SUIT_ORDER[self.suit] * 10 + RANK_ORDER[self.rank]

class GameSession:
    def __init__(self):
        self.players = []       
        self.player_names = {}
        self.player_langs = {}
        
        # Stocăm mesajul principal (Dashboard) pentru fiecare jucător ca să îl putem edita
        self.dashboard_messages = {} # {player_id: message_id}
        
        self.deck = []
        self.hands = {}         
        self.turn = 0           
        self.dealer = 0         
        self.trump = None       
        self.bidder = None      
        self.passes_count = 0   
        self.state = "lobby"
        
        # Cărțile de pe masă: {player_id: Card}
        self.table_cards = {} 
        # Ordinea în care s-au pus cărțile jos (pentru afișare corectă)
        self.table_order = []

    def _t(self, user_id, key, **kwargs):
        lang = self.player_langs.get(user_id, 'ro')
        text = TEXTS[lang].get(key, key)
        return text.format(**kwargs)

    def create_deck(self):
        self.deck = [Card(r, s) for s in SUITS for r in RANKS]
        random.shuffle(self.deck)

    def deal_first_5(self):
        self.hands = {p: [] for p in self.players}
        for player_id in self.players:
            self.hands[player_id] = [self.deck.pop() for _ in range(5)]
            self.sort_hand(player_id)
            
    def deal_remaining_3(self):
        for player_id in self.players:
            extra = [self.deck.pop() for _ in range(3)]
            self.hands[player_id].extend(extra)
            self.sort_hand(player_id)

    def sort_hand(self, player_id):
        self.hands[player_id].sort(key=lambda c: c.sort_value())

    def get_table_visualization(self, viewer_id):
        """
        Generează un 'desen' ASCII al mesei.
        Masa e mereu rotită astfel încât 'viewer_id' să fie jos (Sud).
        """
        if not self.players:
            return ""
            
        # Găsim indexul privitorului
        try:
            my_idx = self.players.index(viewer_id)
        except ValueError:
            return "Spectator"

        # Definim pozițiile relative: 0=Tu, 1=Stânga, 2=Sus(Partener), 3=Dreapta
        # Indecșii reali din lista players:
        idx_south = my_idx
        idx_west = (my_idx + 1) % 4
        idx_north = (my_idx + 2) % 4
        idx_east = (my_idx + 3) % 4
        
        # Mapăm pozițiile la jucători
        positions = [
            ("SUD (Tu)", self.players[idx_south]),
            ("VEST", self.players[idx_west] if len(self.players) > 1 else None),
            ("NORD", self.players[idx_north] if len(self.players) > 2 else None),
            ("EST", self.players[idx_east] if len(self.players) > 3 else None),
        ]
        
        # Extragem cărțile de pe masă sau punem un spațiu gol
        cards_on_table = {} # {pos_name: card_str}
        names_on_table = {}
        
        for pos_name, pid in positions:
            card_str = "  ⬜  " # Carte goală
            p_name = "..."
            
            if pid:
                p_name = self.player_names.get(pid, "Jucător")
                # Verificăm dacă a pus o carte jos
                if pid in self.table_cards:
                    card_str = str(self.table_cards[pid])
            
            cards_on_table[pos_name] = card_str
            names_on_table[pos_name] = p_name

        # CONSTRUIM DESENUL (Layout fix)
        #       NORD: Ion
        #          [Carte]
        # VEST: Ana       EST: Vasile
        # [Carte]         [Carte]
        #
        #       SUD: Tu
        #       [Carte]
        
        vis = (
            f"          👤 {names_on_table['NORD']}\n"
            f"               {cards_on_table['NORD']}\n\n"
            f"👤 {names_on_table['VEST']}                    👤 {names_on_table['EST']}\n"
            f"   {cards_on_table['VEST']}                                 {cards_on_table['EST']}\n\n"
            f"          👤 {names_on_table['SUD (Tu)']}\n"
            f"               {cards_on_table['SUD (Tu)']}\n"
        )
        
        # Adăugăm info despre Atu și Tura curentă
        current_turn_name = self.player_names[self.players[self.turn]]
        trump_icon = self.trump if self.trump else "❓"
        
        status = f"\n----------------------------\n"
        status += f"🔱 ATU: {trump_icon}  |  ⏳ TURA: {current_turn_name}"
        
        return vis

game = GameSession()

# --- 4. FUNCȚII AUXILIARE UI (UPDATE DASHBOARD) ---

async def update_dashboard(player_id, phase="game"):
    """
    Această funcție șterge/editează mesajul vechi și pune starea actuală a mesei.
    Creează efectul de aplicație reală.
    """
    lang = game.player_langs.get(player_id, 'ro')
    
    # 1. Construim textul vizual
    visual_table = game.get_table_visualization(player_id)
    
    header = ""
    if game.state == "bidding":
        header = f"{TEXTS[lang]['bid_phase'].format(name=game.player_names[game.players[game.turn]])}\n"
    elif game.state == "playing":
        bidder_name = game.player_names.get(game.bidder, "?")
        header = f"{TEXTS[lang]['game_on'].format(trump=game.trump, bidder=bidder_name)}\n"
        
    full_text = f"{header}\nWait for players...\n\n`{visual_table}`"
    
    # 2. Construim tastatura (Butoanele de jos)
    builder = InlineKeyboardBuilder()
    
    # Dacă e faza de LICITAȚIE și e rândul jucătorului
    if game.state == "bidding" and game.players[game.turn] == player_id:
        builder.add(InlineKeyboardButton(text="♣️", callback_data="bid_♣️"))
        builder.add(InlineKeyboardButton(text="♦️", callback_data="bid_♦️"))
        builder.add(InlineKeyboardButton(text="♥️", callback_data="bid_♥️"))
        builder.add(InlineKeyboardButton(text="♠️", callback_data="bid_♠️"))
        ta = "Totul Atu" if lang == 'ro' else "Всё Козыри"
        fa = "Fără Atu" if lang == 'ro' else "Без Козыря"
        builder.add(InlineKeyboardButton(text=ta, callback_data="bid_TA"))
        builder.add(InlineKeyboardButton(text=fa, callback_data="bid_FA"))
        pas = TEXTS[lang]['pass']
        builder.add(InlineKeyboardButton(text=pas, callback_data="bid_PASS"))
        builder.adjust(4, 2, 1)

    # Dacă e faza de JOC
    elif game.state == "playing":
        # Arătăm cărțile din mână ca butoane
        hand = game.hands[player_id]
        # Dacă e rândul lui, butoanele sunt active. Dacă nu, am putea să le ascundem sau să le lăsăm.
        # Le lăsăm ca să își vadă cărțile.
        for idx, card in enumerate(hand):
            builder.add(InlineKeyboardButton(text=str(card), callback_data=f"play_{idx}"))
        builder.adjust(4)

    # 3. Trimitem sau Edităm
    # Încercăm să edităm mesajul anterior dacă există
    msg_id = game.dashboard_messages.get(player_id)
    
    try:
        if msg_id:
            await bot.edit_message_text(
                chat_id=player_id, 
                message_id=msg_id, 
                text=full_text, 
                reply_markup=builder.as_markup(),
                parse_mode="Markdown" # IMPORTANT pentru fontul monospaced la masă
            )
        else:
            # Dacă nu există, trimitem nou
            sent_msg = await bot.send_message(
                player_id, 
                full_text, 
                reply_markup=builder.as_markup(),
                parse_mode="Markdown"
            )
            game.dashboard_messages[player_id] = sent_msg.message_id
    except TelegramBadRequest:
        # Se întâmplă dacă mesajul e identic (nu s-a schimbat nimic). Ignorăm.
        pass
    except Exception as e:
        # Dacă mesajul e prea vechi, trimitem unul nou
        sent_msg = await bot.send_message(
            player_id, 
            full_text, 
            reply_markup=builder.as_markup(),
            parse_mode="Markdown"
        )
        game.dashboard_messages[player_id] = sent_msg.message_id

async def refresh_all_dashboards():
    for p in game.players:
        await update_dashboard(p)

# --- 5. HANDLERS ---

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(text="Română 🇷🇴", callback_data="lang_ro"))
    builder.add(InlineKeyboardButton(text="Русский 🇷🇺", callback_data="lang_ru"))
    await message.answer(TEXTS['ro']['welcome'], reply_markup=builder.as_markup())

@dp.callback_query(F.data.startswith("lang_"))
async def set_language(callback: types.CallbackQuery):
    lang_code = callback.data.split("_")[1]
    game.player_langs[callback.from_user.id] = lang_code
    game.player_names[callback.from_user.id] = callback.from_user.first_name
    await callback.message.edit_text(game._t(callback.from_user.id, 'lang_set'))

@dp.message(Command("join"))
async def cmd_join(message: types.Message):
    uid = message.from_user.id
    if uid not in game.player_langs:
        game.player_langs[uid] = 'ro'
        game.player_names[uid] = message.from_user.first_name

    if len(game.players) >= 4:
        await message.answer(game._t(uid, 'table_full'))
        return
    
    if uid not in game.players:
        game.players.append(uid)
        await message.answer(game._t(uid, 'joined', count=len(game.players)))
        
        # --- TEST MODE: SETAT LA 1 PENTRU TEST ---
        if len(game.players) >= 1: 
            await start_bidding_phase()
    else:
        await message.answer(game._t(uid, 'already_in'))

async def start_bidding_phase():
    game.state = "bidding"
    game.passes_count = 0
    game.create_deck()
    game.deal_first_5()
    game.turn = 0
    
    # Resetăm mesajele vechi
    game.dashboard_messages = {}
    
    await refresh_all_dashboards()

@dp.callback_query(F.data.startswith("bid_"))
async def handle_bid(callback: types.CallbackQuery):
    choice = callback.data.split("_")[1]
    uid = callback.from_user.id
    
    if uid != game.players[game.turn]:
        await callback.answer(game._t(uid, 'not_turn'), show_alert=True)
        return

    if choice == "PASS":
        game.passes_count += 1
        if game.passes_count == len(game.players):
            # Toți pass -> restart
            await callback.answer("Re-deal...", show_alert=False)
            await asyncio.sleep(1)
            await start_bidding_phase()
            return
        
        game.turn = (game.turn + 1) % len(game.players)
    else:
        game.trump = choice
        game.bidder = uid
        game.state = "playing"
        await start_gameplay_phase()
        return # Ieșim ca să nu facem update dublu

    await refresh_all_dashboards()

async def start_gameplay_phase():
    game.deal_remaining_3()
    game.turn = 0
    game.table_cards = {}
    game.table_order = []
    await refresh_all_dashboards()

@dp.callback_query(F.data.startswith("play_"))
async def handle_play(callback: types.CallbackQuery):
    idx = int(callback.data.split("_")[1])
    uid = callback.from_user.id
    
    if uid != game.players[game.turn]:
        await callback.answer(game._t(uid, 'not_turn'), show_alert=True)
        return
    
    # Validare simplă
    if idx >= len(game.hands[uid]): return

    # Jucăm cartea
    card = game.hands[uid].pop(idx)
    game.table_cards[uid] = card
    game.table_order.append(uid)
    
    # Trecem la următorul
    # Logica de final de mână (4 cărți jos) trebuie implementată aici
    # Momentan doar simulăm rotația
    if len(game.table_cards) == len(game.players):
        # Mâna e gata. Arătăm masa plină o secundă, apoi strângem
        await refresh_all_dashboards() 
        await asyncio.sleep(2)
        
        # Cineva câștigă (Simplificat: Primul câștigă mereu acum)
        winner = game.table_order[0] 
        # await bot.send_message(uid, f"Câștigă: {game.player_names[winner]}")
        
        # Resetăm masa
        game.table_cards = {}
        game.table_order = []
        game.turn = game.players.index(winner)
    else:
        game.turn = (game.turn + 1) % len(game.players)

    await refresh_all_dashboards()

async def main():
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())