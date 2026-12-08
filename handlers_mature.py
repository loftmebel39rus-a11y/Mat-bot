import logging
from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

from mature_engine import MaturePromptCompiler

logger = logging.getLogger("derzhis_studio.mature")
router = Router(name="mature_router")

# Инициализация компилятора
compiler = MaturePromptCompiler()

# Машина состояний для модуля 18+
class MatureStates(StatesGroup):
    waiting_age = State()
    choosing_mood = State()
    waiting_prompt = State()

# Хранилище выбранного настроения (в MVP)
USER_MOODS = {}

@router.message(Command("mature"))
async def cmd_mature_start(message: types.Message, state: FSMContext):
    """Точка входа в модуль 18+."""
    await state.set_state(MatureStates.waiting_age)
    
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Мне есть 18 лет", callback_data="mature_age:yes")],
        [InlineKeyboardButton(text="❌ Мне нет 18 лет", callback_data="mature_age:no")]
    ])
    
    await message.answer(
        "⚠️ <b>ВНИМАНИЕ! КОНТЕНТ 18+</b>\n\n"
        "Вы заходите в зону <b>Mature / Dark Art</b> (художественная эротика, нуар, будуар).\n"
        "Нажимая кнопку ниже, вы подтверждаете, что вам исполнилось 18 лет, "
        "и вы несете полную ответственность за просмотр такого контента.",
        parse_mode="HTML",
        reply_markup=kb
    )

@router.callback_query(F.data.startswith("mature_age:"), MatureStates.waiting_age)
async def process_age_gate(call: types.CallbackQuery, state: FSMContext):
    """Обработка Age-Gate."""
    action = call.data.split(":")[1]
    
    if action == "no":
        await state.clear()
        await call.message.edit_text("⛔ Доступ заблокирован. Возвращайтесь, когда вам исполнится 18.")
        await call.answer()
        return
        
    # Если подтвердил 18+
    await state.set_state(MatureStates.choosing_mood)
    
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="🔥 Passion (Драма)", callback_data="mature_mood:passion"))
    builder.row(InlineKeyboardButton(text="🕵️ Mystery (Нуар)", callback_data="mature_mood:mystery"))
    builder.row(InlineKeyboardButton(text="🖤 Dominant (Власть)", callback_data="mature_mood:dominant"))
    builder.row(InlineKeyboardButton(text="🌸 Sensual (Нежность)", callback_data="mature_mood:sensual"))
    
    await call.message.edit_text(
        "✅ Доступ разрешен.\n\n"
        "Выберите <b>настроение</b> для арт-кадра:",
        parse_mode="HTML",
        reply_markup=builder.as_markup()
    )
    await call.answer()

@router.callback_query(F.data.startswith("mature_mood:"), MatureStates.choosing_mood)
async def process_mood_select(call: types.CallbackQuery, state: FSMContext):
    """Выбор настроения и переход к вводу текста."""
    mood = call.data.split(":")[1]
    user_id = call.from_user.id
    USER_MOODS[user_id] = mood
    
    await state.set_state(MatureStates.waiting_prompt)
    
    mood_names = {
        "passion": "🔥 Passion (Драма)",
        "mystery": "🕵️ Mystery (Нуар)",
        "dominant": "🖤 Dominant (Власть)",
        "sensual": "🌸 Sensual (Нежность)"
    }
    
    await call.message.edit_text(
        f"Выбрано настроение: <b>{mood_names.get(mood, mood)}</b>\n\n"
        "Опишите сюжет кадра (например: <i>'девушка в темной комнате у окна'</i> или <i>'роковая леди в шелковом платье'</i>).\n\n"
        "Нейросеть YandexART сгенерирует кинематографичный арт-хаус.",
        parse_mode="HTML"
    )
    await call.answer()

@router.message(MatureStates.waiting_prompt, F.text)
async def handle_prompt_generation(message: types.Message, state: FSMContext):
    """Генерация промпта и текста на основе запроса пользователя."""
    user_id = message.from_user.id
    user_text = message.text.strip()
    mood = USER_MOODS.get(user_id, "sensual")
    
    await state.clear()
    wait_msg = await message.answer("⏳ <i>Компилирую промпт и генерирую арт...</i>", parse_mode="HTML")
    
    try:
        # 1. Компиляция визуального промпта
        visual_prompt = compiler.compile_erotic_visual(user_text, mood=mood)
        
        # 2. Генерация НЛП-текста
        nlp_text = compiler.compile_erotic_text(user_text, vak="kinesthetic")
        
        # 3. Имитация отправки в YandexART (заглушка для теста)
        # В реальной сборке здесь будет вызов ai_engine.generate_image(visual_prompt)
        
        await wait_msg.delete()
        
        await message.answer(
            "🎬 <b>Арт-хаус кадр скомпилирован!</b>\n\n"
            f"📸 <b>Промпт для YandexART:</b>\n<code>{visual_prompt}</code>\n\n"
            f"📝 <b>Текст (НЛП):</b>\n<i>{nlp_text}</i>\n\n"
            "💡 <i>На этом этапе бот передает промпт нейросети и возвращает готовую картинку.</i>",
            parse_mode="HTML"
        )
        
    except Exception as e:
        logger.error(f"Ошибка генерации Mature: {e}")
        await wait_msg.delete()
        await message.answer("⚠️ Произошла ошибка при компиляции промпта. Попробуйте еще раз.")