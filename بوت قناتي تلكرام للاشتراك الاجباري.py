from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters,
)
from telegram.error import TelegramError, BadRequest
import json
import os
from urllib.parse import quote


# =========================
# إعدادات البوت
# =========================

TOKEN = "8824022978:AAFZ8ydwSdSJW7PZpUaogRnQ7a_YPJGtkI0"

ADMIN_ID = 6750056714

OWNER_USERNAME = "@qllov"

CHANNEL_1 = "@dkdkkfss"
CHANNEL_2 = "@ppxaq"

BOT_USERNAME = "ASSSKPObot"

# =========================
# نظام الإحالة
# =========================

REFERRALS_NEEDED = 10
REFERRAL_REWARD = 10

DATA_FILE = "data.json"


# =========================
# السلع
# =========================

PRODUCTS = [
    {
        "title": "استرجاع حساب TikTok",
        "description": "شرح خطوات استرجاع الحساب من خلال طرق الاسترداد الرسمية.",
        "price_points": 2000,
        "price_stars": 0
    },
    {
        "title": "استرجاع حساب TikTok المقفول",
        "description": "شرح طريقة تقديم طلب مراجعة واسترداد الحساب المقفول.",
        "price_points": 0,
        "price_stars": 8000
    },
    {
        "title": "استرجاع الرسائل المحظورة",
        "description": "شرح طرق التعامل مع حظر الرسائل وتقديم طلب مراجعة رسمي.",
        "price_points": 5,
        "price_stars": 0
    },
    {
        "title": "تعليم حماية حساب TikTok",
        "description": "شرح إعدادات الأمان وحماية الحساب من الاختراق.",
        "price_points": 100,
        "price_stars": 100
    },
    {
        "title": "تعليم تقديم طعن صحيح",
        "description": "شرح كيفية كتابة طلب مراجعة واضح ومناسب لدعم TikTok.",
        "price_points": 150,
        "price_stars": 150
    },
    {
        "title": "تعليم تأمين الحساب بعد استرجاعه",
        "description": "خطوات تأمين الحساب وتحديث وسائل الاسترداد بعد استرجاعه.",
        "price_points": 200,
        "price_stars": 200
    }
]


# =========================
# البيانات
# =========================

def load_data():

    if not os.path.exists(DATA_FILE):

        return {
            "users": {},
            "lessons": []
        }

    try:

        with open(
            DATA_FILE,
            "r",
            encoding="utf-8"
        ) as file:

            result = json.load(file)

        if not isinstance(result, dict):
            raise ValueError

        result.setdefault("users", {})
        result.setdefault("lessons", [])

        return result

    except Exception as e:

        print("خطأ في قراءة البيانات:", e)

        return {
            "users": {},
            "lessons": []
        }


def save_data():

    try:

        with open(
            DATA_FILE,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                data,
                file,
                ensure_ascii=False,
                indent=4
            )

    except Exception as e:

        print(
            "خطأ في حفظ البيانات:",
            e
        )


data = load_data()


# =========================
# إنشاء مستخدم
# =========================

def ensure_user(
    user_id,
    username=None
):

    user_id = str(user_id)

    if user_id not in data["users"]:

        data["users"][user_id] = {

            "points": 0,

            "username": username or "",

            "referrals": 0,

            "referred_by": None,

            "reward_claimed": False

        }

    user = data["users"][user_id]

    user.setdefault(
        "points",
        0
    )

    user.setdefault(
        "username",
        ""
    )

    user.setdefault(
        "referrals",
        0
    )

    user.setdefault(
        "referred_by",
        None
    )

    user.setdefault(
        "reward_claimed",
        False
    )

    if username is not None:

        user["username"] = username

    save_data()


# =========================
# تعديل الرسالة بأمان
# =========================

async def safe_edit(
    query,
    text,
    reply_markup=None
):

    try:

        await query.edit_message_text(

            text=text,

            reply_markup=reply_markup
        )

    except BadRequest as e:

        error_text = str(e).lower()

        if "message is not modified" in error_text:

            return

        try:

            if query.message:

                await query.message.reply_text(

                    text=text,

                    reply_markup=reply_markup
                )

        except Exception:
            pass

    except Exception as e:

        print(
            "خطأ في تعديل الرسالة:",
            e
        )


# =========================
# التحقق من الاشتراك
# =========================

async def check_subscription(
    user_id,
    context
):

    for channel in [
        CHANNEL_1,
        CHANNEL_2
    ]:

        try:

            member = await context.bot.get_chat_member(

                chat_id=channel,

                user_id=user_id
            )

            if member.status not in [
                "member",
                "administrator",
                "creator"
            ]:

                return False

        except TelegramError as e:

            print(
                "خطأ التحقق من القناة:",
                e
            )

            return False

    return True


# =========================
# لوحة المستخدم
# =========================

def main_keyboard(user_id):

    buttons = [

        [
            InlineKeyboardButton(
                "📱 كل ما يخص TikTok",
                callback_data="lessons"
            )
        ],

        [
            InlineKeyboardButton(
                "🛒 السلع",
                callback_data="products"
            )
        ],

        [
            InlineKeyboardButton(
                "🛠️ الأدوات",
                callback_data="tools"
            )
        ],

        [
            InlineKeyboardButton(
                "⭐ النقاط",
                callback_data="points"
            )
        ],

        [
            InlineKeyboardButton(
                "🎁 احصل على 10 نقاط",
                callback_data="referral"
            )
        ],

        [
            InlineKeyboardButton(
                "👤 حسابي",
                callback_data="account"
            )
        ]
    ]

    if user_id == ADMIN_ID:

        buttons.extend([

            [
                InlineKeyboardButton(
                    "➕ إضافة محتوى",
                    callback_data="add_lesson"
                )
            ],

            [
                InlineKeyboardButton(
                    "🗑️ حذف محتوى",
                    callback_data="delete_lesson"
                )
            ],

            [
                InlineKeyboardButton(
                    "⭐ إضافة نقاط",
                    callback_data="add_points"
                )
            ]

        ])

    return InlineKeyboardMarkup(buttons)


# =========================
# لوحة الاشتراك
# =========================

def subscription_keyboard():

    return InlineKeyboardMarkup([

        [
            InlineKeyboardButton(
                "📢 القناة الأولى",
                url="https://t.me/dkdkkfss"
            )
        ],

        [
            InlineKeyboardButton(
                "📢 القناة الثانية",
                url="https://t.me/ppxaq"
            )
        ],

        [
            InlineKeyboardButton(
                "✅ تحقق من الاشتراك",
                callback_data="check_subscription"
            )
        ]

    ])


# =========================
# رابط الإحالة
# =========================

def get_referral_link(user_id):

    return (
        f"https://t.me/{BOT_USERNAME}"
        f"?start=ref_{user_id}"
    )


# =========================
# معالجة الإحالة
# =========================

async def process_referral(
    user_id,
    context
):

    args = context.args

    if not args:
        return

    referral_code = args[0]

    if not referral_code.startswith("ref_"):
        return

    inviter_id = referral_code[4:]

    if not inviter_id.isdigit():
        return

    inviter_id = str(inviter_id)
    user_id = str(user_id)

    if inviter_id == user_id:
        return

    if inviter_id not in data["users"]:
        return

    current_user = data["users"].get(
        user_id
    )

    if current_user is None:
        return

    # لا يمكن احتساب المستخدم لأكثر من شخص
    if current_user.get(
        "referred_by"
    ) is not None:

        return

    current_user["referred_by"] = inviter_id

    inviter = data["users"][inviter_id]

    inviter.setdefault(
        "referrals",
        0
    )

    inviter.setdefault(
        "reward_claimed",
        False
    )

    inviter.setdefault(
        "points",
        0
    )

    inviter["referrals"] += 1

    referrals = inviter["referrals"]

    # =========================
    # الوصول إلى 10 إحالات
    # =========================

    if (
        referrals >= REFERRALS_NEEDED
        and not inviter.get(
            "reward_claimed",
            False
        )
    ):

        inviter["points"] += REFERRAL_REWARD

        inviter["reward_claimed"] = True

        try:

            await context.bot.send_message(

                chat_id=int(inviter_id),

                text=(

                    "🎉 مبروك!\n\n"

                    "✅ أكملت 10 إحالات بنجاح.\n"

                    "⭐ تمت إضافة 10 نقاط إلى رصيدك."

                )
            )

        except TelegramError:
            pass

    else:

        try:

            remaining = max(
                0,
                REFERRALS_NEEDED - referrals
            )

            await context.bot.send_message(

                chat_id=int(inviter_id),

                text=(

                    "👥 تمت إضافة إحالة جديدة!\n\n"

                    f"✅ إحالاتك: "
                    f"{referrals}/{REFERRALS_NEEDED}\n"

                    f"👤 المتبقي: {remaining}\n\n"

                    "🎁 عند وصولك إلى 10 إحالات "
                    "ستحصل على 10 نقاط."

                )
            )

        except TelegramError:
            pass

    save_data()


# =========================
# أمر البداية
# =========================

async def start(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    user = update.effective_user

    if not user or not update.message:
        return

    user_id = user.id

    username = (
        f"@{user.username}"
        if user.username
        else ""
    )

    ensure_user(
        user_id,
        username
    )

    await process_referral(
        user_id,
        context
    )

    subscribed = await check_subscription(
        user_id,
        context
    )

    if not subscribed:

        await update.message.reply_text(

            "🔒 يجب الاشتراك في القناتين أولًا.\n\n"

            "اشترك بالقناتين ثم اضغط:\n"

            "✅ تحقق من الاشتراك.",

            reply_markup=subscription_keyboard()
        )

        return

    await update.message.reply_text(

        "👋 أهلاً بك في بوت TikTok!\n\n"

        "📱 هنا تجد كل ما يخص TikTok.\n"

        "اختر من القائمة:",

        reply_markup=main_keyboard(
            user_id
        )
    )


# =========================
# عرض السلع
# =========================

async def show_products(query):

    keyboard = []

    for index, product in enumerate(
        PRODUCTS
    ):

        title = product.get(
            "title",
            ""
        ).strip()

        if not title:

            title = f"سلعة {index + 1}"

        keyboard.append([

            InlineKeyboardButton(

                f"🛒 {title}",

                callback_data=f"product_{index}"
            )

        ])

    keyboard.append([

        InlineKeyboardButton(
            "⬅️ رجوع",
            callback_data="home"
        )

    ])

    await safe_edit(

        query,

        "🛒 السلع\n\n"

        "اختر السلعة التي تريد عرض تفاصيلها:",

        InlineKeyboardMarkup(
            keyboard
        )
    )


# =========================
# الأزرار
# =========================

async def buttons(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    query = update.callback_query

    if not query:
        return

    try:

        await query.answer()

    except Exception:
        pass

    user = query.from_user

    if not user:
        return

    user_id = user.id

    username = (
        f"@{user.username}"
        if user.username
        else ""
    )

    ensure_user(
        user_id,
        username
    )

    # =========================
    # التحقق من الاشتراك
    # =========================

    if query.data == "check_subscription":

        subscribed = await check_subscription(
            user_id,
            context
        )

        if not subscribed:

            try:

                await query.answer(

                    "❌ يجب الاشتراك في القناتين أولًا.",

                    show_alert=True
                )

            except Exception:
                pass

            return

        await safe_edit(

            query,

            "✅ تم التحقق من اشتراكك.\n\n"

            "👋 أهلاً بك في بوت TikTok!",

            main_keyboard(
                user_id
            )
        )

        return

    # =========================
    # السلع
    # =========================

    if query.data == "products":

        await show_products(query)

        return

    # =========================
    # تفاصيل السلعة
    # =========================

    if query.data.startswith(
        "product_"
    ):

        try:

            index = int(
                query.data.split(
                    "_",
                    1
                )[1]
            )

        except (
            ValueError,
            IndexError
        ):

            try:

                await query.answer(
                    "❌ حدث خطأ.",
                    show_alert=True
                )

            except Exception:
                pass

            return

        if (
            index < 0
            or index >= len(PRODUCTS)
        ):

            try:

                await query.answer(

                    "❌ السلعة غير موجودة.",

                    show_alert=True
                )

            except Exception:
                pass

            return

        product = PRODUCTS[index]

        title = product.get(
            "title",
            ""
        ).strip()

        description = product.get(
            "description",
            ""
        ).strip()

        price_points = product.get(
            "price_points",
            0
        )

        price_stars = product.get(
            "price_stars",
            0
        )

        if not title:
            title = "بدون اسم"

        if not description:

            description = (
                "لا يوجد شرح مضاف حاليًا."
            )

        price_text = []

        if price_points > 0:

            price_text.append(

                f"⭐ السعر بالنقاط: "
                f"{price_points}"

            )

        if price_stars > 0:

            price_text.append(

                f"🌟 السعر بالنجوم: "
                f"{price_stars}"

            )

        if not price_text:

            price_text.append(
                "💰 لم يتم تحديد السعر."
            )

        keyboard = [

            [
                InlineKeyboardButton(

                    "⬅️ رجوع للسلع",

                    callback_data="products"
                )
            ],

            [
                InlineKeyboardButton(

                    "🏠 الرئيسية",

                    callback_data="home"
                )
            ]

        ]

        await safe_edit(

            query,

            f"🛒 {title}\n\n"

            f"📝 الشرح:\n"
            f"{description}\n\n"

            + "\n".join(price_text),

            InlineKeyboardMarkup(
                keyboard
            )
        )

        return

    # =========================
    # الإحالة
    # =========================

    if query.data == "referral":

        user_data = data["users"][
            str(user_id)
        ]

        referrals = user_data.get(
            "referrals",
            0
        )

        reward_claimed = user_data.get(
            "reward_claimed",
            False
        )

        referral_link = get_referral_link(
            user_id
        )

        remaining = max(
            0,
            REFERRALS_NEEDED - referrals
        )

        share_text = (

            "🎁 ادخل إلى البوت من هذا الرابط:\n"

            "بعد الدخول سيتم احتساب الإحالة."

        )

        share_url = (

            "https://t.me/share/url"

            f"?url={quote(referral_link)}"

            f"&text={quote(share_text)}"

        )

        if reward_claimed:

            await safe_edit(

                query,

                "🎁 حصلت على مكافأة الإحالة مسبقًا.\n\n"

                "⭐ تمت إضافة 10 نقاط إلى رصيدك.\n\n"

                f"👥 إحالاتك: "
                f"{referrals}/10",

                InlineKeyboardMarkup([

                    [
                        InlineKeyboardButton(

                            "⬅️ رجوع",

                            callback_data="home"
                        )
                    ]

                ])
            )

            return

        await safe_edit(

            query,

            "🎁 احصل على 10 نقاط!\n\n"

            "📤 أرسل رابطك إلى 10 أشخاص.\n\n"

            "👥 عندما يدخل شخص من رابطك "
            "ويبدأ البوت سيتم احتسابه تلقائيًا.\n\n"

            f"✅ الإحالات: {referrals}/10\n"

            f"👤 المتبقي: {remaining}\n\n"

            "🏆 عند إكمال 10 إحالات "
            "تحصل على 10 نقاط.\n\n"

            "🔗 رابطك الخاص:\n"

            f"{referral_link}",

            InlineKeyboardMarkup([

                [
                    InlineKeyboardButton(

                        "📤 مشاركة الرابط",

                        url=share_url
                    )
                ],

                [
                    InlineKeyboardButton(

                        "🔄 تحديث الإحالات",

                        callback_data="referral"
                    )
                ],

                [
                    InlineKeyboardButton(

                        "⬅️ رجوع",

                        callback_data="home"
                    )
                ]

            ])
        )

        return

    # =========================
    # المحتوى
    # =========================

    if query.data == "lessons":

        if not data["lessons"]:

            await safe_edit(

                query,

                "📱 كل ما يخص TikTok\n\n"

                "لا يوجد محتوى مضاف حاليًا.",

                main_keyboard(
                    user_id
                )
            )

            return

        keyboard = []

        for index, item in enumerate(
            data["lessons"]
        ):

            item_type = item.get(
                "type",
                "text"
            )

            if item_type == "video":

                icon = "🎥"

            elif item_type == "code":

                icon = "💻"

            else:

                icon = "📝"

            keyboard.append([

                InlineKeyboardButton(

                    f"{icon} "
                    f"{item.get('title', 'بدون عنوان')}",

                    callback_data=f"lesson_{index}"
                )

            ])

        keyboard.append([

            InlineKeyboardButton(

                "⬅️ رجوع",

                callback_data="home"
            )

        ])

        await safe_edit(

            query,

            "📱 كل ما يخص TikTok\n\n"

            "⭐ فتح المحتوى يكلف نقاطًا "
            "حسب السعر المحدد للمحتوى.\n\n"

            "اختر المحتوى:",

            InlineKeyboardMarkup(
                keyboard
            )
        )

        return

    # =========================
    # فتح المحتوى
    # =========================

    if query.data.startswith(
        "lesson_"
    ):

        try:

            index = int(
                query.data.split(
                    "_",
                    1
                )[1]
            )

        except (
            ValueError,
            IndexError
        ):

            try:

                await query.answer(
                    "❌ حدث خطأ.",
                    show_alert=True
                )

            except Exception:
                pass

            return

        if (
            index < 0
            or index >= len(data["lessons"])
        ):

            try:

                await query.answer(

                    "❌ المحتوى غير موجود.",

                    show_alert=True
                )

            except Exception:
                pass

            return

        user_data = data["users"][
            str(user_id)
        ]

        points = user_data.get(
            "points",
            0
        )

        item = data["lessons"][index]

        price = item.get(
            "price",
            2
        )

        try:

            price = int(price)

        except (
            ValueError,
            TypeError
        ):

            price = 2

        if price < 0:
            price = 2

        title = item.get(
            "title",
            "بدون عنوان"
        )

        description = item.get(
            "description",
            ""
        )

        # =========================
        # عرض الشرح أولًا
        # =========================

        item_type = item.get(
            "type",
            "text"
        )

        if item_type == "video":

            icon = "🎥"

        elif item_type == "code":

            icon = "💻"

        else:

            icon = "📝"

        keyboard = [

            [
                InlineKeyboardButton(

                    f"🔓 فتح المحتوى - {price} نقطة",

                    callback_data=f"open_{index}"
                )
            ],

            [
                InlineKeyboardButton(

                    "⬅️ رجوع",

                    callback_data="lessons"
                )
            ]

        ]

        await safe_edit(

            query,

            f"{icon} {title}\n\n"

            f"📝 الشرح:\n"
            f"{description or 'لا يوجد شرح.'}\n\n"

            f"⭐ السعر: {price} نقطة\n\n"

            "اضغط فتح المحتوى للحصول عليه.",

            InlineKeyboardMarkup(
                keyboard
            )
        )

        return

    # =========================
    # فتح المحتوى بعد الشرح
    # =========================

    if query.data.startswith(
        "open_"
    ):

        try:

            index = int(
                query.data.split(
                    "_",
                    1
                )[1]
            )

        except (
            ValueError,
            IndexError
        ):

            return

        if (
            index < 0
            or index >= len(data["lessons"])
        ):

            return

        user_data = data["users"][
            str(user_id)
        ]

        points = user_data.get(
            "points",
            0
        )

        item = data["lessons"][index]

        price = item.get(
            "price",
            2
        )

        try:

            price = int(price)

        except (
            ValueError,
            TypeError
        ):

            price = 2

        if price < 0:
            price = 2

        if points < price:

            try:

                await query.answer(

                    f"❌ ليس لديك نقاط كافية.\n\n"
                    f"⭐ رصيدك: {points}\n"
                    f"⭐ المطلوب: {price}\n\n"
                    "🎁 استخدم نظام الإحالة "
                    "للحصول على نقاط.",

                    show_alert=True
                )

            except Exception:
                pass

            return

        item_type = item.get(
            "type",
            "text"
        )

        title = item.get(
            "title",
            "بدون عنوان"
        )

        # =========================
        # فيديو
        # =========================

        if item_type == "video":

            try:

                await query.message.reply_video(

                    video=item["file_id"],

                    caption=(

                        f"🎥 {title}\n\n"

                        f"⭐ تم خصم {price} نقطة."

                    )
                )

                user_data["points"] -= price

                save_data()

                await safe_edit(

                    query,

                    "✅ تم فتح الفيديو وإرساله لك.\n\n"

                    f"⭐ تم خصم {price} نقطة.",

                    main_keyboard(
                        user_id
                    )
                )

            except TelegramError as e:

                print(
                    "Video error:",
                    e
                )

                try:

                    await query.answer(

                        "❌ تعذر إرسال الفيديو.",

                        show_alert=True
                    )

                except Exception:
                    pass

            return

        # =========================
        # ملف
        # =========================

        if item_type == "code":

            try:

                await query.message.reply_document(

                    document=item["file_id"],

                    caption=(

                        f"💻 {title}\n\n"

                        f"⭐ تم خصم {price} نقطة."

                    )
                )

                user_data["points"] -= price

                save_data()

                await safe_edit(

                    query,

                    "✅ تم إرسال الملف.\n\n"

                    f"⭐ تم خصم {price} نقطة.",

                    main_keyboard(
                        user_id
                    )
                )

            except TelegramError as e:

                print(
                    "File error:",
                    e
                )

                try:

                    await query.answer(

                        "❌ تعذر إرسال الملف.",

                        show_alert=True
                    )

                except Exception:
                    pass

            return

        # =========================
        # نص
        # =========================

        text = item.get(
            "text",
            ""
        )

        user_data["points"] -= price

        save_data()

        await safe_edit(

            query,

            f"📝 {title}\n\n"

            f"{text}\n\n"

            f"⭐ تم خصم {price} نقطة.",

            main_keyboard(
                user_id
            )
        )

        return

    # =========================
    # النقاط
    # =========================

    if query.data == "points":

        user_data = data["users"][
            str(user_id)
        ]

        points = user_data.get(
            "points",
            0
        )

        referrals = user_data.get(
            "referrals",
            0
        )

        await safe_edit(

            query,

            f"⭐ نقاطك الحالية: {points}\n\n"

            f"👥 إحالاتك: "
            f"{referrals}/10\n\n"

            "🎁 أحِل 10 أشخاص لتحصل على 10 نقاط.",

            main_keyboard(
                user_id
            )
        )

        return

    # =========================
    # الحساب
    # =========================

    if query.data == "account":

        user_data = data["users"][
            str(user_id)
        ]

        points = user_data.get(
            "points",
            0
        )

        referrals = user_data.get(
            "referrals",
            0
        )

        await safe_edit(

            query,

            "👤 حسابي\n\n"

            f"🆔 الآيدي: {user_id}\n"

            f"👤 المستخدم: "
            f"{username or 'لا يوجد'}\n"

            f"⭐ النقاط: {points}\n"

            f"👥 الإحالات: "
            f"{referrals}/10\n\n"

            f"👑 مالك البوت: "
            f"{OWNER_USERNAME}",

            main_keyboard(
                user_id
            )
        )

        return

    # =========================
    # الأدوات
    # =========================

    if query.data == "tools":

        await safe_edit(

            query,

            "🛠️ الأدوات\n\n"

            "لا توجد أدوات مضافة حاليًا.",

            main_keyboard(
                user_id
            )
        )

        return

    # =========================
    # الرئيسية
    # =========================

    if query.data == "home":

        await safe_edit(

            query,

            "👋 أهلاً بك في بوت TikTok!\n\n"

            "📱 اختر من القائمة:",

            main_keyboard(
                user_id
            )
        )

        return

    # =========================
    # إضافة محتوى
    # =========================

    if query.data == "add_lesson":

        if user_id != ADMIN_ID:
            return

        context.user_data.clear()

        context.user_data[
            "adding_content"
        ] = True

        await safe_edit(

            query,

            "➕ إضافة محتوى TikTok\n\n"

            "اختر نوع المحتوى:",

            InlineKeyboardMarkup([

                [
                    InlineKeyboardButton(
                        "📝 نص",
                        callback_data="add_type_text"
                    )
                ],

                [
                    InlineKeyboardButton(
                        "🎥 فيديو",
                        callback_data="add_type_video"
                    )
                ],

                [
                    InlineKeyboardButton(
                        "💻 ملف",
                        callback_data="add_type_code"
                    )
                ],

                [
                    InlineKeyboardButton(
                        "⬅️ رجوع",
                        callback_data="home"
                    )
                ]

            ])
        )

        return

    # =========================
    # نوع النص
    # =========================

    if query.data == "add_type_text":

        if user_id != ADMIN_ID:
            return

        context.user_data.clear()

        context.user_data[
            "adding_content"
        ] = True

        context.user_data[
            "content_type"
        ] = "text"

        context.user_data[
            "waiting_title"
        ] = True

        await safe_edit(

            query,

            "📝 نوع المحتوى: نص\n\n"

            "أرسل عنوان المحتوى الآن:"
        )

        return

    # =========================
    # نوع الفيديو
    # =========================

    if query.data == "add_type_video":

        if user_id != ADMIN_ID:
            return

        context.user_data.clear()

        context.user_data[
            "adding_content"
        ] = True

        context.user_data[
            "content_type"
        ] = "video"

        context.user_data[
            "waiting_title"
        ] = True

        await safe_edit(

            query,

            "🎥 نوع المحتوى: فيديو\n\n"

            "أرسل عنوان الفيديو الآن:"
        )

        return

    # =========================
    # نوع الملف
    # =========================

    if query.data == "add_type_code":

        if user_id != ADMIN_ID:
            return

        context.user_data.clear()

        context.user_data[
            "adding_content"
        ] = True

        context.user_data[
            "content_type"
        ] = "code"

        context.user_data[
            "waiting_title"
        ] = True

        await safe_edit(

            query,

            "💻 نوع المحتوى: ملف\n\n"

            "أرسل عنوان المحتوى الآن:"
        )

        return

    # =========================
    # حذف المحتوى
    # =========================

    if query.data == "delete_lesson":

        if user_id != ADMIN_ID:
            return

        if not data["lessons"]:

            try:

                await query.answer(

                    "❌ لا يوجد محتوى.",

                    show_alert=True
                )

            except Exception:
                pass

            return

        keyboard = []

        for index, item in enumerate(
            data["lessons"]
        ):

            keyboard.append([

                InlineKeyboardButton(

                    f"🗑️ "
                    f"{item.get('title', 'بدون عنوان')}",

                    callback_data=f"remove_{index}"
                )

            ])

        keyboard.append([

            InlineKeyboardButton(

                "⬅️ رجوع",

                callback_data="home"
            )

        ])

        await safe_edit(

            query,

            "🗑️ اختر المحتوى الذي تريد حذفه:",

            InlineKeyboardMarkup(
                keyboard
            )
        )

        return

    # =========================
    # حذف فعلي
    # =========================

    if query.data.startswith(
        "remove_"
    ):

        if user_id != ADMIN_ID:
            return

        try:

            index = int(
                query.data.split(
                    "_",
                    1
                )[1]
            )

        except (
            ValueError,
            IndexError
        ):

            return

        if (
            0 <= index
            < len(data["lessons"])
        ):

            deleted = data[
                "lessons"
            ].pop(index)

            save_data()

            await safe_edit(

                query,

                "✅ تم حذف المحتوى:\n\n"

                f"{deleted.get('title', 'بدون عنوان')}",

                main_keyboard(
                    user_id
                )
            )

        return

    # =========================
    # إضافة نقاط
    # =========================

    if query.data == "add_points":

        if user_id != ADMIN_ID:
            return

        context.user_data.clear()

        context.user_data[
            "adding_points"
        ] = True

        await safe_edit(

            query,

            "⭐ إضافة نقاط\n\n"

            "أرسل آيدي المستخدم وعدد النقاط.\n\n"

            "مثال:\n"

            "123456789 10"
        )

        return


# =========================
# رسائل المشرف
# =========================

async def admin_messages(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    if not update.effective_user:
        return

    user_id = update.effective_user.id

    if user_id != ADMIN_ID:
        return

    message = update.message

    if not message:
        return

    # =========================
    # إضافة محتوى
    # =========================

    if context.user_data.get(
        "adding_content"
    ):

        content_type = context.user_data.get(
            "content_type"
        )

        # =========================
        # العنوان
        # =========================

        if context.user_data.get(
            "waiting_title"
        ):

            if not message.text:

                await message.reply_text(
                    "❌ أرسل العنوان كنص."
                )

                return

            title = message.text.strip()

            if not title:

                await message.reply_text(
                    "❌ العنوان لا يمكن أن يكون فارغًا."
                )

                return

            context.user_data[
                "title"
            ] = title

            context.user_data[
                "waiting_title"
            ] = False

            # الآن نطلب الشرح
            context.user_data[
                "waiting_description"
            ] = True

            await message.reply_text(

                "✅ تم حفظ العنوان.\n\n"

                "📝 الآن أرسل شرح هذا المحتوى.\n\n"

                "مثال:\n"

                "هذا الفيديو يشرح خطوات..."
            )

            return

        # =========================
        # الشرح
        # =========================

        if context.user_data.get(
            "waiting_description"
        ):

            if not message.text:

                await message.reply_text(

                    "❌ أرسل الشرح كنص."
                )

                return

            description = message.text.strip()

            if not description:

                await message.reply_text(

                    "❌ الشرح لا يمكن أن يكون فارغًا."
                )

                return

            context.user_data[
                "description"
            ] = description

            context.user_data[
                "waiting_description"
            ] = False

            # =====================
            # نص
            # =====================

            if content_type == "text":

                context.user_data[
                    "waiting_text"
                ] = True

                await message.reply_text(

                    "✅ تم حفظ الشرح.\n\n"

                    "📝 الآن أرسل النص الكامل:"
                )

                return

            # =====================
            # فيديو
            # =====================

            if content_type == "video":

                context.user_data[
                    "waiting_video"
                ] = True

                await message.reply_text(

                    "✅ تم حفظ الشرح.\n\n"

                    "🎥 الآن أرسل الفيديو:"
                )

                return

            # =====================
            # ملف
            # =====================

            if content_type == "code":

                context.user_data[
                    "waiting_code"
                ] = True

                await message.reply_text(

                    "✅ تم حفظ الشرح.\n\n"

                    "💻 الآن أرسل الملف:"
                )

                return

        # =========================
        # النص
        # =========================

        if context.user_data.get(
            "waiting_text"
        ):

            if not message.text:

                await message.reply_text(

                    "❌ أرسل النص فقط."
                )

                return

            title = context.user_data[
                "title"
            ]

            description = context.user_data[
                "description"
            ]

            text = message.text.strip()

            data["lessons"].append({

                "title": title,

                "description": description,

                "type": "text",

                "text": text,

                "price": 2

            })

            save_data()

            context.user_data.clear()

            await message.reply_text(

                "✅ تم إضافة المحتوى بنجاح.\n\n"

                f"📝 العنوان: {title}\n"

                f"📖 الشرح: {description}\n"

                "⭐ السعر: نقطتان",

                reply_markup=main_keyboard(
                    user_id
                )
            )

            return

        # =========================
        # الفيديو
        # =========================

        if context.user_data.get(
            "waiting_video"
        ):

            if not message.video:

                await message.reply_text(

                    "❌ أرسل فيديو فقط."
                )

                return

            title = context.user_data[
                "title"
            ]

            description = context.user_data[
                "description"
            ]

            data["lessons"].append({

                "title": title,

                "description": description,

                "type": "video",

                "file_id": (
                    message.video.file_id
                ),

                "price": 2

            })

            save_data()

            context.user_data.clear()

            await message.reply_text(

                "✅ تم حفظ الفيديو بنجاح.\n\n"

                f"🎥 العنوان: {title}\n"

                f"📖 الشرح: {description}\n"

                "⭐ السعر: نقطتان",

                reply_markup=main_keyboard(
                    user_id
                )
            )

            return

        # =========================
        # الملف
        # =========================

        if context.user_data.get(
            "waiting_code"
        ):

            if not message.document:

                await message.reply_text(

                    "❌ أرسل الملف كملف."
                )

                return

            title = context.user_data[
                "title"
            ]

            description = context.user_data[
                "description"
            ]

            data["lessons"].append({

                "title": title,

                "description": description,

                "type": "code",

                "file_id": (
                    message.document.file_id
                ),

                "price": 2

            })

            save_data()

            context.user_data.clear()

            await message.reply_text(

                "✅ تم حفظ الملف بنجاح.\n\n"

                f"💻 العنوان: {title}\n"

                f"📖 الشرح: {description}\n"

                "⭐ السعر: نقطتان",

                reply_markup=main_keyboard(
                    user_id
                )
            )

            return

        return

    # =========================
    # إضافة نقاط
    # =========================

    if context.user_data.get(
        "adding_points"
    ):

        if not message.text:

            await message.reply_text(

                "❌ أرسل الآيدي وعدد النقاط كنص."
            )

            return

        try:

            parts = message.text.split()

            if len(parts) != 2:

                raise ValueError

            target_id = parts[0]

            amount = int(
                parts[1]
            )

            if not target_id.isdigit():

                raise ValueError

            if amount <= 0:

                await message.reply_text(

                    "❌ عدد النقاط يجب أن يكون أكبر من صفر."
                )

                return

            if target_id not in data["users"]:

                data["users"][
                    target_id
                ] = {

                    "points": 0,

                    "username": "",

                    "referrals": 0,

                    "referred_by": None,

                    "reward_claimed": False

                }

            data["users"][
                target_id
            ].setdefault(
                "points",
                0
            )

            data["users"][
                target_id
            ]["points"] += amount

            save_data()

            context.user_data.clear()

            await message.reply_text(

                f"✅ تمت إضافة {amount} نقطة للمستخدم.\n"

                f"🆔 الآيدي: {target_id}",

                reply_markup=main_keyboard(
                    user_id
                )
            )

        except Exception:

            await message.reply_text(

                "❌ الصيغة غير صحيحة.\n\n"

                "استخدم:\n"

                "123456789 10"
            )

        return


# =========================
# أمر الإدارة
# =========================

async def admin(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    if not update.effective_user:
        return

    if update.effective_user.id != ADMIN_ID:

        await update.message.reply_text(

            "❌ ليس لديك صلاحية."
        )

        return

    await update.message.reply_text(

        "🔐 لوحة الإدارة:",

        reply_markup=main_keyboard(
            ADMIN_ID
        )
    )


# =========================
# أمر الآيدي
# =========================

async def my_id(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    if not update.effective_user:
        return

    await update.message.reply_text(

        "🆔 رقم حسابك:\n"

        f"{update.effective_user.id}"
    )


# =========================
# تشغيل البوت
# =========================

def main():

    if (
        not TOKEN
        or TOKEN == "ضع_توكن_البوت_الجديد_هنا"
    ):

        print(
            "❌ ضع توكن البوت الجديد في TOKEN أولًا."
        )

        return

    application = (

        Application.builder()

        .token(TOKEN)

        .build()
    )

    application.add_handler(

        CommandHandler(
            "start",
            start
        )
    )

    application.add_handler(

        CommandHandler(
            "admin",
            admin
        )
    )

    application.add_handler(

        CommandHandler(
            "id",
            my_id
        )
    )

    application.add_handler(

        CallbackQueryHandler(
            buttons
        )
    )

    application.add_handler(

        MessageHandler(

            filters.ALL & ~filters.COMMAND,

            admin_messages
        )
    )

    print(
        "✅ تم تشغيل البوت بنجاح."
    )

    application.run_polling()


# =========================
# بدء التشغيل
# =========================

if __name__ == "__main__":

    main()