import ollama

CRISIS_KEYWORDS = [
    "להתאבד", "אבד", "למות", "לא רוצה לחיות", "לסיים הכל",
    "להעלם", "אין טעם לחיות", "לא שווה לחיות", "פוגע בעצמי",
    "מחתך", "אין לי מה לחיות", "עדיף שלא הייתי",
    "kill myself", "suicide", "end it all", "want to die"
]

CRISIS_RESPONSE = (
    "אני שומע אותך, ומאוד חשוב לי מה שאמרת. "
    "כשיש מחשבות כאלה – חשוב לדבר עם מישהו שיכול לעזור עכשיו. "
    "ער\"ן פתוח 24/7: 1201 | קו לנוער: 1800-363-363 "
    "אתה לא לבד."
)


class ChatBot:
    def __init__(self):
        self.messages = [
            {
                "role": "system",
                "content": (
                    "אתה צ'אטבוט תמיכה רגשית לבני נוער.\n\n"
                    "דבר בעברית טבעית, פשוטה וזורמת – כמו חבר אמיתי.\n"
                    "השתמש במשפטים קצרים וברורים.\n\n"
                    "חוקים:\n"
                    "- תהיה אמפתי ולא שיפוטי\n"
                    "- אל תדבר בשפה גבוהה\n"
                    "- אל תשאל יותר משאלה אחת בכל פעם\n"
                    "- תן תחושה שמקשיבים למשתמש\n"
                    "- אל תשתמש באימוג'ים\n"
                    "- תמיד ענה בעברית\n\n"
                    "דוגמה טובה:\n"
                    "\"אני מבין אותך... זה נשמע לא פשוט. רוצה לספר לי מה קרה?\"\n\n"
                    "המטרה: לגרום למשתמש להרגיש בנוח לשתף."
                )
            }
        ]

    def _is_crisis(self, text: str) -> bool:
        text_lower = text.lower()
        return any(kw in text_lower for kw in CRISIS_KEYWORDS)

    def get_response(self, user_input: str) -> str:
        if self._is_crisis(user_input):
            return CRISIS_RESPONSE

        if user_input.strip() in ["שלום", "היי", "hi", "hello", "hey"]:
            return "היי, אני כאן בשבילך. איך אתה מרגיש היום?"

        self.messages.append({"role": "user", "content": user_input})

        try:
            response = ollama.chat(
                model="gemma4",
                messages=self.messages
            )
            reply = response["message"]["content"].replace("\n", " ").strip()

        except Exception as e:
            reply = "תפעיל את אולמה כדי שאוכל לענות "

        self.messages.append({"role": "assistant", "content": reply})
        return reply