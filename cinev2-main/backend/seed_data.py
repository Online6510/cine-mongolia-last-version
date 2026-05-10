"""Seed real public-domain / open-movie content into MongoDB."""
import re

# Convert original PWA data into our backend schema.
# Duration parser: "14м 48с" -> 14, "1ц 36м" -> 96
def parse_duration(s: str) -> int:
    if not s: return 0
    h = re.search(r"(\d+)\s*ц", s)
    m = re.search(r"(\d+)\s*м", s)
    total = 0
    if h: total += int(h.group(1)) * 60
    if m: total += int(m.group(1))
    return total or 0

GENRE_MN = {
    "open-movie": ["Open Movie"],
    "sci-fi": ["Sci-Fi", "Шинжлэх ухаан"],
    "fantasy": ["Уран зөгнөлт"],
    "horror": ["Аймшгийн"],
    "action": ["Адал явдалт"],
    "comedy": ["Инээдмийн"],
    "romance": ["Романтик"],
    "animation": ["Хүүхэлдэйн"],
    "classic": ["Сонгодог"],
}

SEED_MOVIES = [
    {
        "title": "Sintel", "title_mn": "Синтел",
        "description": "Синтел нэртэй охин найз болсон бяцхан луугаа хайхаар аюултай аялалд гарна. Найз нөхөрлөл, алдагдал, цаг хугацааны тухай 3D fantasy богино кино.",
        "img": "https://i.ytimg.com/vi/eRsGyueVLvQ/maxresdefault.jpg",
        "wide": "https://i.ytimg.com/vi/eRsGyueVLvQ/maxresdefault.jpg",
        "embed": "https://www.youtube.com/embed/eRsGyueVLvQ", "year": 2010, "dur": "14м 48с",
        "rating": 8.6, "genres": ["Уран зөгнөлт", "Хүүхэлдэйн"], "country": "Нидерланд", "lang": "Англи",
    },
    {
        "title": "Big Buck Bunny", "title_mn": "Том Бак Туулай",
        "description": "Том зүрхтэй аварга туулай ойд амьдардаг жижиг амьтдын дээрэлхэлтэй нүүр тулж, хөгжилтэй байдлаар хариу барина. Өнгөлөг 3D comedy animation.",
        "img": "https://i.ytimg.com/vi/aqz-KE-bpKQ/maxresdefault.jpg",
        "wide": "https://i.ytimg.com/vi/aqz-KE-bpKQ/maxresdefault.jpg",
        "embed": "https://www.youtube.com/embed/aqz-KE-bpKQ", "year": 2008, "dur": "10м",
        "rating": 8.2, "genres": ["Хүүхэлдэйн", "Инээдмийн"], "country": "Нидерланд", "lang": "Англи",
    },
    {
        "title": "Elephants Dream", "title_mn": "Зааны зүүд",
        "description": "Проог, Эмо хоёр аварга машин мэт сюрреал ертөнцөөр аялна. Blender open movie төслийн эхэн үеийн experimental sci-fi animation.",
        "img": "https://archive.org/services/img/ElephantsDream",
        "wide": "https://archive.org/services/img/ElephantsDream",
        "embed": "https://archive.org/embed/ElephantsDream", "year": 2006, "dur": "10м 53с",
        "rating": 7.5, "genres": ["Шинжлэх ухаан", "Хүүхэлдэйн"], "country": "Нидерланд", "lang": "Англи",
    },
    {
        "title": "Tears of Steel", "title_mn": "Гангийн нулимс",
        "description": "Амстердамын ирээдүйн орчинд хоёр хүний уулзалт хүн төрөлхтнийг хиймэл оюунт дайснаас аврах оролдлоготой холбогдоно. Live action ба CGI VFX хосолсон кино.",
        "img": "https://i.ytimg.com/vi/R6MlUcmOul8/maxresdefault.jpg",
        "wide": "https://i.ytimg.com/vi/R6MlUcmOul8/maxresdefault.jpg",
        "embed": "https://www.youtube.com/embed/R6MlUcmOul8", "year": 2012, "dur": "12м 14с",
        "rating": 8.1, "genres": ["Шинжлэх ухаан", "Адал явдалт"], "country": "Нидерланд", "lang": "Англи",
    },
    {
        "title": "Spring", "title_mn": "Хавар",
        "description": "Залуу хоньчин охин, түүний нохой хоёр улирлын өөрчлөлтийг авчрахын тулд эртний байгалийн сүнслэг хүчнүүдтэй учирна. Маш үзэсгэлэнтэй fantasy open movie.",
        "img": "https://i.ytimg.com/vi/WhWc3b3KhnY/maxresdefault.jpg",
        "wide": "https://i.ytimg.com/vi/WhWc3b3KhnY/maxresdefault.jpg",
        "embed": "https://www.youtube.com/embed/WhWc3b3KhnY", "year": 2019, "dur": "7м 44с",
        "rating": 8.4, "genres": ["Уран зөгнөлт", "Хүүхэлдэйн"], "country": "Нидерланд", "lang": "Чимээгүй",
    },
    {
        "title": "Sprite Fright", "title_mn": "Сүнсний түгшүүр",
        "description": "Ойд аялж яваа залуус байгальд хайнга хандсанаас болж жижиг сүнслэг амьтадтай таарна. 1980-аад оны horror-comedy өнгө аястай stylized 3D animation.",
        "img": "https://i.ytimg.com/vi/_cMxraX_5RE/maxresdefault.jpg",
        "wide": "https://i.ytimg.com/vi/_cMxraX_5RE/maxresdefault.jpg",
        "embed": "https://www.youtube.com/embed/_cMxraX_5RE", "year": 2021, "dur": "10м 30с",
        "rating": 8.0, "genres": ["Аймшгийн", "Инээдмийн"], "country": "Нидерланд", "lang": "Англи",
    },
    {
        "title": "CHARGE", "title_mn": "Цэнэг",
        "description": "Исланд маягийн байгалийн орчинд өрнөх богино cinematic open movie. Photoreal lighting, PBR texture, action mood-оороо орчин үеийн дүрслэлтэй.",
        "img": "https://i.ytimg.com/vi/UXqq0ZvbOnk/maxresdefault.jpg",
        "wide": "https://i.ytimg.com/vi/UXqq0ZvbOnk/maxresdefault.jpg",
        "embed": "https://www.youtube.com/embed/UXqq0ZvbOnk", "year": 2022, "dur": "4м 23с",
        "rating": 8.5, "genres": ["Адал явдалт", "Хүүхэлдэйн"], "country": "Нидерланд", "lang": "Чимээгүй",
    },
    {
        "title": "WING IT!", "title_mn": "Хий л дээ!",
        "description": "Дүрэмч, нямбай инженер муурын зохион бүтээсэн сансрын төхөөрөмж рүү адал явдалд дуртай нохой гэнэт орж ирснээр хөгжилтэй үйл явдал эхэлнэ.",
        "img": "https://i.ytimg.com/vi/u9lj-c29dxI/maxresdefault.jpg",
        "wide": "https://i.ytimg.com/vi/u9lj-c29dxI/maxresdefault.jpg",
        "embed": "https://www.youtube.com/embed/u9lj-c29dxI", "year": 2023, "dur": "3м 58с",
        "rating": 8.2, "genres": ["Инээдмийн", "Хүүхэлдэйн"], "country": "Нидерланд", "lang": "Англи",
    },
    {
        "title": "Coffee Run", "title_mn": "Кофены гүйлт",
        "description": "Кофе авах энгийн алхалт залуу бүсгүйн дурсамж, хайр дурлалын мэдрэмжтэй холбогдон өнгөлөг animation хэлбэрээр өрнөнө.",
        "img": "https://i.ytimg.com/vi/PVGeM40dABA/maxresdefault.jpg",
        "wide": "https://i.ytimg.com/vi/PVGeM40dABA/maxresdefault.jpg",
        "embed": "https://www.youtube.com/embed/PVGeM40dABA", "year": 2020, "dur": "3м 05с",
        "rating": 7.9, "genres": ["Романтик", "Хүүхэлдэйн"], "country": "Нидерланд", "lang": "Англи",
    },
    {
        "title": "HERO", "title_mn": "Баатар",
        "description": "Blender-ийн Grease Pencil технологийг харуулах зорилготой comic-style богино кино. 2D зураас ба 3D орчныг нэгтгэсэн өвөрмөц дүрслэлтэй.",
        "img": "https://i.ytimg.com/vi/pKmSdY56VtY/maxresdefault.jpg",
        "wide": "https://i.ytimg.com/vi/pKmSdY56VtY/maxresdefault.jpg",
        "embed": "https://www.youtube.com/embed/pKmSdY56VtY", "year": 2018, "dur": "4м",
        "rating": 7.8, "genres": ["Хүүхэлдэйн"], "country": "Нидерланд", "lang": "Чимээгүй",
    },
    {
        "title": "Agent 327: Operation Barbershop", "title_mn": "Агент 327",
        "description": "Нууц агент 327 энгийн үсчний газар мэт харагдах газарт орж ирээд гэнэтийн мөргөлдөөнтэй тулгарна. Богино, хурдтай, action-comedy teaser.",
        "img": "https://i.ytimg.com/vi/Y-rmzh0PI3c/maxresdefault.jpg",
        "wide": "https://i.ytimg.com/vi/Y-rmzh0PI3c/maxresdefault.jpg",
        "embed": "https://www.youtube.com/embed/Y-rmzh0PI3c", "year": 2017, "dur": "3м 52с",
        "rating": 8.1, "genres": ["Адал явдалт", "Инээдмийн"], "country": "Нидерланд", "lang": "Англи",
    },
    {
        "title": "The Daily Dweebs", "title_mn": "The Daily Dweebs",
        "description": "1950-аад оны suburbia өнгө аястай pilot episode. Dixey нэртэй тэжээвэр амьтны өдөр тутмын сахилгагүй, хөгжилтэй явдлыг харуулна.",
        "img": "https://i.ytimg.com/vi/RJnKaAtBPhA/maxresdefault.jpg",
        "wide": "https://i.ytimg.com/vi/RJnKaAtBPhA/maxresdefault.jpg",
        "embed": "https://www.youtube.com/embed/RJnKaAtBPhA", "year": 2017, "dur": "3м 15с",
        "rating": 7.6, "genres": ["Инээдмийн", "Хүүхэлдэйн"], "country": "Нидерланд", "lang": "Англи",
    },
    {
        "title": "Caminandes: Llamigos", "title_mn": "Caminandes 3",
        "description": "Патагонийн өвлийн орчинд Коро нэртэй ламанд хоол олох амаргүй болно. Caminandes цувралын хөгжилтэй, богино family animation.",
        "img": "https://i.ytimg.com/vi/SkVqJ1SGeL0/maxresdefault.jpg",
        "wide": "https://i.ytimg.com/vi/SkVqJ1SGeL0/maxresdefault.jpg",
        "embed": "https://www.youtube.com/embed/SkVqJ1SGeL0", "year": 2016, "dur": "2м 30с",
        "rating": 7.7, "genres": ["Инээдмийн", "Хүүхэлдэйн"], "country": "Нидерланд", "lang": "Чимээгүй",
    },
    {
        "title": "Caminandes: Gran Dillama", "title_mn": "Caminandes 2",
        "description": "Коро лама зорьсон газраа хүрэхийн тулд саадтай замыг даван гарах гэж хөгжилтэй байдлаар оролдоно. Богино, цэвэр family comedy animation.",
        "img": "https://archive.org/services/img/Caminandes2GranDillama",
        "wide": "https://archive.org/services/img/Caminandes2GranDillama",
        "embed": "https://archive.org/embed/Caminandes2GranDillama", "year": 2013, "dur": "2м 30с",
        "rating": 7.4, "genres": ["Инээдмийн", "Хүүхэлдэйн"], "country": "Нидерланд", "lang": "Чимээгүй",
    },
    {
        "title": "Night of the Living Dead", "title_mn": "Амьд үхэгсдийн шөнө",
        "description": "Public domain ангиллын сонгодог аймшгийн кино. Алслагдсан байшинд хэсэг хүмүүс гадаад аюулаас хоргодох явцдаа айдас, үл итгэлцэлтэй нүүр тулна.",
        "img": "https://archive.org/services/img/night-of-the-living-dead-1968-english",
        "wide": "https://archive.org/services/img/night-of-the-living-dead-1968-english",
        "embed": "https://archive.org/embed/night-of-the-living-dead-1968-english", "year": 1968, "dur": "1ц 36м",
        "rating": 8.1, "genres": ["Аймшгийн", "Сонгодог"], "country": "АНУ", "lang": "Англи", "premium": True,
    },
    {
        "title": "The General", "title_mn": "Генерал",
        "description": "Buster Keaton-ийн чимээгүй инээдмийн сонгодог бүтээл. Галт тэрэг, хайр, хурдтай chase scene-үүдээрээ алдартай.",
        "img": "https://archive.org/services/img/The_General_Buster_Keaton",
        "wide": "https://archive.org/services/img/The_General_Buster_Keaton",
        "embed": "https://archive.org/embed/The_General_Buster_Keaton", "year": 1926, "dur": "1ц 18м",
        "rating": 8.2, "genres": ["Инээдмийн", "Сонгодог"], "country": "АНУ", "lang": "Чимээгүй",
    },
    {
        "title": "Nosferatu", "title_mn": "Носферату",
        "description": "Германы экспрессионист кино урлагийн сонгодог бүтээл. Count Orlok-ийн сүүдэрлэг дүрслэл, gothic уур амьсгал нь аймшгийн киноны түүхэнд нөлөө үзүүлсэн.",
        "img": "https://archive.org/services/img/nosferatu-1922_202504",
        "wide": "https://archive.org/services/img/nosferatu-1922_202504",
        "embed": "https://archive.org/embed/nosferatu-1922_202504", "year": 1922, "dur": "1ц 34м",
        "rating": 7.9, "genres": ["Аймшгийн", "Сонгодог"], "country": "Герман", "lang": "Чимээгүй", "premium": True,
    },
    {
        "title": "A Trip to the Moon", "title_mn": "Сар руу аялал",
        "description": "Georges Méliès-ийн эртний sci-fi богино кино. Сар руу аялах төсөөлөл, театрчилсан дүрслэлээрээ кино урлагийн түүхэнд алдартай.",
        "img": "https://archive.org/services/img/Levoyagedanslalune",
        "wide": "https://archive.org/services/img/Levoyagedanslalune",
        "embed": "https://archive.org/embed/Levoyagedanslalune", "year": 1902, "dur": "13м",
        "rating": 8.1, "genres": ["Шинжлэх ухаан", "Сонгодог"], "country": "Франц", "lang": "Чимээгүй",
    },
]


def to_movie_doc(m: dict, *, featured: bool = False) -> dict:
    """Map seed dict to backend Movie schema."""
    return {
        "title": m["title"],
        "title_mn": m.get("title_mn") or m["title"],
        "description": m.get("description", ""),
        "poster_url": m["img"],
        "backdrop_url": m.get("wide") or m["img"],
        "trailer_url": m.get("trailer", m.get("embed", "")),
        "video_url": m.get("embed", ""),
        "year": m.get("year", 2020),
        "duration": parse_duration(m.get("dur", "")),
        "rating": float(m.get("rating", 0)),
        "genres": m.get("genres", []),
        "country": m.get("country", ""),
        "language": m.get("lang", ""),
        "type": "movie",
        "is_premium": bool(m.get("premium", False)),
        "featured": featured,
        "cast": m.get("cast", []),
        "director": m.get("director", ""),
        "quality": m.get("quality", "HD"),
        "audio_languages": m.get("audio", [m.get("lang", "Англи")]),
        "subtitle_languages": m.get("subs", ["Англи"]),
        "is_mongolian": bool(m.get("is_mongolian", False)),
    }
