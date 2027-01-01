# -*- coding: utf-8 -*-
# mod by mnasr...03.2026
from __future__ import absolute_import
from Plugins.Extensions.speedy_xtraEvent import compat as _sxe
import os
import re
import json
from Components.config import config
from os import remove
from os.path import isfile
from Plugins.Extensions.speedy_xtraEvent.speedy_xtraEventTranslate import translate_text

def helper_log(message):
    _sxe.log("/tmp/speedy_xtraEvent/speedy_xtraTitleHelper.log", message)


def safe_str(value):
    try:
        if value is None:
            return ""
        return str(value).strip()
    except Exception:
        return ""

# --------------------------- translated event names cache -------------------------------

TRANSLATED_EVENTS_DIR = "/etc/enigma2/speedy_xtraEvent"
TRANSLATED_EVENTS_JSON = os.path.join(TRANSLATED_EVENTS_DIR, "translated_eventnames.json")


def ensure_translated_events_dir():
    try:
        if not os.path.exists(TRANSLATED_EVENTS_DIR):
            os.makedirs(TRANSLATED_EVENTS_DIR)
    except Exception as err:
        helper_log("ensure_translated_events_dir error={}".format(str(err)))


def load_translated_event_cache():
    try:
        ensure_translated_events_dir()

        if not os.path.exists(TRANSLATED_EVENTS_JSON):
            return {}

        with open(TRANSLATED_EVENTS_JSON, "r") as f:
            data = json.load(f)

        if isinstance(data, dict):
            return data
        return {}

    except Exception as err:
        helper_log("load_translated_event_cache error={}".format(str(err)))
        return {}


def save_translated_event_cache(data):
    try:
        ensure_translated_events_dir()

        if not isinstance(data, dict):
            return

        with open(TRANSLATED_EVENTS_JSON, "w") as f:
            json.dump(data, f, indent=2, ensure_ascii=False, sort_keys=True)

    except Exception as err:
        helper_log("save_translated_event_cache error={}".format(str(err)))


def get_translate_event_target_lang():
    try:
        return safe_str(config.plugins.speedy_xtraEvent.translateEventNameLang.value) or "ar"
    except Exception:
        return "ar"


def is_translate_event_name_enabled():
    try:
        return bool(config.plugins.speedy_xtraEvent.translateEventName.value)
    except Exception:
        return False


def normalize_event_title_for_translation(title):
    try:
        title = safe_str(title)
        title = title.replace('\xc2\x86', '').replace('\xc2\x87', '')
        title = re.sub(r'\s{2,}', ' ', title).strip()
        return title
    except Exception:
        return safe_str(title)


def translate_event_name_with_google_api(title, target_lang):
    try:
        source_title = normalize_event_title_for_translation(title)
        if not source_title:
            return ""

        translated = translate_text(source_title, target_lang)
        translated = safe_str(translated)

        helper_log("translate_event_name_with_google_api source={}".format(source_title))
        helper_log("translate_event_name_with_google_api target_lang={}".format(target_lang))
        helper_log("translate_event_name_with_google_api translated={}".format(translated))

        if translated:
            return translated

        return source_title

    except Exception as err:
        helper_log("translate_event_name_with_google_api error={}".format(str(err)))
        return safe_str(title)


_translation_lock = _sxe.threading.Lock()


def get_translated_event_name(title):
    with _translation_lock:
        return _translate_title(title)


def _translate_title(title):
    """
    Translate event title for UI display using cache + speedy_xtraEventTranslate.
    Keeps original function behavior if translation is disabled or fails.
    """
    try:
        source_title = normalize_event_title_for_translation(title)
        if not source_title:
            return ""

        if not is_translate_event_name_enabled():
            return source_title

        target_lang = get_translate_event_target_lang()
        cache = load_translated_event_cache()

        if target_lang not in cache or not isinstance(cache.get(target_lang), dict):
            cache[target_lang] = {}

        cached_value = safe_str(cache[target_lang].get(source_title, ""))
        if cached_value:
            helper_log("get_translated_event_name cache hit lang={} title={}".format(target_lang, source_title))
            return cached_value

        translated = translate_event_name_with_google_api(source_title, target_lang)
        translated = safe_str(translated)

        if translated:
            cache[target_lang][source_title] = translated
            save_translated_event_cache(cache)
            helper_log("get_translated_event_name cache save lang={} title={}".format(target_lang, source_title))
            return translated

        return source_title

    except Exception as err:
        helper_log("get_translated_event_name error={}".format(str(err)))
        return safe_str(title)

# --------------------------- translated event names cache -------------------------------

REGEX = re.compile(
    r'([\(\[]).*?([\)\]])|'
    r'(: odc\.\d+)|'
    r'(\d+: odc\.\d+)|'
    r'(\d+ odc\.\d+)|'
    r'!|'
    r'/.*|'
    r'\|\s[0-9]+\+|'
    r'[0-9]+\+|'
    r'\s\d{4}\Z|'
    r'([\(\[\|].*?[\)\]\|])|'
    r'\"|:|'
    r'\*|'
    r'Премьера\.\s|'
    r'(х|Х|м|М|т|Т|д|Д)/ф\s|'
    r'(х|Х|м|М|т|Т|д|Д)/с\s|'
    r'\s(с|С)(езон|ерия|-н|-я)\s.+|'
    r'\s\d{1,3}\s(ч|ч\.|с\.|с)\s.+|'
    r'\.\s\d{1,3}\s(ч|ч\.|с\.|с)\s.+|'
    r'\s(ч|ч\.|с\.|с)\s\d{1,3}.+|'
    r'\d{1,3}(-я|-й|\sс-н).+|',
    re.DOTALL
)

# Easy manual title fixes
# Exact match replacement after cleaning
TITLE_REPLACEMENTS_EXACT = {
    u"التفاح الحرام": u"التفاحة المحرمة",
    u"الكبير": u"الكبير اوى",
}

# Partial replacement after cleaning
TITLE_REPLACEMENTS_CONTAINS = {
    # u"old text": u"new text",
}

ELCINEMA_INFO_DIR_NAME = "infoselcinema"
ELCINEMA_STAR_DIR_NAME = "infoselcinemastars"
ELCINEMA_RATED_DIR_NAME = "infoselcinemarated"
TMDB_INFO_DIR_NAME = "infos"
TMDB_STAR_DIR_NAME = "infostmdbstar"
TMDB_RATED_DIR_NAME = "infostmdbrated"
OMDB_INFO_DIR_NAME = "infosomdb"
OMDB_STAR_DIR_NAME = "infosomdbsterne"
OMDB_RATED_DIR_NAME = "infosomdbrated"

def get_predefined_skip_words():
    return [
        "live",
        "atp",
        "soccer",
        "tennis",
        "wta",
        "fifa",
        "uefa",
        "champions league",
        "premier league",
        "bundesliga",
        "laliga",
        "liga"
        "serie a",
        "nba",
        "nfl",
        "mlb",
        "motogp",
        "formula 1",
        "no information",
        "sport news",
        "nogomet",
        "hokej",
        "aba liga",
        "mnr",
        "najava programa",
        "euroleague",
        "euronews",
        "news",
        "boks",
        "scoop with raya",
        "action zone",
        "dmc",
        "cbc"
    ]

def should_skip_event(title):
    try:
        if not config.plugins.speedy_xtraEvent.skipSportEvents.value:
            helper_log("should_skip_event disabled title={}".format(safe_str(title)))
            return False

        title_lc = safe_str(title).lower()
        if not title_lc:
            helper_log("should_skip_event empty title")
            return False

        for word in get_predefined_skip_words():
            if word in title_lc:
                helper_log("should_skip_event matched word={} title={}".format(word, title_lc))
                return True

        helper_log("should_skip_event no match title={}".format(title_lc))
        return False

    except Exception as err:
        helper_log("should_skip_event error={} title={}".format(err, safe_str(title)))
        return False

def smart_capitalize_title(title):
    try:
        title = safe_str(title)
        if not title:
            return ""
        if re.search(r'[\u0600-\u06FF]', title):
            return title
        small_words = {
            "a", "an", "and", "as", "at", "but", "by", "for", "from",
            "in", "into", "nor", "of", "on", "or", "over", "the", "to", "with"
        }
        result = []
        for i, word in enumerate(title.split()):
            if i and re.fullmatch(r'(?=[IVXLCDM]+$)M{0,3}(?:CM|CD|D?C{0,3})(?:XC|XL|L?X{0,3})(?:IX|IV|V?I{0,3})',word):
                result.append(word)
                continue
            # Preserve dotted abbreviations such as A.I. and S.W.A.T.
            if re.match(r'^(?:[A-Za-z]\.){2,}$', word):
                result.append(word)
                continue
            if re.match(r'^\d+([.,]\d+)?$', word):
                result.append(word)
                continue
            if re.search(r'\d', word):
                result.append(word.upper() if word.isupper() else word)
                continue
            lower_word = word.lower()
            if i > 0 and lower_word in small_words:
                result.append(lower_word)
            else:
                result.append(lower_word[:1].upper() + lower_word[1:])
        return " ".join(result)
    except Exception:
        return safe_str(title)

def apply_title_replacements(title):
    try:
        title = safe_str(title)
        if not title:
            return ""

        # Exact match first
        if title in TITLE_REPLACEMENTS_EXACT:
            replaced = TITLE_REPLACEMENTS_EXACT[title]
            helper_log("apply_title_replacements exact {} -> {}".format(title, replaced))
            title = replaced

        # Partial contains replacements
        for old_value, new_value in TITLE_REPLACEMENTS_CONTAINS.items():
            if old_value and old_value in title:
                updated = title.replace(old_value, new_value)
                helper_log("apply_title_replacements contains {} -> {} result={}".format(old_value, new_value, updated))
                title = updated

        return title
    except Exception as err:
        helper_log("apply_title_replacements error={}".format(err))
        return safe_str(title)

def apply_aka_rule(title):
    try:
        title = safe_str(title)
        if not title:
            return ""

        # take the text after aka
        match = re.search(r'\baka\b\s*(.+)$', title, flags=re.IGNORECASE)
        if not match:
            return title

        aka_title = safe_str(match.group(1))
        aka_title = re.sub(r'\s+', ' ', aka_title).strip(" _-")

        # optional punctuation for question titles like "Qui A Tue Bambi"
        if aka_title and not aka_title.endswith("?"):
            if re.match(r'^(qui|who|what|when|where|why|how)\b', aka_title, flags=re.IGNORECASE):
                aka_title += "?"

        helper_log("apply_aka_rule {} -> {}".format(title, aka_title))
        return aka_title
    except Exception as err:
        helper_log("apply_aka_rule error={}".format(err))
        return safe_str(title)

def cleanup_trailing_dot_suffix(title):
    try:
        title = safe_str(title)
        if not title:
            return ""

        # Keep common abbreviation patterns like:
        # G.I. Joe, S.W.A.T., C.S.I., F.B.I.
        if re.search(r'(?:\b[A-Za-z]\.){2,}', title):
            return title

        # Keep common short-name prefixes like Mr. / Mrs. / Dr. / St.
        if re.search(r'\b(Mr|Mrs|Ms|Dr|St)\.\s', title, flags=re.IGNORECASE):
            return title

        # Only remove trailing sentence-like suffix if there is a dot followed by a long tail
        # Example: "Movie Title. Extended Version"
        title = re.sub(r'\.\s+([A-Z][a-z].*)$', '', title).strip()

        return title
    except Exception:
        return safe_str(title)

def clean_search_title(title):
    try:
        if not title:
            return ""

        original_title = safe_str(title)
        title = original_title

        title = title.replace('\xc2\x86', '').replace('\xc2\x87', '')

        # Remove LIVE prefix only at the beginning
        title = re.sub(r'^(live:\s*|LIVE:\s*|LIVE\s+|live\s+)', '', title).strip()

        # IMPORTANT:
        # Convert separators to spaces BEFORE REGEX removes punctuation like ":"
        title = title.replace(":", " : ")
        title = title.replace("/", " / ")
        title = title.replace("_", " _ ")
        title = title.replace("-", " - ")

        # Normalize whitespace before regex
        title = re.sub(r'\s{2,}', ' ', title).strip()

        # Now apply cleanup regex
        title = REGEX.sub('', title).strip()

        # Normalize separators/whitespace again after cleanup
        title = re.sub(r'[_]+', ' _ ', title)
        title = re.sub(r'[-]+', ' - ', title)
        title = re.sub(r'\s{2,}', ' ', title).strip()

        arabic_patterns = [
            r'\s*[_\-]+\s*ج\s*\d+\s*[_\-]+\s*ح\s*\d+.*$',
            r'\s*[_\-]+\s*ح\s*\d+\s*[_\-]+\s*ج\s*\d+.*$',
            r'\s*[_\-]+\s*جزء\s*\d+\s*[_\-]+\s*حلقة\s*\d+.*$',
            r'\s*[_\-]+\s*حلقة\s*\d+\s*[_\-]+\s*جزء\s*\d+.*$',
            r'\s*[_\-]+\s*الموسم\s*\d+\s*[_\-]+\s*الحلقة\s*\d+.*$',
            r'\s*[_\-]+\s*الحلقة\s*\d+\s*[_\-]+\s*الموسم\s*\d+.*$',
            r'\s+ج\s*\d+\s+ح\s*\d+.*$',
            r'\s+ح\s*\d+\s+ج\s*\d+.*$',
            r'\s+جزء\s*\d+\s+حلقة\s*\d+.*$',
            r'\s+حلقة\s*\d+\s+جزء\s*\d+.*$',
            r'\s+الموسم\s*\d+\s+الحلقة\s*\d+.*$',
            r'\s+الحلقة\s*\d+\s+الموسم\s*\d+.*$',
            r'\s*[_\-]+\s*ج\s*\d+.*$',
            r'\s*[_\-]+\s*ح\s*\d+.*$',
            r'\s*[_\-]+\s*جزء\s*\d+.*$',
            r'\s*[_\-]+\s*حلقة\s*\d+.*$',
            r'\s*[_\-]+\s*الموسم\s*\d+.*$',
            r'\s*[_\-]+\s*الحلقة\s*\d+.*$',
            r'\s+ج\s*\d+.*$',
            r'\s+ح\s*\d+.*$',
            r'\s+جزء\s*\d+.*$',
            r'\s+حلقة\s*\d+.*$',
            r'\s+الموسم\s*\d+.*$',
            r'\s+الحلقة\s*\d+.*$',
        ]
        for pattern in arabic_patterns:
            title = re.sub(pattern, '', title, flags=re.IGNORECASE).strip()

        english_patterns = [
            r'\s*[_\-]+\s*S\d+\s*E\d+.*$',
            r'\s+S\d+\s*E\d+.*$',
            r'\s*[_\-]+\s*Season\s*\d+\s*Episode\s*\d+.*$',
            r'\s+Season\s*\d+\s*Episode\s*\d+.*$',
            r'\s*[_\-]+\s*Episode\s*\d+.*$',
            r'\s+Episode\s*\d+.*$',
            r'\s*[_\-]+\s*Ep\.?\s*\d+.*$',
            r'\s+Ep\.?\s*\d+.*$',
        ]
        for pattern in english_patterns:
            title = re.sub(pattern, '', title, flags=re.IGNORECASE).strip()

        title = re.sub(r'\s*[_\-:|]+\s*$', '', title).strip()
        title = re.sub(r'\s{2,}', ' ', title).strip()


        title = cleanup_trailing_dot_suffix(title)
        title = apply_title_replacements(title)

        helper_log("before aka rule title={}".format(title))
        title = apply_aka_rule(title)
        helper_log("after aka rule title={}".format(title))

        title = smart_capitalize_title(title)
        helper_log("clean_search_title original={} result={}".format(original_title, title))
        return title

    except Exception:
        return smart_capitalize_title(safe_str(title))

def contains_arabic_text(text):
    try:
        text = safe_str(text)
        result = bool(text and re.search(r'[\u0600-\u06FF]', text))
        return result
    except Exception:
        return False

def safe_filename(value):
    try:
        value = safe_str(value)
        value = re.sub(r'[^\w\-\.\u0600-\u06FF]+', '_', value, flags=re.UNICODE)
        value = re.sub(r'_+', '_', value).strip('._')
        return value or "title"
    except Exception:
        return "title"

def tmdb_provider_enabled():
    try:
        from Components.config import config
        return bool(config.plugins.speedy_xtraEvent.tmdb.value)
    except Exception:
        return True

def elcinema_provider_enabled():
    try:
        from Components.config import config
        return bool(config.plugins.speedy_xtraEvent.extra3.value)
    except Exception:
        return True

def omdb_provider_enabled():
    return True

def _join_speedy_xtra_dir(pathLoc, folder_name, clean_title):
    try:
        return "{}speedy_xtraEvent/{}/{}.json".format(pathLoc, folder_name, clean_title)
    except Exception:
        return ""

def _enabled_order(arabic, prefer_tmdb=True):
    tmdb_on = tmdb_provider_enabled()
    elcinema_on = elcinema_provider_enabled()
    omdb_on = omdb_provider_enabled()
    order = []

    if arabic:
        if elcinema_on:
            order.append("elcinema")
        if tmdb_on:
            order.append("tmdb")
        if omdb_on:
            order.append("omdb")
    else:
        if prefer_tmdb:
            if tmdb_on:
                order.append("tmdb")
            if omdb_on:
                order.append("omdb")
            if elcinema_on:
                order.append("elcinema")
        else:
            if omdb_on:
                order.append("omdb")
            if tmdb_on:
                order.append("tmdb")
            if elcinema_on:
                order.append("elcinema")

    if not order:
        order = ["omdb", "tmdb", "elcinema"]
    return order

def get_selected_provider_for_title(clean_title, prefer_tmdb=True):
    arabic = contains_arabic_text(clean_title)
    order = _enabled_order(arabic, prefer_tmdb=prefer_tmdb)
    provider = order[0] if order else "omdb"
    helper_log("selected provider title={} arabic={} prefer_tmdb={} provider={}".format(clean_title, arabic, prefer_tmdb, provider))
    return provider

def get_info_json_candidates(pathLoc, clean_title, prefer_tmdb=True):
    order = _enabled_order(contains_arabic_text(clean_title), prefer_tmdb=prefer_tmdb)
    mapping = {
        "elcinema": [ELCINEMA_INFO_DIR_NAME],
        "tmdb": [TMDB_INFO_DIR_NAME],
        "omdb": [OMDB_INFO_DIR_NAME],
    }
    folders = []
    for provider in order:
        folders.extend(mapping.get(provider, []))
    helper_log("info candidates title={} folders={}".format(clean_title, folders))
    return [_join_speedy_xtra_dir(pathLoc, folder, name) for folder in folders
            for name in _sxe.cache_names(clean_title,clean_search_title(clean_title),root=os.path.join(pathLoc,"speedy_xtraEvent"))]

def get_star_json_candidates(pathLoc, clean_title, prefer_tmdb=True):
    order = _enabled_order(contains_arabic_text(clean_title), prefer_tmdb=prefer_tmdb)
    mapping = {
        "elcinema": [ELCINEMA_STAR_DIR_NAME, ELCINEMA_INFO_DIR_NAME],
        "tmdb": [TMDB_STAR_DIR_NAME, TMDB_INFO_DIR_NAME],
        "omdb": [OMDB_STAR_DIR_NAME, OMDB_INFO_DIR_NAME],
    }
    folders = []
    for provider in order:
        folders.extend(mapping.get(provider, []))
    helper_log("star candidates title={} folders={}".format(clean_title, folders))
    return [_join_speedy_xtra_dir(pathLoc, folder, name) for folder in folders
            for name in _sxe.cache_names(clean_title,clean_search_title(clean_title),root=os.path.join(pathLoc,"speedy_xtraEvent"))]

def get_rated_json_candidates(pathLoc, clean_title, prefer_tmdb=True):
    order = _enabled_order(contains_arabic_text(clean_title), prefer_tmdb=prefer_tmdb)
    mapping = {
        "elcinema": [ELCINEMA_RATED_DIR_NAME, ELCINEMA_INFO_DIR_NAME],
        "tmdb": [TMDB_RATED_DIR_NAME, TMDB_INFO_DIR_NAME],
        "omdb": [OMDB_RATED_DIR_NAME, OMDB_INFO_DIR_NAME],
    }
    folders = []
    for provider in order:
        folders.extend(mapping.get(provider, []))
    helper_log("rated candidates title={} folders={}".format(clean_title, folders))
    return [_join_speedy_xtra_dir(pathLoc, folder, name) for folder in folders
            for name in _sxe.cache_names(clean_title,clean_search_title(clean_title),root=os.path.join(pathLoc,"speedy_xtraEvent"))]

def get_provider_target_json_path(pathLoc, clean_title, provider, json_kind="info"):
    folder = ""
    if json_kind == "info":
        folder = {
            "elcinema": ELCINEMA_INFO_DIR_NAME,
            "tmdb": TMDB_INFO_DIR_NAME,
            "omdb": OMDB_INFO_DIR_NAME,
        }.get(provider, OMDB_INFO_DIR_NAME)
    elif json_kind == "star":
        folder = {
            "elcinema": ELCINEMA_STAR_DIR_NAME,
            "tmdb": TMDB_STAR_DIR_NAME,
            "omdb": OMDB_STAR_DIR_NAME,
        }.get(provider, OMDB_STAR_DIR_NAME)
    elif json_kind == "rated":
        folder = {
            "elcinema": ELCINEMA_RATED_DIR_NAME,
            "tmdb": TMDB_RATED_DIR_NAME,
            "omdb": OMDB_RATED_DIR_NAME,
        }.get(provider, OMDB_RATED_DIR_NAME)
    return _join_speedy_xtra_dir(pathLoc, folder, _sxe.cache_title(clean_title))

def load_first_json(path_list):
    try:
        import json
        import os
        for json_path in path_list:
            if json_path:
                try:
                    data = _sxe.load_metadata(json_path)
                except (FileNotFoundError, NotADirectoryError):
                    continue
                helper_log("load_first_json selected={}".format(json_path))
                return data, json_path
    except Exception as err:
        helper_log("load_first_json error={}".format(err))
    return {}, None

def artwork_key(text):
    text = str(text or "")
    try:
        import unicodedata
        text = unicodedata.normalize("NFC", text)
    except ImportError:
        pass
    return " ".join(re.findall(r"\w+", text.casefold()))


def artwork_year(value):
    match = re.match(r"^(18\d\d|19\d\d|20\d\d)\b", str(value or ""))
    return match.group() if match else ""


def epg_ids(description):
    ids = {}
    for key, pattern in (("imdb", "tt[0-9]+"), ("tmdb", "[0-9]+"), ("tvdb", "[0-9]+")):
        hit = re.search(r"\b" + key + r"(?:[ _-]?id)?\s*[:=#]\s*(" + pattern + r")\b", description or "", re.I)
        if hit:
            ids[key + "_id"] = hit.group(1).lower()
    return ids


def artwork_identity(root, title):
    """Only reuse a selected hit, never the first row of a list of search results."""
    ids = {}
    for folder in ("infos", "infosomdb"):
        try:
            with open(os.path.join(root, folder, title + ".json"), encoding="utf8") as src:
                row = json.load(src)
            if not isinstance(row, dict):
                continue
            if "results" in row:
                if len(row["results"]) != 1:
                    continue
                row = row["results"][0]
            if not isinstance(row, dict):
                continue
            for key in ("tmdb_id", "tvdb_id", "imdb_id", "media_type"):
                if row.get(key):
                    ids[key] = row[key]
            if row.get("imdbID") and "imdb_id" not in ids:
                ids["imdb_id"] = row["imdbID"]
            if not row.get("media_type") and row.get("id"):
                if row.get("first_air_date"):
                    ids["media_type"] = "tv"
                elif row.get("release_date"):
                    ids["media_type"] = "movie"
            if folder == "infos" and row.get("id") and ids.get("media_type") in ("movie", "tv") and row.get("provider", "tmdb") == "tmdb":
                ids["tmdb_id"] = str(row["id"])
        except (OSError, ValueError, TypeError, KeyError):
            pass
    return ids


import threading as _threads
_active_targets = set()
_stats_lock = _threads.Lock()
_provider_stats = {}


def record_art(provider, metric, error=None):
    with _stats_lock:
        row = _provider_stats.setdefault(provider, dict(requests=0, hits=0, saved=0, errors=0, last=''))
        row[metric] += 1
        if error:
            status = getattr(getattr(error, 'response', None), 'status_code', '')
            row['last'] = type(error).__name__ + ' ' + str(status)
            helper_log('Artwork ' + provider + ' ' + row['last'])


def art_report():
    with _stats_lock:
        return ['%s   %.0f%%   ↓ %d   ! %d  %s' % (k, 100*v['hits']/max(1,v['requests']), v['saved'], v['errors'], v['last'])
                for k,v in sorted(_provider_stats.items())]


def smart_title(title):
    result = re.sub(r'^(?:Wdh\.?|Wiederholung)\s*:\s*', '', title, flags=re.I)
    result = re.sub(r'(?i)(?:\s+|\s*[-:–(]\s*)(?:S\d{1,3}\s*E\d{1,4}|\d{1,2}x\d{1,3}|(?:Staffel|Folge|Episode|Season)\s+\d+|\d+\.\s*Staffel)\b.*$', '', result)
    result = re.sub(r'(?i)(?:\s*[\[(]|\s+)(?:Wdh\.?|Wh\.?|Wiederholung|HD|UHD|OmU|OV|UT)[\]) ]*$', '', result)
    return result.strip() or title


def correction(value):
    parts = [x.strip() for x in value.split('|')]
    if len(parts)>3 or not parts[0] or len(value)>256:
        raise ValueError(value)
    title, year, ident = (parts+['',''])[:3]
    if year and not re.fullmatch(r'(?:18|19|20)\d\d', year):
        raise ValueError(year)
    ids = {}
    if re.fullmatch(r'(movie|tv):[1-9]\d*', ident):
        media, number = ident.split(':')
        ids = dict(media_type=media, tmdb_id=number)
    elif re.fullmatch(r'tt\d+', ident):
        ids = dict(imdb_id=ident)
    elif ident:
        raise ValueError(ident)
    return title, year, ids


import time as _clock
from urllib.parse import urlsplit as _split
_slots = _threads.BoundedSemaphore(3)
_picture_slot = _threads.BoundedSemaphore(1)
_cooldown = {}
_deadline = 12


def provider_request(get, url, **kwargs):
    import requests
    host = (_split(url).hostname or '').lower()
    if not host or _split(url).scheme != 'https':
        raise ValueError('invalid endpoint')
    service = next((name for name in ('fanart.tv','themoviedb.org','tmdb.org','thetvdb.com',
                    'tvmaze.com','imdb.com','omdbapi.com','elcinema.com','bing.com','google.com','tvmovie.de')
                    if host == name or host.endswith('.'+name)), 'image')
    with _stats_lock:
        if _cooldown.get(host, 0) > _clock.monotonic():
            raise requests.Timeout('cooldown')
    limit = (8 if kwargs.get('stream') else 2) * 1024**2
    kwargs.update(stream=True,timeout=(3, 5))
    def attempt(result,ready):
        try:
            response = get(url, **kwargs)
            if response is None:
                raise requests.RequestException('empty response')
            with response:
                if response.status_code != 200:
                    response.raise_for_status()
                    raise requests.HTTPError('incomplete',response=response)
                length = response.headers.get('Content-Length')
                if length and int(length) > limit:
                    raise ValueError('size')
                data = bytearray()
                for part in response.iter_content(32768):
                    if len(data)+len(part)>limit or ready.is_set():
                        raise ValueError('limit')
                    data.extend(part)
                if not data or (length and not response.headers.get('Content-Encoding') and int(length)!=len(data)):
                    raise ValueError('length')
                response._content = bytes(data)
                response._content_consumed = True
                result.append(response)
        except Exception as error:
            result.append(error)
        finally:
            _slots.release()
            ready.set()
    for number in range(2):
        ready, result = _threads.Event(), []
        if not _slots.acquire(False):
            raise requests.Timeout('busy')
        try:
            _threads.Thread(target=attempt,args=(result,ready),daemon=True).start()
        except Exception:
            _slots.release()
            raise
        if not ready.wait(_deadline):
            ready.set()
            _sxe.download_trace('deadline',service)
            raise requests.Timeout('deadline')
        value = result[0]
        if not isinstance(value,Exception):
            _sxe.download_trace('http',service,code=200)
            return value
        response = getattr(value,'response',None)
        status = getattr(response,'status_code',0)
        _sxe.download_trace(type(value).__name__,service,code=status)
        retry = response.headers.get('Retry-After') if response is not None else None
        if status==429 or retry or status in (401,403):
            try:
                delay = int(retry)
            except (TypeError,ValueError):
                from email.utils import parsedate_to_datetime
                try:
                    delay = parsedate_to_datetime(retry).timestamp()-_clock.time()
                except Exception:
                    delay = 60
            with _stats_lock:
                if len(_cooldown)>=128:
                    _cooldown.pop(next(iter(_cooldown)))
                _cooldown[host] = _clock.monotonic()+max(1,delay)
            raise value
        if number or not (status in (408,500,502,503,504) or isinstance(value,(requests.Timeout,requests.ConnectionError))):
            raise value
        _clock.sleep(.2)


def artwork_get(get):
    import requests
    if get is requests.get:
        return lambda url,**kwargs:provider_request(get,url,**kwargs)
    return get


def output_size(cfg, category, source=""):
    """Provider options affect that source only. The global size applies to all."""
    size = {"poster":(275,385), "banner":(920,220)}.get(category)
    if not size:
        return None
    controls = {
        "poster": {"tmdb":"TMDBpostersize", "tvdb":"TVDBpostersize",
                   "fanart":"FANART_Poster_Resize", "imdb":"imdb_Poster_size",
                   "imdb(poster)":"imdb_Poster_size"},
        "banner": {"tvdb":"TVDB_Banner_Size", "fanart":"FANART_Banner_Size"}
    }
    option = controls[category].get(source)
    for name in (category+"Output", option):
        if name and getattr(getattr(cfg,name,None),"value",None) == "%dx%d"%size:
            return size
    return None


def fit_artwork(image,size):
    from PIL import Image
    w,h = size
    x,y,rw,rh = _sxe._fit_preview((0,0,w,h), image.size)
    result = Image.new('RGB',size,'black')
    result.paste(image.convert('RGB').resize((rw,rh),getattr(Image,'Resampling',Image).LANCZOS),(x,y))
    return result


class ArtworkSearch:
    """One EPG event. Provider aliases never become filesystem keys."""
    def __init__(self, get, cfg, title, year, ids=None, kind="multi"):
        self.get, self.cfg = artwork_get(get), cfg
        options = _sxe.smart_options()
        mapping = options.get('titles', {}).get(title) if isinstance(options, dict) else None
        if mapping:
            title, year, ids = correction(mapping)
            kind = ids.get('media_type', 'multi')
        else:
            title = smart_title(title)
        self.title, self.year = title, artwork_year(year)
        self.names = [title]
        self.ids = {}
        for key, value in (ids or {}).items():
            if key in ("tvdb_id", "tmdb_id") and re.fullmatch("[1-9][0-9]*", str(value)):
                self.ids[key] = str(value)
            if key == "imdb_id" and re.fullmatch("tt[0-9]+", str(value)):
                self.ids[key] = str(value)
        self.kind = kind if kind in ("movie", "tv") else (ids or {}).get("media_type") or "multi"
        if self.kind not in ("tv", "movie"):
            self.kind = "tv" if "tvdb_id" in self.ids else kind
        self.hit, self.blocked = {}, False
        self.images = {}
        self.cache = {}
        if self.value("tmdbAPI"):
            try:
                self.resolve()
            except (TypeError, ValueError, AttributeError, KeyError, IndexError):
                self.blocked = True
                helper_log("Invalid title metadata")

    def value(self, key, default=""):
        return getattr(getattr(self.cfg, key, None), "value", default)

    def fetch(self, url, xml=False, **params):
        key = (url, tuple(sorted(params.items())))
        if key not in self.cache:
            try:
                response = self.get(url, params=params, timeout=(5, 15))
                response.raise_for_status()
                if xml:
                    from xml.etree import ElementTree
                    data = ElementTree.fromstring(response.content)
                else:
                    data = response.json()
                self.cache[key] = data
            except Exception as error:
                record_art(url.split('/')[2], 'errors', error)
                self.cache[key] = None
        return self.cache[key]

    def tmdb(self, path, **params):
        return self.fetch("https://api.themoviedb.org/3/" + path,
                          api_key=self.value("tmdbAPI"), language="de-DE", **params) or {}

    def matches(self, name, date):
        return (artwork_key(name) in {artwork_key(n) for n in self.names}
                and (not self.year or artwork_year(date) == self.year))

    def resolve(self):
        external = next((k for k in ("imdb_id", "tvdb_id") if k in self.ids), None)
        direct = self.ids.get("tmdb_id") and self.kind in ("movie", "tv")
        if direct:
            rows = [dict(id=self.ids["tmdb_id"], media_type=self.kind)]
        elif external:
            found = self.tmdb("find/" + self.ids[external], external_source=external)
            rows = [dict(row, media_type=k) for k in ("movie", "tv")
                    for row in found.get(k + "_results", [])]
        else:
            result = self.tmdb("search/" + self.kind, query=self.title)
            if result.get("results") == []:
                result = self.fetch("https://api.themoviedb.org/3/search/" + self.kind,
                                    api_key=self.value("tmdbAPI"), language="en-US", query=self.title) or {}
            rows = result.get("results", [])
            if result.get("total_pages", 1) > 1 and self.year:
                kinds = ("movie", "tv") if self.kind == "multi" else (self.kind,)
                rows = []
                for media in kinds:
                    param = "year" if media == "movie" else "first_air_date_year"
                    page = self.tmdb("search/" + media, query=self.title, **{param: self.year})
                    if "results" not in page or page.get("total_pages", 1) > 1:
                        self.blocked = True
                        return
                    rows.extend(dict(item, media_type=media) for item in page["results"])
            elif result.get("total_pages", 1) > 1:
                self.blocked = True
                return
        candidates = {}
        for row in rows:
            kind = row.get("media_type", self.kind)
            if kind not in ("movie", "tv") or self.kind not in (kind, "multi"):
                continue
            ident = str(row.get("id", ""))
            if not ident.isdigit() or self.ids.get("tmdb_id", ident) != ident:
                continue
            if not direct and not external and not self.ids.get("tmdb_id") and not any(
                    artwork_key(row.get(k)) == artwork_key(self.title)
                    for k in ("title", "name", "original_title", "original_name")):
                continue
            date = row.get("release_date") or row.get("first_air_date")
            if self.year and date and artwork_year(date) != self.year:
                continue
            candidates[kind, ident] = row
        if len(candidates) != 1:
            self.blocked = bool(rows or direct or (external and not self.ids.get("tvdb_id")))
            return
        (kind, ident), row = next(iter(candidates.items()))
        detail = self.tmdb(kind + "/" + ident, append_to_response="images,external_ids,translations",
                           include_image_language="de,en,null")
        links = detail.get("external_ids") or {}
        date = (detail.get("release_date") or detail.get("first_air_date")
                or row.get("release_date") or row.get("first_air_date"))
        if (str(detail.get("id", ident)) != ident or (self.year and artwork_year(date) != self.year)
                or any(links.get(k) and str(links[k]) != v for k, v in self.ids.items())
                or (direct and not detail)):
            self.blocked = True
            return
        if kind == "movie" and "tvdb_id" in self.ids:
            self.blocked = True
            return
        self.kind = kind
        self.year = self.year or artwork_year(date)
        self.ids["tmdb_id"] = ident
        for key, pattern in (("tvdb_id", "[1-9][0-9]*"), ("imdb_id", "tt[0-9]+")):
            if re.fullmatch(pattern, str(links.get(key, ""))) and (key != "tvdb_id" or kind == "tv"):
                self.ids[key] = str(links[key])
        self.hit = dict(row, media_type=kind, **self.ids)
        self.hit.update({k: v for k, v in detail.items() if k not in ("images", "translations", "external_ids")})
        self.images = detail.get("images") or {}
        aliases = [self.hit.get(k) for k in ("original_title", "original_name", "title", "name")]
        for item in (detail.get("translations") or {}).get("translations", []):
            if item.get("iso_639_1") == "en":
                aliases.append(item["data"].get("title") or item["data"].get("name"))
                break
        for alias in aliases:
            if alias and alias not in self.names:
                self.names.append(alias)

    def series(self):
        if self.kind == "movie":
            return
        if not self.ids.get("tvdb_id"):
            series = {}
            for name in self.names:
                data = self.fetch("https://thetvdb.com/api/GetSeries.php", True, seriesname=name, language="all")
                if data is None:
                    continue
                for item in data.iter("Series"):
                    ident = item.findtext("seriesid") or item.findtext("id") or ""
                    imdb = item.findtext("IMDB_ID")
                    if imdb and self.ids.get("imdb_id", imdb) != imdb:
                        continue
                    if ident.isdigit() and self.matches(item.findtext("SeriesName"), item.findtext("FirstAired")):
                        series[ident] = item
            if len(series) == 1:
                self.ids["tvdb_id"] = next(iter(series))
        return self.ids.get("tvdb_id")

    def maze(self):
        if self.kind == "movie":
            return {}
        shows = {}
        for name in self.names:
            for item in self.fetch("https://api.tvmaze.com/search/shows", q=name) or []:
                show = item["show"]
                links = show.get("externals") or {}
                if any(k in self.ids and str(links.get(ext)) != self.ids[k]
                       for k, ext in (("tvdb_id", "thetvdb"), ("imdb_id", "imdb"))):
                    continue
                if self.matches(show["name"], show.get("premiered")):
                    shows[show["id"]] = show
        if len(shows) == 1:
            show = next(iter(shows.values()))
            tvdb = (show.get("externals") or {}).get("thetvdb")
            if str(tvdb).isdigit():
                self.ids["tvdb_id"] = str(tvdb)
            return show
        return {}

    def candidates(self, category, sources):
        if self.blocked:
            return []
        choices = []
        for source in sources:
            try:
                _sxe.download_trace('lookup',source,category)
                record_art(source, 'requests')
                previous_count = len(choices)
                for language, url in self.provider(category, source):
                    if len(choices)-previous_count>=128:
                        break
                    if url and url.startswith("https://") and language in ("de", "en", None, "", "00"):
                        choices.append(({"de": 0, "en": 1}.get(language, 2), source, url))
                if len(choices) > previous_count:
                    record_art(source, 'hits')
            except Exception as error:
                record_art(source, 'errors', error)
                helper_log("Artwork %s: %s" % (source, type(error).__name__))
        seen = set()
        ordered = []
        for _, source, url in sorted(choices, key=lambda x: x[0]):
            if url not in seen:
                seen.add(url)
                ordered.append((source, url))
        return ordered

    def provider(self, category, source):
        if source == "tmdb":
            size = self.value("TMDB" + category + "size", "original")
            if output_size(self.cfg,category,source) and size in ("w92","w154","w185","275x385"):
                size = "w342"
            base = "https://image.tmdb.org/t/p/" + size
            def quality(image):
                return (int(image.get('width') or 0), float(image.get('vote_average') or 0))
            for image in sorted(self.images.get(category + "s", []), key=quality, reverse=True):
                yield image.get("iso_639_1"), base + image["file_path"]
            path = self.hit.get(category + "_path")
            if path:
                yield None, base + path
        elif source == "fanart" and self.value("fanartAPI"):
            movie = self.kind == "movie"
            if not movie and not self.series():
                self.maze()
            ident = self.ids.get("tmdb_id" if movie else "tvdb_id")
            if not ident:
                return
            url = "https://webservice.fanart.tv/v3/%s/%s" % ("movies" if movie else "tv", ident)
            data = self.fetch(url, api_key=self.value("fanartAPI")) or {}
            keys = {"poster": ("movieposter", "tvposter"), "backdrop": ("moviebackground", "showbackground"),
                    "banner": ("moviebanner", "tvbanner"), "logo": ("hdmovielogo", "hdtvlogo")}
            for item in data.get(keys[category][0 if movie else 1], []):
                yield item.get("lang"), item["url"]
        elif source == "tvdb" and self.value("tvdbAPI") and self.series():
            url = "https://thetvdb.com/api/%s/series/%s/" % (self.value("tvdbAPI"), self.ids["tvdb_id"])
            data = self.fetch(url + "banners.xml", True)
            kind = {"poster": "poster", "backdrop": "fanart", "banner": "series"}[category]
            base = "https://artworks.thetvdb.com/banners/"
            found = False
            if data is not None:
                for image in data.iter("Banner"):
                    if image.findtext("BannerType") == kind:
                        path = image.findtext("BannerPath")
                        if not output_size(self.cfg,category,source) and self.value("TVDB" + category + "size") == "thumbnail":
                            path = image.findtext("ThumbnailPath") or path
                        if path and image.findtext("Language") in ("de", "en", "", None):
                            found = True
                            yield image.findtext("Language"), base + path.lstrip("/")
            if not found:
                for language in ("de", "en"):
                    data = self.fetch(url + language + ".xml", True)
                    if data is not None:
                        path = data.findtext(".//" + {"backdrop": "fanart"}.get(category, category))
                        if path:
                            yield None, base + path.lstrip("/")
        elif source == "elcinema" and self.hit:
            from .speedy_xtraElcinema import extract_elcinema_data
            for name in self.names:
                response = self.get("https://elcinema.com/ajaxable/search_simple", params={"q": name}, timeout=(5, 15))
                works = set(re.findall(r"/work/(\d+)", response.text))
                if len(works) != 1:
                    continue
                work = self.get("https://elcinema.com/work/" + works.pop(), timeout=(5, 15))
                data = extract_elcinema_data(work.text)
                if self.matches(data.get("title_en"), data.get("year")) and data.get("poster"):
                    yield None, data["poster"]
                    break
        elif source == "maze":
            yield None, (self.maze().get("image") or {}).get("medium")
        elif source == "extra":
            for name in self.names:
                data = self.fetch("https://capi.tvmovie.de/v1/broadcasts/search", q=name, page=1, rows=10) or {}
                rows = [r for r in data.get("results", []) if self.matches(r.get("title"), r.get("year"))]
                if len(rows) == 1:
                    yield None, rows[0]["images"][0]["filepath"]["android-image-320-180"]

    def web(self, category, engines):
        import html
        if self.blocked:
            return
        for name in self.names:
            for engine in engines:
                try:
                    query = " ".join(filter(None, (name, self.year, category)))
                    url = ("https://www.bing.com/images/search" if engine == "bing"
                           else "https://www.google.com/search")
                    response = self.get(url, params={"q": query, "tbm": "isch", "hl": "de"},
                                        headers={"User-Agent": "Mozilla/5.0"}, timeout=(5, 15))
                    pattern = r'"murl":"(https://[^"]+)"' if engine == "bing" else r'\],\["(https://[^"]+)",\d+,\d+\]'
                    for link in re.findall(pattern, html.unescape(response.text))[:9]:
                        yield "extra2", link
                except Exception:
                    continue


def save_artwork(get, url, target, divisor=1):
    key = os.path.realpath(target)
    with _stats_lock:
        if key in _active_targets or _sxe.protected(target) is True:
            return False
        _active_targets.add(key)
    try:
        try:
            if divisor == 1:
                divisor = output_size(config.plugins.speedy_xtraEvent, os.path.basename(os.path.dirname(target))) or 1
            with _picture_slot:
                return _save_picture(artwork_get(get), url, target, divisor)
        except Exception as error:
            record_art('HTTP', 'errors', error)
            return False
    finally:
        with _stats_lock:
            _active_targets.discard(key)


def _save_picture(get, url, target, divisor=1):
    """Validate before exclusive creation. Works on receivers without hard links."""
    from io import BytesIO
    from PIL import Image
    if os.path.lexists(target):
        return False
    try:
        payload = BytesIO()
        with get(url, timeout=(5, 15), stream=True) as response:
            response.raise_for_status()
            if response.status_code != 200:
                return False
            for chunk in response.iter_content(65536):
                if payload.tell() + len(chunk) > 8 * 1024 * 1024:
                    return False
                payload.write(chunk)
            length = response.headers.get("Content-Length")
            if length and not response.headers.get("Content-Encoding") and int(length) != payload.tell():
                return False
        payload.seek(0)
        with Image.open(payload) as image:
            if max(image.width,image.height)>8192 or image.width * image.height > 16000000:
                return False
            if isinstance(divisor,tuple) and getattr(image,'format',None)=='JPEG':
                image.draft('RGB',divisor)
            if image.width * image.height > 8400000:
                return False
            _sxe.download_trace('decode')
            image.load()
            if isinstance(divisor,tuple):
                image = fit_artwork(image,divisor)
            elif divisor > 1:
                image.thumbnail((max(1, image.width // divisor), max(1, image.height // divisor)))
            out = BytesIO()
            if target.endswith(".png"):
                image.save(out, "PNG")
            else:
                image.convert("RGB").save(out, "JPEG", quality=92)
        with open(target, "xb") as dst:
            try:
                dst.write(out.getvalue())
                dst.flush()
            except OSError:
                os.unlink(target)
                raise
        return True
    except (OSError, ValueError, SyntaxError, Image.DecompressionBombError) as error:
        record_art('HTTP', 'errors', error)
        return False


def epg_year(title, description=""):
    match = re.search(r"(?:\(|\s)((?:18|19|20)\d\d)(?:\)|$)", title or "")
    if not match:
        match = re.search(r"\b(?:[A-Z]{1,3}|Deutschland|USA|Jahr|Produktion)\s*[,]?\s+((?:18|19|20)\d\d)\b", description or "")
    return match.group(1) if match else ""


def artwork_sources(cfg, category):
    flags = {
        "poster": ("tmdb", "tvdb", "fanart", "maze"),
        "backdrop": ("tmdb_backdrop", "tvdb_backdrop", "fanart_backdrop", "extra", "extra2"),
        "banner": ("tvdb_banner", "fanart_banner"),
        "logo": ("logoFiles",),
    }
    return ["tmdb" if key == "logoFiles" else key.split("_")[0] for key in flags[category]
            if getattr(getattr(cfg, key, None), "value", False)]


def artwork_scale(search, source, category):
    size = output_size(search.cfg,category,source)
    if size:
        return size
    if category == "banner":
        return int(search.value(source.upper() + "_Banner_Size", 1))
    if source == "fanart" and category in ("poster", "backdrop"):
        return int(search.value("FANART_" + category.title() + "_Resize", 1))
    return 1


def download_artwork(search, category, target, sources):
    from itertools import chain
    if os.path.lexists(target) or search.blocked:
        return
    _sxe.checked(target)
    options = search.candidates(category, sources)
    if category == "poster" and "elcinema" not in sources and search.value("extra3") and search.hit:
        options = chain(options, (("elcinema",url) for _,url in search.provider(category,"elcinema")))
    if "extra2" in sources:
        options = chain(options, search.web(category, ("bing", "google")))
    try:
        attempts = {}
        for source, url in options:
            if attempts.get(source,0)>=3:
                continue
            attempts[source]=attempts.get(source,0)+1
            _sxe.download_trace('image',source,category)
            if save_artwork(search.get, url, target, artwork_scale(search, source, category)):
                _sxe.download_trace('saved',source,category)
                record_art(source, "saved")
                return source
            _sxe.download_trace("rejected",source,category)
    except (OSError, ValueError, TypeError) as error:
        helper_log("Artwork download " + type(error).__name__)


def ondemand_artwork(get, title, year, category, target, event_ids=None):
    cfg = config.plugins.speedy_xtraEvent
    sources = artwork_sources(cfg, category)
    if sources and not os.path.lexists(target):
        ids = artwork_identity(os.path.dirname(os.path.dirname(target)), os.path.splitext(os.path.basename(target))[0])
        search = ArtworkSearch(get, cfg, title, year, event_ids or ids)
        return download_artwork(search, category, target, sources)
