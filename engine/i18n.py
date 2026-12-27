# UI translations for Xiaomi Flash Studio: English / Russian / Turkish.
# Keep keys identical across languages; tr() falls back to English.

LANGS = ["en", "ru", "tr"]
LANG_NAMES = {"en": "English", "ru": "Русский", "tr": "Türkçe"}

STR = {
    "en": {
        "subtitle": "Flash Xiaomi MT7628 routers · 4C / 4A: KeeneticOS · Padavan · back to stock",
        "language": "Language",
        "sec_adapter": "1 · Wired adapter (cable to the router)",
        "refresh": "Refresh",
        "nic_test": "Test NICs",
        "detect": "Detect device",
        "nic_ok": "router on cable",
        "nic_wifi": "Wi-Fi only!",
        "nic_none": "router not found",
        "nic_found_wired": "Router found on the cable: {name} (reaches {ip}). This "
                           "adapter is now selected — safe to flash.",
        "nic_only_wifi": "The router answers only over Wi-Fi ({ip}), not on a cable. "
                         "Flashing over Wi-Fi is NOT allowed — a dropped link mid-"
                         "write bricks the device. Plug an Ethernet cable from this "
                         "PC into the router's LAN port, then test again.",
        "nic_none_msg": "No adapter can reach the router (192.168.1.1 / "
                        "192.168.31.1). Check the cable and that the router is on.",
        "nic_block_wifi": "Blocked: the router is reachable only over Wi-Fi. Connect "
                          "a cable to the router's LAN port before flashing.",
        "nic_no_link": "The selected adapter has no link (no cable). Plug the "
                       "Ethernet cable into the router's LAN port and try again.",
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
        "fw_env": "Provisioning env (optional, stock-only):",
        "fw_pad": "Padavan image:",
        "fw_backup": "Backup, or a stock image to restore:",
        "browse": "Browse",
        "sec_stok": "Stock router access",
        "stok_hint": "Only needed when the device is STILL on stock Xiaomi firmware (used to root it before flashing). A just-reset router has no password until you finish its Mi WiFi setup at 192.168.31.1.",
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
        "running": "WORKING…",
        "finish": "Finish & restore my internet",
        "open_out": "Open output folder",
        "help": "Help (PDF)",
        "log": "Log",
        "clear_log": "\U0001F9F9 Clear log",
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
        "s_padavan": "Padavan", "s_openwrt": "OpenWrt",
        "s_ghost": "Ghost (needs recovery)", "s_unknown": "unknown",
        "supported": "supported", "unsupported": "UNSUPPORTED model",
    },
    "ru": {
        "subtitle": "Прошивка роутеров Xiaomi MT7628 · 4C / 4A: KeeneticOS · Padavan · откат на сток",
        "language": "Язык",
        "sec_adapter": "1 · Проводной адаптер (кабель к роутеру)",
        "refresh": "Обновить",
        "nic_test": "Проверить адаптеры",
        "detect": "Определить устройство",
        "nic_ok": "роутер по кабелю",
        "nic_wifi": "только Wi-Fi!",
        "nic_none": "роутер не найден",
        "nic_found_wired": "Роутер найден по кабелю: {name} (доступен {ip}). Этот "
                           "адаптер выбран — можно прошивать.",
        "nic_only_wifi": "Роутер отвечает только по Wi-Fi ({ip}), не по кабелю. "
                         "Прошивка по Wi-Fi ЗАПРЕЩЕНА — обрыв связи во время записи "
                         "превратит устройство в кирпич. Подключите кабель Ethernet "
                         "от этого ПК в LAN-порт роутера и проверьте снова.",
        "nic_none_msg": "Ни один адаптер не видит роутер (192.168.1.1 / "
                        "192.168.31.1). Проверьте кабель и что роутер включён.",
        "nic_block_wifi": "Запрещено: роутер доступен только по Wi-Fi. Подключите "
                          "кабель в LAN-порт роутера перед прошивкой.",
        "nic_no_link": "У выбранного адаптера нет линка (нет кабеля). Вставьте "
                       "кабель Ethernet в LAN-порт роутера и повторите.",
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
        "fw_env": "Env-блок (необязательно, только сток):",
        "fw_pad": "Образ Padavan:",
        "fw_backup": "Бэкап или сток-образ для восстановления:",
        "browse": "Обзор",
        "sec_stok": "Доступ к стоковому роутеру",
        "stok_hint": "Нужен, только если устройство ЕЩЁ на стоковой прошивке Xiaomi (для рута перед прошивкой). У только что сброшенного роутера пароля нет, пока не завершите настройку Mi WiFi на 192.168.31.1.",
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
        "running": "ВЫПОЛНЯЕТСЯ…",
        "finish": "Завершить и вернуть мой интернет",
        "open_out": "Открыть папку результатов",
        "help": "Справка (PDF)",
        "log": "Журнал",
        "clear_log": "\U0001F9F9 Очистить",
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
        "s_padavan": "Padavan", "s_openwrt": "OpenWrt",
        "s_ghost": "Ghost (нужно восстановление)", "s_unknown": "неизвестно",
        "supported": "поддерживается", "unsupported": "модель НЕ поддерживается",
    },
    "tr": {
        "subtitle": "Xiaomi MT7628 router'larını flash'la · 4C / 4A: KeeneticOS · Padavan · stoka geri",
        "language": "Dil",
        "sec_adapter": "1 · Kablolu adaptör (router'a giden kablo)",
        "refresh": "Yenile",
        "nic_test": "Adaptörleri test et",
        "detect": "Cihazı algıla",
        "nic_ok": "router kabloda",
        "nic_wifi": "sadece Wi-Fi!",
        "nic_none": "router bulunamadı",
        "nic_found_wired": "Router kabloda bulundu: {name} ({ip} erişiliyor). Bu "
                           "adaptör seçildi — flash için güvenli.",
        "nic_only_wifi": "Router yalnızca Wi-Fi'dan görünüyor ({ip}), kablodan değil. "
                         "Wi-Fi üzerinden flash YAPILAMAZ — yazma sırasında bağlantı "
                         "kopunca cihaz tuğla olur. Bu bilgisayardan router'ın LAN "
                         "portuna bir Ethernet kablosu tak, sonra tekrar test et.",
        "nic_none_msg": "Hiçbir adaptör router'a erişemiyor (192.168.1.1 / "
                        "192.168.31.1). Kabloyu ve router'ın açık olduğunu kontrol et.",
        "nic_block_wifi": "Engellendi: router yalnızca Wi-Fi'dan erişilebiliyor. "
                          "Flash'tan önce router'ın LAN portuna kablo tak.",
        "nic_no_link": "Seçili adaptörde link yok (kablo takılı değil). Ethernet "
                       "kablosunu router'ın LAN portuna tak ve tekrar dene.",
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
        "fw_env": "Env bloğu (opsiyonel, sadece stok):",
        "fw_pad": "Padavan imajı:",
        "fw_backup": "Yedek, ya da geri yüklenecek stok imaj:",
        "browse": "Gözat",
        "sec_stok": "Stok router erişimi",
        "stok_hint": "Yalnızca cihaz HÂLÂ stok Xiaomi yazılımındayken gerekir (flash öncesi root için). Yeni sıfırlanmış router'da, 192.168.31.1'de Mi WiFi kurulumunu bitirene kadar şifre yoktur.",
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
        "running": "ÇALIŞIYOR…",
        "finish": "Bitir ve internetimi geri getir",
        "open_out": "Çıktı klasörünü aç",
        "help": "Yardım (PDF)",
        "log": "Günlük",
        "clear_log": "\U0001F9F9 Temizle",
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
        "s_padavan": "Padavan", "s_openwrt": "OpenWrt",
        "s_ghost": "Ghost (kurtarma gerekli)", "s_unknown": "bilinmeyen",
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
           "guide_pdf": "📄  Open PDF manual",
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
           "guide_pdf": "📄  Открыть PDF-руководство",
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
           "guide_pdf": "📄  PDF kılavuzu aç",
           "f_security": "Wi-Fi güvenliği:",
           "sec_wpa2": "WPA2 (en uyumlu)", "sec_wpa2wpa3": "WPA2 + WPA3",
           "sec_wpa3": "Yalnızca WPA3",
           "fw_get": "⬇ Firmware indir", "fw_ready": "Firmware hazır",
           "fw_none": "Firmware'i 'firmware' klasörüne koyun ya da İndir'e basın"},
}
for _l in LANGS:
    STR[_l].update(_EXTRA[_l])


# ----- strings for batch mode, backup manager, verification, model check -----
_EXTRA2 = {
    "en": {
        "backups": "🗄 Backups", "batch": "⧉ Batch", "verify": "✓ Verify",
        # backup manager
        "bm_title": "Backup manager",
        "bm_intro": "Full 16 MB backups this tool has made. The safest rollback is "
                    "a unit's own backup — match the device MAC.",
        "bm_none": "No backups yet. Use “Take a backup now”.",
        "bm_restore": "Restore selected", "bm_delete": "Delete",
        "bm_openfolder": "Open folder", "bm_backupnow": "Take a backup now",
        "bm_refresh": "Refresh",
        "bm_c_file": "File", "bm_c_mac": "Device MAC", "bm_c_size": "Size",
        "bm_c_type": "Type", "bm_c_date": "Date",
        "bm_pick": "Select a backup in the list first.",
        "bm_mac_unknown": "unknown",
        # batch
        "ba_title": "Batch — flash several units to KeeneticOS",
        "ba_intro": "Flash routers one after another, each with its own hostname and "
                    "channel but the same Wi-Fi. Connect them one at a time.",
        "ba_add": "+ Add unit", "ba_remove": "Remove",
        "ba_c_name": "Hostname", "ba_c_chan": "Channel", "ba_c_mode": "Mode",
        "ba_c_status": "Status",
        "ba_shared": "Shared from the main window: SSID, Wi-Fi password, security "
                     "and the KeeneticOS image.",
        "ba_run": "Run batch", "ba_stop": "Stop", "ba_continue": "Continue",
        "ba_skip": "Skip this one",
        "ba_connect": "Connect unit {n} “{name}” (channel {ch}) now, power it on, "
                      "then press Continue.",
        "ba_done": "Batch finished: {ok} ok, {fail} failed.",
        "ba_need_image": "Select the KeeneticOS image in the main window first.",
        "ba_need_wifi": "Fill the Wi-Fi name and password in the main window first.",
        "ba_need_rows": "Add at least one unit.",
        "ba_st_wait": "waiting", "ba_st_run": "flashing…", "ba_st_ok": "✓ done",
        "ba_st_fail": "✗ failed", "ba_st_skip": "skipped",
        # verify
        "vf_title": "Verification", "vf_running": "Checking the device…",
        "vf_pass": "All checks passed", "vf_fail": "Some checks need a look",
        # model safety
        "ms_title": "Model check", "ms_block_t": "Cannot flash",
        "ms_proceed": "I'm sure — continue", "ms_cancel": "Cancel",
        # manual Breed entry
        "breed_title": "Enter Breed by hand",
        "breed_intro": "This device already has a system, so Breed can't be installed "
                       "over the network. Put the router into Breed by hand:",
        "breed_s1": "Unplug the router's power.",
        "breed_s2": "Press and hold the RESET button.",
        "breed_s3": "While still holding RESET, plug the power back in.",
        "breed_s4": "Keep holding ~5–8 s until the LED blinks, then release.",
        "breed_note": "Keep the LAN cable to the PC connected. When the LED blinks, "
                      "press Continue — the app will wait for Breed at 192.168.1.1.",
        "breed_continue": "Continue", "breed_cancel": "Cancel",
        "breed_reset": "RESET", "breed_power": "Power",
        "fr_title": "Couldn't log in — reset the router",
        "fr_intro": "This router already has an admin password and none of the ones "
                    "entered matched. You have two choices:",
        "fr_s1": "If you know the router's current admin password, type it in the "
                 "«Stock router password» field and run it again.",
        "fr_s2": "If you don't know it, factory-reset the router: with the power ON, "
                 "press and hold RESET for about 10 seconds until it reboots, then let go.",
        "fr_s3": "After the reset the router has no password — run Convert again and "
                 "it will configure cleanly.",
        "fr_note": "Your settings were not applied this time. Nothing was damaged — "
                   "the router is on KeeneticOS and waiting.",
        "fr_ok": "Got it",
        "frs_title": "Couldn't log in — the stock router",
        "frs_intro": "The stock Xiaomi router refused the password. Usually one of two things: the password is wrong, or the router's first-time setup was never finished (a brand-new or just-reset router has NO password until you do).",
        "frs_s1": "Know the router's web password? Type it in «Stock router access» above and press START again.",
        "frs_s2": "Brand-new or just-reset? Open http://192.168.31.1 in a browser (or the Mi WiFi app), finish the quick setup and SET an admin password — then type that password above. Rooting needs a password; there is none until setup is done.",
        "frs_s3": "Forgot the password? Factory-reset: with the power ON, hold RESET ~10 s until the light blinks, release. Then do step 2 (finish setup + set a password).",
    },
    "ru": {
        "backups": "🗄 Бэкапы", "batch": "⧉ Пакет", "verify": "✓ Проверить",
        "bm_title": "Менеджер бэкапов",
        "bm_intro": "Полные бэкапы 16 МБ, сделанные программой. Самый безопасный "
                    "откат — собственный бэкап устройства (сверьте MAC).",
        "bm_none": "Бэкапов пока нет. Нажмите «Сделать бэкап сейчас».",
        "bm_restore": "Восстановить выбранный", "bm_delete": "Удалить",
        "bm_openfolder": "Открыть папку", "bm_backupnow": "Сделать бэкап сейчас",
        "bm_refresh": "Обновить",
        "bm_c_file": "Файл", "bm_c_mac": "MAC устройства", "bm_c_size": "Размер",
        "bm_c_type": "Тип", "bm_c_date": "Дата",
        "bm_pick": "Сначала выберите бэкап в списке.",
        "bm_mac_unknown": "неизвестно",
        "ba_title": "Пакет — прошить несколько устройств на KeeneticOS",
        "ba_intro": "Прошивайте роутеры один за другим: у каждого своё имя и канал, "
                    "но общий Wi-Fi. Подключайте по одному.",
        "ba_add": "+ Добавить устройство", "ba_remove": "Удалить",
        "ba_c_name": "Имя", "ba_c_chan": "Канал", "ba_c_mode": "Режим",
        "ba_c_status": "Статус",
        "ba_shared": "Из главного окна: SSID, пароль Wi-Fi, защита и образ KeeneticOS.",
        "ba_run": "Запустить пакет", "ba_stop": "Остановить",
        "ba_continue": "Продолжить", "ba_skip": "Пропустить это",
        "ba_connect": "Подключите устройство {n} «{name}» (канал {ch}), включите "
                      "питание и нажмите «Продолжить».",
        "ba_done": "Пакет завершён: {ok} ок, {fail} с ошибкой.",
        "ba_need_image": "Сначала выберите образ KeeneticOS в главном окне.",
        "ba_need_wifi": "Сначала заполните имя и пароль Wi-Fi в главном окне.",
        "ba_need_rows": "Добавьте хотя бы одно устройство.",
        "ba_st_wait": "ожидание", "ba_st_run": "прошивка…", "ba_st_ok": "✓ готово",
        "ba_st_fail": "✗ ошибка", "ba_st_skip": "пропущено",
        "vf_title": "Проверка", "vf_running": "Проверка устройства…",
        "vf_pass": "Все проверки пройдены", "vf_fail": "Некоторые проверки требуют внимания",
        "ms_title": "Проверка модели", "ms_block_t": "Нельзя прошивать",
        "ms_proceed": "Уверен — продолжить", "ms_cancel": "Отмена",
        "breed_title": "Войдите в Breed вручную",
        "breed_intro": "На устройстве уже есть система, поэтому Breed нельзя установить "
                       "по сети. Введите роутер в Breed вручную:",
        "breed_s1": "Отключите питание роутера.",
        "breed_s2": "Нажмите и держите кнопку RESET.",
        "breed_s3": "Удерживая RESET, снова подключите питание.",
        "breed_s4": "Держите ~5–8 с, пока светодиод не замигает, затем отпустите.",
        "breed_note": "Кабель LAN к ПК оставьте подключённым. Когда светодиод замигает, "
                      "нажмите «Продолжить» — программа будет ждать Breed на 192.168.1.1.",
        "breed_continue": "Продолжить", "breed_cancel": "Отмена",
        "breed_reset": "RESET", "breed_power": "Питание",
        "fr_title": "Не удалось войти — сбросьте роутер",
        "fr_intro": "На этом роутере уже есть пароль администратора, и ни один из "
                    "введённых не подошёл. Есть два пути:",
        "fr_s1": "Если вы знаете текущий пароль администратора, впишите его в поле "
                 "«Пароль стокового роутера» и запустите снова.",
        "fr_s2": "Если не знаете — сбросьте роутер к заводским: при включённом питании "
                 "зажмите RESET примерно на 10 секунд, пока он не перезагрузится, "
                 "затем отпустите.",
        "fr_s3": "После сброса у роутера нет пароля — запустите «Конвертировать» снова, "
                 "и он настроится начисто.",
        "fr_note": "Настройки в этот раз не применены. Ничего не повреждено — роутер "
                   "на KeeneticOS и ждёт.",
        "fr_ok": "Понятно",
        "frs_title": "Не удалось войти — стоковый роутер",
        "frs_intro": "Стоковый роутер Xiaomi отклонил пароль. Обычно причины две: пароль неверный или первичная настройка роутера не завершена (у нового или сброшенного роутера пароля нет, пока её не сделать).",
        "frs_s1": "Знаете веб-пароль роутера? Впишите его в «Доступ к стоковому роутеру» выше и снова нажмите START.",
        "frs_s2": "Новый или только что сброшенный? Откройте http://192.168.31.1 в браузере (или приложение Mi WiFi), завершите быструю настройку и ЗАДАЙТЕ пароль администратора — затем впишите его выше. Для рута нужен пароль; без настройки его нет.",
        "frs_s3": "Забыли пароль? Сброс: при включённом питании держите RESET ~10 с до мигания, отпустите. Затем шаг 2 (настройка + пароль).",
    },
    "tr": {
        "backups": "🗄 Yedekler", "batch": "⧉ Toplu", "verify": "✓ Doğrula",
        "bm_title": "Yedek yöneticisi",
        "bm_intro": "Bu aracın aldığı tam 16 MB yedekler. En güvenli geri dönüş "
                    "cihazın kendi yedeğidir — cihaz MAC'ini eşleştir.",
        "bm_none": "Henüz yedek yok. “Şimdi yedek al”ı kullan.",
        "bm_restore": "Seçileni geri yükle", "bm_delete": "Sil",
        "bm_openfolder": "Klasörü aç", "bm_backupnow": "Şimdi yedek al",
        "bm_refresh": "Yenile",
        "bm_c_file": "Dosya", "bm_c_mac": "Cihaz MAC", "bm_c_size": "Boyut",
        "bm_c_type": "Tür", "bm_c_date": "Tarih",
        "bm_pick": "Önce listeden bir yedek seç.",
        "bm_mac_unknown": "bilinmiyor",
        "ba_title": "Toplu — birkaç cihazı KeeneticOS'a flash'la",
        "ba_intro": "Router'ları arka arkaya flash'la: her birinin kendi cihaz adı "
                    "ve kanalı olur ama Wi-Fi ortaktır. Teker teker bağla.",
        "ba_add": "+ Cihaz ekle", "ba_remove": "Kaldır",
        "ba_c_name": "Cihaz adı", "ba_c_chan": "Kanal", "ba_c_mode": "Mod",
        "ba_c_status": "Durum",
        "ba_shared": "Ana pencereden ortak: SSID, Wi-Fi şifresi, güvenlik ve "
                     "KeeneticOS imajı.",
        "ba_run": "Toplu çalıştır", "ba_stop": "Durdur", "ba_continue": "Devam et",
        "ba_skip": "Bunu atla",
        "ba_connect": "{n}. cihazı “{name}” (kanal {ch}) şimdi bağla, güç ver ve "
                      "Devam'a bas.",
        "ba_done": "Toplu bitti: {ok} tamam, {fail} başarısız.",
        "ba_need_image": "Önce ana pencerede KeeneticOS imajını seç.",
        "ba_need_wifi": "Önce ana pencerede Wi-Fi adı ve şifresini doldur.",
        "ba_need_rows": "En az bir cihaz ekle.",
        "ba_st_wait": "bekliyor", "ba_st_run": "flash'lanıyor…", "ba_st_ok": "✓ bitti",
        "ba_st_fail": "✗ başarısız", "ba_st_skip": "atlandı",
        "vf_title": "Doğrulama", "vf_running": "Cihaz kontrol ediliyor…",
        "vf_pass": "Tüm kontroller geçti", "vf_fail": "Bazı kontroller gözden geçirilmeli",
        "ms_title": "Model kontrolü", "ms_block_t": "Flash edilemez",
        "ms_proceed": "Eminim — devam et", "ms_cancel": "İptal",
        "breed_title": "Breed'e elle gir",
        "breed_intro": "Bu cihazda zaten bir sistem var, bu yüzden Breed ağ üzerinden "
                       "kurulamaz. Router'ı elle Breed'e sok:",
        "breed_s1": "Router'ın gücünü çek (fişten çıkar).",
        "breed_s2": "RESET düğmesine bas ve basılı tut.",
        "breed_s3": "RESET'i tutmaya devam ederken gücü yeniden ver.",
        "breed_s4": "LED yanıp sönene kadar ~5–8 sn tut, sonra bırak.",
        "breed_note": "PC'ye giden LAN kablosu takılı kalsın. LED yanıp sönünce "
                      "«Devam»a bas — program Breed'i 192.168.1.1'de bekleyecek.",
        "breed_continue": "Devam", "breed_cancel": "İptal",
        "breed_reset": "RESET", "breed_power": "Güç",
        "fr_title": "Giriş yapılamadı — router'ı sıfırla",
        "fr_intro": "Bu router'da zaten bir admin şifresi var ve girilenlerin hiçbiri "
                    "tutmadı. İki seçeneğin var:",
        "fr_s1": "Router'ın mevcut admin şifresini biliyorsan «Stok router şifresi» "
                 "alanına yaz ve tekrar çalıştır.",
        "fr_s2": "Bilmiyorsan router'ı fabrika ayarına döndür: güç AÇIKKEN RESET'e "
                 "yaklaşık 10 saniye bas ve cihaz yeniden başlayana kadar tut, sonra bırak.",
        "fr_s3": "Sıfırlamadan sonra router'ın şifresi olmaz — «Dönüştür»ü tekrar "
                 "çalıştır, temiz şekilde yapılandırır.",
        "fr_note": "Ayarlar bu sefer uygulanmadı. Hiçbir şey zarar görmedi — router "
                   "KeeneticOS'ta ve bekliyor.",
        "fr_ok": "Anladım",
        "frs_title": "Giriş yapılamadı — stok router",
        "frs_intro": "Stok Xiaomi router şifreyi reddetti. Genelde iki sebepten: şifre yanlış ya da router'ın ilk kurulumu hiç bitirilmemiş (yeni ya da yeni sıfırlanmış router'da, kurulum bitene kadar şifre YOKTUR).",
        "frs_s1": "Router'ın web şifresini biliyor musun? Yukarıdaki «Stok router erişimi» alanına yaz ve tekrar START'a bas.",
        "frs_s2": "Yeni ya da yeni sıfırlandıysa: tarayıcıda http://192.168.31.1 aç (ya da Mi WiFi uygulaması), hızlı kurulumu bitir ve bir admin şifresi BELİRLE — sonra o şifreyi yukarı yaz. Root için şifre gerekir; kurulum bitmeden şifre olmaz.",
        "frs_s3": "Şifreyi unuttun mu? Fabrika sıfırlama: güç AÇIKKEN RESET'e ~10 sn ışık yanıp sönene kadar bas, bırak. Sonra adım 2'yi yap (kurulum + şifre).",
    },
}
for _l in LANGS:
    STR[_l].update(_EXTRA2[_l])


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
        "batch": [
            "Fill the shared Wi-Fi name, password and security in the main window, and "
            "select the KeeneticOS image (it's bundled).",
            "Press “⧉ Batch”. Add one row per router with its own hostname, channel "
            "(1 / 6 / 11 so they don't overlap) and mode (access point for extra APs).",
            "Press “Run batch”. Connect the first router, power it on, press Continue.",
            "The tool flashes and configures it, verifies it, then asks you to connect "
            "the next one. Repeat until the list is done.",
            "When it finishes, press “Finish & restore my internet”.",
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
        "batch": [
            "В главном окне заполните общие имя Wi-Fi, пароль и защиту и выберите образ "
            "KeeneticOS (он в комплекте).",
            "Нажмите «⧉ Пакет». Добавьте строку на каждый роутер со своим именем, каналом "
            "(1 / 6 / 11, чтобы не пересекались) и режимом (точка доступа для доп. AP).",
            "Нажмите «Запустить пакет». Подключите первый роутер, включите, нажмите «Продолжить».",
            "Программа прошьёт и настроит его, проверит, затем попросит подключить следующий. "
            "Повторяйте, пока список не закончится.",
            "По завершении нажмите «Завершить и вернуть мой интернет».",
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
        "batch": [
            "Ana pencerede ortak Wi-Fi adı, şifre ve güvenliği doldur ve KeeneticOS "
            "imajını seç (yanında gelir).",
            "“⧉ Toplu”ya bas. Her router için bir satır ekle: kendi cihaz adı, kanalı "
            "(çakışmasın diye 1 / 6 / 11) ve modu (ek AP'ler için erişim noktası).",
            "“Toplu çalıştır”a bas. İlk router'ı bağla, güç ver, Devam'a bas.",
            "Araç onu flash'lar, yapılandırır, doğrular, sonra bir sonrakini bağlamanı "
            "ister. Liste bitene kadar tekrarla.",
            "Bitince “Bitir ve internetimi geri getir”e bas.",
        ],
    },
}


def guide(lang, target):
    g = GUIDE.get(lang, GUIDE["en"])
    return g.get("common", []), g.get(target, [])


def tr(lang, key):
    return STR.get(lang, STR["en"]).get(key, STR["en"].get(key, key))
