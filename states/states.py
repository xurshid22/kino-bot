from aiogram.fsm.state import State, StatesGroup


class AddMovieStates(StatesGroup):
    """Kino qo'shish FSM holatlari."""
    waiting_for_code = State()
    waiting_for_title = State()
    waiting_for_video = State()


class BroadcastStates(StatesGroup):
    """Reklama tarqatish FSM holatlari."""
    waiting_for_content = State()
    waiting_for_confirm = State()


class AddChannelStates(StatesGroup):
    """Homiy kanal qo'shish FSM holatlari."""
    waiting_for_channel_id = State()
    waiting_for_title = State()
    waiting_for_invite_link = State()


class DeleteMovieStates(StatesGroup):
    """Kino o'chirish FSM holatlari."""
    waiting_for_code = State()


class DeleteChannelStates(StatesGroup):
    """Kanal o'chirish FSM holatlari."""
    waiting_for_channel_id = State()


class AddAdminStates(StatesGroup):
    """Admin qo'shish FSM holatlari."""
    waiting_for_user_id = State()
    waiting_for_username = State()


class DeleteAdminStates(StatesGroup):
    """Admin o'chirish FSM holatlari."""
    waiting_for_user_id = State()
