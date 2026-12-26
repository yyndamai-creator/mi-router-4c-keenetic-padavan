# UI translations for Xiaomi Flash Studio: English / Russian / Turkish.
# Keep keys identical across languages; tr() falls back to English.

LANGS = ["en", "ru", "tr"]
LANG_NAMES = {"en": "English", "ru": "Русский", "tr": "Türkçe"}

STR = {
    "en": {
        "subtitle": "Flash Xiaomi MT7628 routers (4C / 4A-100M / R4AC): stock · KeeneticOS 5.2.2 · Padavan",
        "language": "Language",
        "sec_adapter": "1 · Wired adapter (cable to the router)",
        "refresh": "Refresh",
        "detect": "Detect device",
        "state": "State",
        "not_detected": "not detected",
        "sec_target": "2 · What do you want to do?",
        "t_keenetic": "Convert to KeeneticOS 5.2.2",
        "t_padavan": "Convert to Padavan",
        "t_rollback": "Roll back / restore a full backup",
        "t_configure": "Configure an existing KeeneticOS unit",
        "t_backup": "Just take a full backup",
        "t_breed": "Install Breed only (advanced)",
        "sec_fw": "3 · Firmware files (bundled — or pick your own)",
        "fw_base": "KeeneticOS image:",
        "fw_env": "Provisioning env (optional, 64 KB — only never-Keenetic stock):",
        "fw_pad": "Padavan / OpenWrt / ImmortalWrt image:",
        "fw_backup": "Backup, or a stock image to restore:",
        "browse": "Browse",
        "sec_cfg": "4 · Settings",
        "f_ssid": "Wi-Fi name (SSID):",
        "f_wifi": "Wi-Fi password:",
        "f_host": "Hostname:",
        "f_chan": "Channel (1/6/11):",
        "f_admin": "New admin password:",
        "f_rpass": "Stock router password:",
        "mode": "Mode:",
        "mode_router": "Router",
        "mode_ap": "Access point / extender",
        "pure": "Rollback: remove Breed too (pure original)",
        "sec_run": "5 · Run",
        "start": "START",
        "finish": "Finish & restore my internet",
        "open_out": "Open output folder",
        "help": "Help (PDF)",
        "log": "Log",
        "working": "Working… do NOT unplug the router or close this window.",
        "need_admin": "This tool changes network adapters and routes, so it needs to run as "
                      "Administrator. Relaunch elevated now?",
        "pick_adapter": "Pick the wired adapter first.",
        "fill_fields": "Fill SSID, Wi-Fi password and hostname.",
        "err_base": "KeeneticOS base image: ",
        "err_pad": "Padavan image: ",
        "err_backup": "Backup image: ",
        "c_keenetic": "Convert this router to KeeneticOS 5.2.2?\nA full backup is taken first.",
        "c_padavan": "Convert this router to Padavan?\nA full backup is taken first.",
        "c_rollback": "Restore the chosen full image over this router?\nA safety backup is taken first.",
        "c_configure": "Apply the Wi-Fi / hostname settings to the running KeeneticOS unit?",
        "c_backup": "Take a full 16 MB backup now?",
        "c_breed": "Install Breed on a STOCK Xiaomi over the network?",
        "c_tail": "\n\nDo not unplug the router during the process.",
        # state words
        "s_stock": "Stock Xiaomi", "s_breed": "Breed recovery", "s_keenetic": "KeeneticOS",
        "s_padavan": "Padavan", "s_ghost": "Ghost (needs recovery)", "s_unknown": "unknown",
        "supported": "supported", "unsupported": "UNSUPPORTED model",
    },
    "ru": {
        "subtitle": "Прошивка роутеров Xiaomi MT7628 (4C / 4A-100M / R4AC): сток · KeeneticOS 5.2.2 · Padavan",
        "language": "Язык",
        "sec_adapter": "1 · Проводной адаптер (кабель к роутеру)",
        "refresh": "Обновить",
        "detect": "Определить устройство",
        "state": "Состояние",
        "not_detected": "не определено",
        "sec_target": "2 · Что вы хотите сделать?",
        "t_keenetic": "Перейти на KeeneticOS 5.2.2",
        "t_padavan": "Перейти на Padavan",
        "t_rollback": "Откат / восстановить полный бэкап",
        "t_configure": "Настроить существующий KeeneticOS",
        "t_backup": "Просто сделать полный бэкап",
        "t_breed": "Только установить Breed (для опытных)",
        "sec_fw": "3 · Файлы прошивки (в комплекте — или укажите свои)",
        "fw_base": "Образ KeeneticOS:",
        "fw_env": "Env-блок (необязательно, 64 КБ — только для стока без Keenetic):",
        "fw_pad": "Образ Padavan / OpenWrt / ImmortalWrt:",
        "fw_backup": "Бэкап или сток-образ для восстановления:",
        "browse": "Обзор",
        "sec_cfg": "4 · Настройки",
        "f_ssid": "Имя Wi-Fi (SSID):",
        "f_wifi": "Пароль Wi-Fi:",
        "f_host": "Имя устройства:",
        "f_chan": "Канал (1/6/11):",
        "f_admin": "Новый пароль администратора:",
        "f_rpass": "Пароль стокового роутера:",
        "mode": "Режим:",
        "mode_router": "Роутер",
        "mode_ap": "Точка доступа / повторитель",
        "pure": "Откат: удалить и Breed (чистый оригинал)",
        "sec_run": "5 · Запуск",
        "start": "СТАРТ",
        "finish": "Завершить и вернуть мой интернет",
        "open_out": "Открыть папку результатов",
        "help": "Справка (PDF)",
        "log": "Журнал",
        "working": "Идёт работа… НЕ отключайте роутер и не закрывайте окно.",
        "need_admin": "Программа меняет сетевые адаптеры и маршруты, поэтому её нужно запустить от "
                      "имени администратора. Перезапустить с повышенными правами?",
        "pick_adapter": "Сначала выберите проводной адаптер.",
        "fill_fields": "Заполните SSID, пароль Wi-Fi и имя устройства.",
        "err_base": "Образ KeeneticOS: ",
        "err_pad": "Образ Padavan: ",
        "err_backup": "Образ бэкапа: ",
        "c_keenetic": "Перевести этот роутер на KeeneticOS 5.2.2?\nСначала будет сделан полный бэкап.",
        "c_padavan": "Перевести этот роутер на Padavan?\nСначала будет сделан полный бэкап.",
        "c_rollback": "Записать выбранный полный образ на роутер?\nСначала делается резервный бэкап.",
        "c_configure": "Применить настройки Wi-Fi / имени к работающему KeeneticOS?",
        "c_backup": "Сделать полный бэкап 16 МБ сейчас?",
        "c_breed": "Установить Breed на СТОКОВЫЙ Xiaomi по сети?",
        "c_tail": "\n\nНе отключайте роутер во время процесса.",
        "s_stock": "Сток Xiaomi", "s_breed": "Breed recovery", "s_keenetic": "KeeneticOS",
        "s_padavan": "Padavan", "s_ghost": "Ghost (нужно восстановление)", "s_unknown": "неизвестно",
        "supported": "поддерживается", "unsupported": "модель НЕ поддерживается",
    },
    "tr": {
        "subtitle": "Xiaomi MT7628 router'larını flash'la (4C / 4A-100M / R4AC): stok · KeeneticOS 5.2.2 · Padavan",
        "language": "Dil",
        "sec_adapter": "1 · Kablolu adaptör (router'a giden kablo)",
        "refresh": "Yenile",
        "detect": "Cihazı algıla",
        "state": "Durum",
        "not_detected": "algılanmadı",
        "sec_target": "2 · Ne yapmak istiyorsun?",
        "t_keenetic": "KeeneticOS 5.2.2'ye dönüştür",
        "t_padavan": "Padavan'a dönüştür",
        "t_rollback": "Geri dön / tam yedek geri yükle",
        "t_configure": "Mevcut KeeneticOS cihazını yapılandır",
        "t_backup": "Sadece tam yedek al",
        "t_breed": "Sadece Breed kur (ileri düzey)",
        "sec_fw": "3 · Firmware dosyaları (yanında gelir — ya da kendin seç)",
        "fw_base": "KeeneticOS imajı:",
        "fw_env": "Env bloğu (opsiyonel, 64 KB — sadece hiç Keenetic olmamış stok):",
        "fw_pad": "Padavan / OpenWrt / ImmortalWrt imajı:",
        "fw_backup": "Yedek, ya da geri yüklenecek stok imaj:",
        "browse": "Gözat",
        "sec_cfg": "4 · Ayarlar",
        "f_ssid": "Wi-Fi adı (SSID):",
        "f_wifi": "Wi-Fi şifresi:",
        "f_host": "Cihaz adı:",
        "f_chan": "Kanal (1/6/11):",
        "f_admin": "Yeni admin şifresi:",
        "f_rpass": "Stok router şifresi:",
        "mode": "Mod:",
        "mode_router": "Router",
        "mode_ap": "Erişim noktası / genişletici",
        "pure": "Geri dönüş: Breed'i de kaldır (saf orijinal)",
        "sec_run": "5 · Çalıştır",
        "start": "BAŞLAT",
        "finish": "Bitir ve internetimi geri getir",
        "open_out": "Çıktı klasörünü aç",
        "help": "Yardım (PDF)",
        "log": "Günlük",
        "working": "Çalışıyor… router'ı ÇIKARMA ve bu pencereyi KAPATMA.",
        "need_admin": "Bu araç ağ adaptörlerini ve rotaları değiştirir, bu yüzden Yönetici olarak "
                      "çalışması gerekir. Şimdi yetkili olarak yeniden başlatılsın mı?",
        "pick_adapter": "Önce kablolu adaptörü seç.",
        "fill_fields": "SSID, Wi-Fi şifresi ve cihaz adını doldur.",
        "err_base": "KeeneticOS temel imajı: ",
        "err_pad": "Padavan imajı: ",
        "err_backup": "Yedek imajı: ",
        "c_keenetic": "Bu router KeeneticOS 5.2.2'ye dönüştürülsün mü?\nÖnce tam yedek alınır.",
        "c_padavan": "Bu router Padavan'a dönüştürülsün mü?\nÖnce tam yedek alınır.",
        "c_rollback": "Seçilen tam imaj router'a yazılsın mı?\nÖnce güvenlik yedeği alınır.",
        "c_configure": "Wi-Fi / cihaz adı ayarları çalışan KeeneticOS'a uygulansın mı?",
        "c_backup": "Şimdi tam 16 MB yedek alınsın mı?",
        "c_breed": "STOK Xiaomi'ye ağ üzerinden Breed kurulsun mu?",
        "c_tail": "\n\nİşlem sırasında router'ı çıkarma.",
        "s_stock": "Stok Xiaomi", "s_breed": "Breed kurtarma", "s_keenetic": "KeeneticOS",
        "s_padavan": "Padavan", "s_ghost": "Ghost (kurtarma gerekli)", "s_unknown": "bilinmeyen",
        "supported": "destekleniyor", "unsupported": "DESTEKLENMEYEN model",
    },
}


# ----- extra UI strings for the in-app step-by-step guide --------------------
_EXTRA = {
    "en": {"info": "ℹ  How to", "close": "Close",
           "guide_title": "Step-by-step guide",
           "guide_common": "Every action starts the same way",
           "guide_for": "Steps for: ",
           "guide_tip": "Tip: the tool always makes a full backup first and verifies every "
                        "write. If anything looks wrong, stop and use the backup to roll back.",
           "f_security": "Wi-Fi security:",
           "sec_wpa2": "WPA2 (most compatible)", "sec_wpa2wpa3": "WPA2 + WPA3",
           "sec_wpa3": "WPA3 only",
           "fw_get": "⬇ Get firmware", "fw_ready": "Firmware ready",
           "fw_none": "Put firmware in the 'firmware' folder, or press Get firmware"},
    "ru": {"info": "ℹ  Как сделать", "close": "Закрыть",
           "guide_title": "Пошаговое руководство",
           "guide_common": "Любое действие начинается одинаково",
           "guide_for": "Шаги для: ",
           "guide_tip": "Совет: программа всегда сначала делает полный бэкап и проверяет каждую "
                        "запись. Если что-то не так — остановитесь и откатитесь из бэкапа.",
           "f_security": "Защита Wi-Fi:",
           "sec_wpa2": "WPA2 (совместимость)", "sec_wpa2wpa3": "WPA2 + WPA3",
           "sec_wpa3": "Только WPA3",
           "fw_get": "⬇ Скачать прошивку", "fw_ready": "Прошивка готова",
           "fw_none": "Положите прошивку в папку 'firmware' или нажмите Скачать"},
    "tr": {"info": "ℹ  Nasıl yapılır", "close": "Kapat",
           "guide_title": "Adım adım kılavuz",
           "guide_common": "Her işlem aynı şekilde başlar",
           "guide_for": "Adımlar: ",
           "guide_tip": "İpucu: araç her zaman önce tam yedek alır ve her yazmayı doğrular. Bir şey "
                        "ters görünürse dur ve yedekten geri dön.",
           "f_security": "Wi-Fi güvenliği:",
           "sec_wpa2": "WPA2 (en uyumlu)", "sec_wpa2wpa3": "WPA2 + WPA3",
           "sec_wpa3": "Yalnızca WPA3",
           "fw_get": "⬇ Firmware indir", "fw_ready": "Firmware hazır",
           "fw_none": "Firmware'i 'firmware' klasörüne koyun ya da İndir'e basın"},
}
for _l in LANGS:
    STR[_l].update(_EXTRA[_l])


# ----- the step lists (per target) -------------------------------------------
GUIDE = {
    "en": {
        "common": [
            "Connect the router to this PC with an Ethernet cable into a LAN port, and power it on.",
            "Pick the wired adapter at the top, then press “Detect device” to see what it runs now.",
        ],
        "keenetic": [
            "Choose “Convert to KeeneticOS 5.2.2”.",
            "In “Firmware files”, select your KeeneticOS 5.2.2 base image (16 MB). For a stock unit "
            "that was never Keenetic, also select a provisioning env file.",
            "In “Settings”, set the Wi-Fi name (SSID), Wi-Fi password, hostname and channel (1/6/11), "
            "and a new admin password. For a stock unit, also fill the stock router password.",
            "Press START. The tool makes a backup, builds a per-unit image, writes it, waits for "
            "KeeneticOS and applies your settings over the CLI.",
            "If the unit is NOT stock, it will ask you to enter Breed by hand: unplug, hold RESET, "
            "power on and keep holding ~5–8 s until the LED blinks, then release.",
            "When it says DONE, press “Finish & restore my internet”.",
        ],
        "padavan": [
            "Choose “Convert to Padavan”.",
            "In “Firmware files”, select your Padavan image.",
            "Press START. The tool backs up and writes Padavan, keeping the bootloader and the unit’s EEPROM.",
            "Finish the setup in Padavan’s own web page, then press “Finish & restore my internet”.",
        ],
        "rollback": [
            "Choose “Roll back / restore a full backup”.",
            "Select a 16 MB backup to restore (the unit’s own earlier backup is safest).",
            "Tick “remove Breed too” only if you want the pure original bootloader back.",
            "Press START. A safety backup is taken first, then the image is written. Then “Finish”.",
        ],
        "configure": [
            "Choose “Configure an existing KeeneticOS unit”.",
            "In “Settings”, set SSID, Wi-Fi password, hostname, channel and mode, and enter the "
            "unit’s current admin password.",
            "Press START. Settings are applied over the CLI (works even if the web is blocked).",
            "Press “Finish & restore my internet”.",
        ],
        "backup": [
            "Choose “Just take a full backup”.",
            "Press START. If needed, enter Breed by hand (unplug, hold RESET, power on).",
            "The 16 MB backup is saved in the output folder (button “Open output folder”).",
        ],
        "breed": [
            "Choose “Install Breed only (advanced)”. Use this only on a STOCK Xiaomi.",
            "Enter the stock router password in “Settings”.",
            "Press START. The tool roots the unit over the network and writes Breed, then boots into Breed.",
            "You can then use Backup or Convert actions.",
        ],
    },
    "ru": {
        "common": [
            "Подключите роутер к этому ПК кабелем Ethernet в порт LAN и включите питание.",
            "Выберите проводной адаптер вверху и нажмите «Определить устройство», чтобы увидеть текущую прошивку.",
        ],
        "keenetic": [
            "Выберите «Перейти на KeeneticOS 5.2.2».",
            "В «Файлы прошивки» выберите базовый образ KeeneticOS 5.2.2 (16 МБ). Для стока, никогда не "
            "бывшего Keenetic, также выберите файл env.",
            "В «Настройки» задайте имя Wi-Fi (SSID), пароль Wi-Fi, имя устройства и канал (1/6/11), а "
            "также новый пароль администратора. Для стока заполните и пароль стокового роутера.",
            "Нажмите СТАРТ. Программа делает бэкап, собирает индивидуальный образ, записывает его, ждёт "
            "KeeneticOS и применяет настройки через CLI.",
            "Если устройство НЕ стоковое, вас попросят войти в Breed вручную: отключите питание, зажмите "
            "RESET, включите питание и держите ~5–8 с, пока не замигает светодиод, затем отпустите.",
            "Когда появится DONE, нажмите «Завершить и вернуть мой интернет».",
        ],
        "padavan": [
            "Выберите «Перейти на Padavan».",
            "В «Файлы прошивки» выберите образ Padavan.",
            "Нажмите СТАРТ. Программа делает бэкап и записывает Padavan, сохраняя загрузчик и EEPROM устройства.",
            "Завершите настройку в веб-интерфейсе Padavan, затем нажмите «Завершить и вернуть мой интернет».",
        ],
        "rollback": [
            "Выберите «Откат / восстановить полный бэкап».",
            "Выберите бэкап 16 МБ для восстановления (собственный бэкап устройства безопаснее всего).",
            "Отметьте «удалить и Breed» только если нужен чистый оригинальный загрузчик.",
            "Нажмите СТАРТ. Сначала делается резервный бэкап, затем пишется образ. Потом «Завершить».",
        ],
        "configure": [
            "Выберите «Настроить существующий KeeneticOS».",
            "В «Настройки» задайте SSID, пароль Wi-Fi, имя, канал и режим, и введите текущий пароль "
            "администратора устройства.",
            "Нажмите СТАРТ. Настройки применяются через CLI (работает, даже если веб закрыт).",
            "Нажмите «Завершить и вернуть мой интернет».",
        ],
        "backup": [
            "Выберите «Просто сделать полный бэкап».",
            "Нажмите СТАРТ. При необходимости войдите в Breed вручную (отключите питание, зажмите RESET, включите).",
            "Бэкап 16 МБ сохраняется в папке результатов (кнопка «Открыть папку результатов»).",
        ],
        "breed": [
            "Выберите «Только установить Breed». Только для СТОКОВОГО Xiaomi.",
            "Введите пароль стокового роутера в «Настройки».",
            "Нажмите СТАРТ. Программа рутует устройство по сети и пишет Breed, затем загружается в Breed.",
            "После этого можно использовать Бэкап или действия перехода.",
        ],
    },
    "tr": {
        "common": [
            "Router'ı bu PC'ye bir LAN portundan Ethernet kablosuyla bağla ve güç ver.",
            "Üstten kablolu adaptörü seç, sonra şu an ne çalıştığını görmek için “Cihazı algıla”ya bas.",
        ],
        "keenetic": [
            "“KeeneticOS 5.2.2'ye dönüştür”ü seç.",
            "“Firmware dosyaları”nda KeeneticOS 5.2.2 temel imajını (16 MB) seç. Hiç Keenetic olmamış "
            "stok cihaz için ayrıca bir env dosyası da seç.",
            "“Ayarlar”da Wi-Fi adı (SSID), Wi-Fi şifresi, cihaz adı ve kanalı (1/6/11) ile yeni bir "
            "admin şifresi gir. Stok cihazsa “Stok router şifresi”ni de doldur.",
            "BAŞLAT'a bas. Araç yedek alır, per-unit imaj oluşturur, yazar, KeeneticOS'u bekler ve "
            "ayarlarını CLI üzerinden uygular.",
            "Cihaz STOK DEĞİLSE, Breed'e elle girmen istenir: fişi çek, RESET'e bas, güç ver ve LED "
            "yanıp sönene kadar ~5–8 sn basılı tut, sonra bırak.",
            "DONE yazınca “Bitir ve internetimi geri getir”e bas.",
        ],
        "padavan": [
            "“Padavan'a dönüştür”ü seç.",
            "“Firmware dosyaları”nda Padavan imajını seç.",
            "BAŞLAT'a bas. Araç yedekler ve Padavan'ı yazar; bootloader ve cihazın EEPROM'u korunur.",
            "Kurulumu Padavan'ın kendi web sayfasında bitir, sonra “Bitir ve internetimi geri getir”e bas.",
        ],
        "rollback": [
            "“Geri dön / tam yedek geri yükle”yi seç.",
            "Geri yüklenecek 16 MB yedeği seç (en güvenlisi cihazın kendi eski yedeğidir).",
            "Yalnızca saf orijinal bootloader'ı geri istiyorsan “Breed'i de kaldır”ı işaretle.",
            "BAŞLAT'a bas. Önce güvenlik yedeği alınır, sonra imaj yazılır. Sonra “Bitir”.",
        ],
        "configure": [
            "“Mevcut KeeneticOS cihazını yapılandır”ı seç.",
            "“Ayarlar”da SSID, Wi-Fi şifresi, cihaz adı, kanal ve modu ayarla ve cihazın mevcut admin "
            "şifresini gir.",
            "BAŞLAT'a bas. Ayarlar CLI üzerinden uygulanır (web kapalı olsa bile çalışır).",
            "“Bitir ve internetimi geri getir”e bas.",
        ],
        "backup": [
            "“Sadece tam yedek al”ı seç.",
            "BAŞLAT'a bas. Gerekirse Breed'e elle gir (fişi çek, RESET basılı, güç ver).",
            "16 MB yedek çıktı klasörüne kaydedilir (“Çıktı klasörünü aç” düğmesi).",
        ],
        "breed": [
            "“Sadece Breed kur (ileri düzey)”i seç. Yalnızca STOK Xiaomi'de kullan.",
            "“Ayarlar”da stok router şifresini gir.",
            "BAŞLAT'a bas. Araç cihazı ağdan rootlar ve Breed yazar, sonra Breed'e girer.",
            "Sonra Yedek al veya Dönüştür işlemlerini kullanabilirsin.",
        ],
    },
}


def guide(lang, target):
    g = GUIDE.get(lang, GUIDE["en"])
    return g.get("common", []), g.get(target, [])


def tr(lang, key):
    return STR.get(lang, STR["en"]).get(key, STR["en"].get(key, key))
