"""Premium creator Hinglish — natural, not cringe."""

COPY = {
    # Auth
    'login_title': 'System Login',
    'login_sub': 'Apna creator dashboard access kar',
    'register_title': 'Creator Profile Initialize Kar',
    'register_sub': 'Elite creators yahi se start karte hain',
    'enter_os': 'OS Mein Enter Kar',
    'create_account': 'Account Create Kar',
    'logout': 'Logout',
    'welcome_back': 'Welcome back creator 🔥',
    'account_created': 'Account ready hai — ab apna creator path set kar',

    # Nav
    'nav_dashboard': 'Dashboard',
    'nav_focus': 'Focus',
    'nav_missions': 'Missions',
    'nav_mentor': 'AI Mentor',
    'nav_portfolio': 'Portfolio',
    'nav_leaderboard': 'Leaderboard',
    'nav_analytics': 'Analytics',
    'nav_alerts': 'Alerts',

    # Dashboard
    'dash_welcome': 'Welcome',
    'dash_xp_next': 'XP to next level',
    'dash_active_missions': 'Active Missions',
    'dash_view_all': 'Sab Dekho',
    'dash_daily_quests': 'Daily Quests',
    'dash_activity': 'Activity Feed',
    'dash_achievements': 'Achievements',
    'dash_start_focus': 'Focus Mode ON Kar',
    'dash_focus_stat': 'Focus Sessions',
    'dash_missions_done': 'Missions Done',
    'dash_streak': 'Streak',
    'dash_no_missions': 'Koi active mission nahi — mission board se accept kar',

    # Missions
    'mission_board': 'Mission Board',
    'mission_accept': 'Mission Accept Kar',
    'mission_upload': 'Apna Edit Upload Kar',
    'mission_submit_review': 'AI Review Ke Liye Submit Kar',
    'mission_complete_dominated': 'Mission successfully dominate kar diya 🔥',
    'mission_pending': 'AI review chal rahi hai — thoda wait kar',
    'mission_revision': 'Revision chahiye — feedback padh ke dubara upload kar',
    'mission_rejected': 'Proof weak tha — dubara try kar',
    'mission_xp_only_approved': 'XP sirf AI approval ke baad milega — fake progress nahi',

    # Timer
    'timer_title': 'Focus Timer',
    'timer_sub': 'Deep work session start kar',
    'timer_start': 'Start Kar',
    'timer_focus_on': 'Focus Mode ON',
    'timer_complete': 'Session complete — XP earned 🔥',
    'timer_break': 'Break le aur recharge ho ja',

    # Mentor
    'mentor_title': 'AI Creator Mentor',
    'mentor_sub': 'Tera personal editor coach & creative director',
    'mentor_placeholder': 'Apna edit, doubt ya goal likh…',
    'mentor_send': 'Send Kar',

    # Onboarding
    'onboard_step1': 'Kis skill ko master karna chahta hai?',
    'onboard_step1_sub': 'Apna primary software choose kar — poora OS customize ho jayega',
    'onboard_step2': 'Abhi kis level pe hai?',
    'onboard_step2_sub': 'Missions aur mentor guidance iske hisaab se adapt hogi',
    'onboard_step3': 'Main goal kya hai?',
    'onboard_step3_sub': 'Roadmap aur XP pace ispe depend karega',
    'onboard_finish': 'Creator OS Launch Kar',
    'onboard_skip_later': 'Baad mein change kar sakta hai settings se',

    # General
    'xp_earn_time': 'XP earn karne ka time aa gaya',
    'consistency': 'Consistency maintain kar — elite creators excuses nahi dete',
    'loading': 'Loading…',
}


def t(key: str, default: str = '') -> str:
    return COPY.get(key, default or key)
