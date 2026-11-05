# Âm thanh — Anh Hùng Tam Quốc

Tạo bằng ElevenLabs API ngày 2026-11-05. Không chứa API key.

## Quy trình

- **SFX:** `POST /v1/sound-generation` (model mặc định của endpoint — header không trả tên model; hiện là `eleven_text_to_sound_v2`), `output_format=mp3_44100_128`, `prompt_influence` 0.6. Danh sách prompt: `tools/sfx-plan.json`, script: `tools/elevenlabs-sfx.mjs` (bỏ qua file đã có; `--force` để làm lại). Nhật ký từng lần gọi: `art/audio/source/sfx/_log.json`.
- **Nhạc:** `POST /v1/music` model `music_v1`, composition_plan 4 đoạn, ~100 s, `respect_sections_durations: true`, instrumental (negative: vocals/lyrics/choir/pop/EDM...). Plan: `tools/music-plans/*.json`, tool `../tools/elevenlabs-music.mjs`. Meta: `art/audio/source/music/*.meta.json`.
- **Xử lý** (`tools/process-audio.py`, ffmpeg): SFX cắt lặng đầu (-50 dB) và đuôi (-55 dB), fade 5 ms/30 ms, đưa về ≈ -16 LUFS (clip ngắn được lặp 4 lần khi đo), limiter trần ≈ -1.5 dBFS. Nhạc: model luôn tự kết/fade ở 4–14 s cuối dù đã cấm → cắt đoạn đuôi đó (khung 0.5 s thấp hơn trung vị >6 dB), rồi crossfade 4 s đuôi→đầu để lặp liền mạch, đưa về ≈ -20 LUFS. Xuất `.ogg` (Vorbis q5) + `.mp3` vào `client/assets/audio/`; mp3 gốc giữ ở `art/audio/source/`.
- Báo cáo độ to đo được: `art/audio/source/_processed.json`.

## Credit

- SFX: tổng header `character-cost` ≈ **245** (gồm 5 lần làm lại; lần lỗi 400 không tính).
- Nhạc: API không trả header chi phí, key không có quyền `user_read` nên không đọc được số dư. Ước tính theo lần đo trước trong repo (≈ 895 credit / 130 s): 6 bài × ~100 s ≈ **4 000+ credit** (ước lượng thô).

## SFX

| Tên | Dài gốc → sau xử lý (s) | Lần thử | Credit | LUFS sau | Prompt |
|---|---|---|---|---|---|
| `ui_click` | 0.8 → 0.24 | 2 | 4 | -16.0 | loud crisp wooden button click, single sharp wood block knock, clear and prominent, game UI sound |
| `ui_open` | 0.8 → 0.66 | 1 | 4 | -16.1 | quick paper scroll unrolling swoosh, ancient parchment opening, game menu panel open sound, short and clean |
| `ui_error` | 0.5 → 0.48 | 1 | 3 | -16.5 | short low dull wooden double knock error buzz, game UI denied sound, dry |
| `coin` | 0.7 → 0.37 | 1 | 4 | -16.0 | a few bright metal coins clinking together, gold pickup in a fantasy game, short sparkle, clean |
| `loot` | 0.7 → 0.6 | 1 | 4 | -16.4 | quick item pickup sound, cloth bag rustle with a soft bright chime, mobile RPG loot collect, short |
| `levelup` | 1.6 → 1.6 | 1 | 9 | -16.0 | triumphant level up sound, bright Chinese gong hit with rising guzheng glissando and sparkling chimes, mobile RPG, short |
| `quest_accept` | 1.0 → 0.96 | 1 | 5 | -16.0 | short positive quest accepted sound, brush stroke on paper and a soft wooden temple block plus a light chime, game UI |
| `quest_complete` | 1.5 → 1.48 | 1 | 8 | -16.0 | quest complete jingle, short ascending guzheng pluck phrase ending with a small bright gong, rewarding, mobile RPG |
| `sword_slash` | 0.5 → 0.31 | 1 | 3 | -16.0 | single fast heavy blade swing whoosh, Chinese guandao glaive slash through air, sharp and punchy, no impact |
| `whirlwind` | 1.0 → 1.0 | 1 | 5 | -16.0 | spinning heavy polearm whirlwind attack, two fast circular whooshes swirling around, powerful wind sweep, game skill |
| `dash` | 0.6 → 0.6 | 1 | 3 | -16.0 | fast warrior dash forward, quick air rush whoosh with armor rattle and a stomp, game skill, short |
| `shield_up` | 1.0 → 1.0 | 1 | 5 | -16.0 | defensive buff activation, deep metallic shield clang with a resonant protective shimmer hum, iron wall, game skill |
| `ground_quake` | 1.6 → 1.6 | 1 | 9 | -16.0 | massive ground slam earthquake, heavy weapon smashes the earth, deep boom, rocks cracking and debris, powerful rumble, game ultimate skill |
| `talisman_throw` | 0.6 → 0.6 | 1 | 3 | -17.6 | paper talisman thrown and flicking through air with a small magical whoosh and soft spark, Taoist spell cast, short |
| `fire_burst` | 1.3 → 1.28 | 1 | 7 | -16.0 | magic fire burst, flames whoosh and ignite into a roaring fireball explosion with crackling embers, game spell |
| `lightning` | 1.0 → 1.0 | 1 | 5 | -16.0 | sharp magical lightning bolt strike, loud electric crack and zap with a short thunder snap, game spell |
| `heal` | 1.3 → 0.85 | 1 | 7 | -16.0 | gentle healing spell, soft rising shimmering chimes and warm magical sparkle, restoration, game sound |
| `formation` | 1.8 → 1.76 | 1 | 10 | -16.0 | mystical magic circle formation activates, deep resonant hum with swirling ethereal wind and a low Chinese bell tone, arcane, game ultimate |
| `bow_shot` | 1.0 → 1.0 | 2 | 5 | -16.1 | loud bow string release twang and arrow whooshing away, clear archery shot, close perspective |
| `triple_shot` | 0.9 → 0.46 | 1 | 5 | -16.0 | three quick consecutive bow shots, three rapid bowstring twangs with arrow whooshes, archery skill |
| `arrow_volley` | 1.6 → 1.1 | 1 | 9 | -16.0 | volley of many arrows flying overhead and raining down, dense whistling arrows then rapid thuds into ground, archery skill |
| `eagle_buff` | 1.2 → 1.2 | 1 | 7 | -16.0 | hawk screech with a focusing magical power-up shimmer, sharp eagle cry and rising energy, game buff skill |
| `power_shot` | 1.2 → 1.2 | 1 | 7 | -16.0 | powerful charged arrow shot, heavy bowstring release with a sonic boom whoosh piercing through air, energy trail, game ultimate |
| `hit_flesh` | 0.5 → 0.34 | 2 | 3 | -17.6 | short punchy melee hit impact on body, blunt thud with a slight slash, game combat hit, dry |
| `hit_crit` | 0.6 → 0.6 | 1 | 3 | -16.0 | critical hit impact, heavy sharp slash hit with a metallic ring and punchy bass thump, game combat |
| `player_hurt` | 0.6 → 0.6 | 1 | 3 | -16.0 | young male warrior short pained grunt when hit, single 'ugh', game character hurt |
| `death` | 1.5 → 1.48 | 1 | 8 | -16.0 | game character death, a falling body thud on ground with a short descending somber tone, defeat |
| `monster_rabbit` | 0.5 → 0.48 | 1 | 3 | -16.0 | small cute wild rabbit squeak, short high pitched creature squeal, game critter |
| `monster_wolf` | 1.0 → 1.0 | 1 | 5 | -16.0 | grey wolf aggressive snarl and growl followed by a quick bite snap, game monster |
| `monster_bandit` | 0.7 → 0.68 | 1 | 4 | -16.0 | rough male bandit short aggressive grunt shout, single battle grunt, no words |
| `monster_yellow_turban` | 1.0 → 1.0 | 1 | 5 | -16.0 | angry male rebel soldier short war cry yell, ancient Chinese foot soldier battle shout, no clear words |
| `boss_slam` | 1.5 → 1.24 | 1 | 8 | -17.2 | giant boss heavy ground smash, huge weapon hits the ground with a massive deep boom and shockwave, rocks crumble |
| `boss_roar` | 2.0 → 2.0 | 1 | 11 | -16.0 | powerful angry warlord battle roar, deep male bellowing war cry with reverb, intimidating boss, no words |
| `footstep_grass` | 0.5 → 0.32 | 1 | 3 | -16.7 | single footstep on grass, soft crunchy leaf step, close, dry |
| `footstep_stone` | 0.5 → 0.43 | 1 | 3 | -23.5 | single footstep on stone pavement, cloth shoe on hard stone, close, dry |
| `horse_gallop` | 1.0 → 1.0 | 1 | 5 | -19.4 | horse galloping on dirt road, steady rhythmic hoof beats, continuous loop, no neigh |
| `mine_hit` | 1.0 → 1.0 | 2 | 5 | -16.0 | loud iron pickaxe hitting hard rock, sharp metallic clang with stone chips falling, mining sound, close and clear |
| `chop_wood` | 0.6 → 0.6 | 1 | 3 | -16.1 | single axe chop into a tree trunk, solid woody thunk with small wood splinters |
| `gather_herb` | 1.0 → 0.37 | 2 | 5 | -16.0 | close loud rustling of leaves and grass while pulling a plant out of soil, quick foliage rustle and small snap |
| `portal` | 1.5 → 1.48 | 1 | 8 | -16.0 | magical teleport portal whoosh, swirling airy energy rising then a soft shimmering pop, game travel |
| `forge_hammer` | 0.8 → 0.8 | 1 | 4 | -16.0 | blacksmith hammer striking hot metal on an anvil, two ringing clangs with a faint sizzle |
| `enhance_success` | 1.3 → 1.28 | 1 | 7 | -16.0 | item enhancement success, bright magical metallic shing with rising sparkling chimes and a small gong, rewarding, game |
| `enhance_fail` | 1.0 → 0.87 | 1 | 5 | -16.1 | item enhancement failure, dull metallic crack and a descending deflating magical tone, disappointing, game |

### Nên xem lại / làm lại

- `gather_herb`: 2 lần đều rất nhỏ (đỉnh ~-27 dBFS), sau chuẩn hoá còn 0.37 s và có thể lộ nhiễu nền — nên làm lại (prompt kiểu 'loud close foliage rustle', 1.0 s) hoặc ghép tay.
- `hit_flesh`: Lần 1 lỗi API (duration 0.4 < tối thiểu 0.5); lần 2 nhỏ (đỉnh -17 dBFS) và ngắn 0.34 s — nghe thử xem có đủ 'đã tay' không.
- `footstep_stone`: Quá nhọn đỉnh: bị limiter giữ ở ≈ -23.5 LUFS (nhỏ hơn mục tiêu) — chấp nhận được với tiếng bước chân (volume_db -8 trong audio.json).
- `ui_click`: Lần 1 gần như im lặng (đỉnh -38 dBFS) → làm lại với 0.8 s, OK. Sau cắt lặng còn 0.24 s.
- `mine_hit`: Lần 1 gần như im lặng → làm lại 1.0 s, OK.
- `bow_shot`: Lần 1 gần như im lặng → làm lại 1.0 s, OK.
- `player_hurt`: Giọng người do model tự chọn — kiểm tra có hợp nhân vật nữ không (nếu cần, tạo thêm bản nữ).

## Nhạc nền

| Tên | BPM / giọng | Gốc (s) | Cắt đuôi tại (s) | Bản lặp (s) | Lần thử | Phong cách chung |
|---|---|---|---|---|---|---|
| `login_theme` | 88 / A minor | 102.06 | 88.0 | 84.0 | 1 | epic heroic main theme, grand cinematic, Three Kingdoms heroes oath, big taiko drums, erhu and dizi heroic melody, guzheng, pipa, suona, majestic and emotional. Đoạn: Peach Garden 20s → Rising Heroes 28s → Oath of Brotherhood 32s → Calm Again 22s |
| `town_trac_quan` | 92 / D major pentatonic | 100.08 | 95.0 | 91.0 | 1 | calm warm bustling ancient market town, guzheng, dizi bamboo flute, pipa, light hand percussion, gentle and cheerful, peaceful daytime. Đoạn: Morning Market 22s → Street Melody 30s → Teahouse 26s → Return 22s |
| `field_forest` | 100 / G major pentatonic | 100.08 | 97.0 | 93.0 | 1 | peaceful adventurous journey, light and airy, peach blossom forest, dizi bamboo flute, guzheng, hulusi, light hand drums, flowing stream feeling. Đoạn: Into the Woods 20s → Wandering 30s → Stream 26s → Onward 24s |
| `hills_mine` | 84 / E minor pentatonic | 100.08 | 94.5 | 90.5 | 1 | tense mysterious exploration, rocky hills and dark mines, low erhu, guzheng tremolo, xiao bass flute, sparse low taiko and wood percussion, suspenseful but not combat. Đoạn: Shadows 22s → Bandit Trail 30s → Deep Shaft 24s → Watchful 24s |
| `yellow_turban_camp` | 96 / C minor | 100.08 | 96.0 | 92.0 | 1 | ominous rebel war camp, martial taiko war drums, low erhu, suona horn calls, dark and threatening, marching rhythm. Đoạn: Smoke and Banners 20s → March of Rebels 30s → Campfires 24s → War Drums 26s |
| `boss_battle` | 150 / D minor | 100.08 | 92.5 | 88.5 | 1 | intense epic boss battle, heavy taiko war drums, fast aggressive erhu, pipa rapid tremolo, suona battle horn, driving relentless energy, high tension. Đoạn: Clash 16s → Duel 30s → Fury 28s → Relentless 26s |

Chi tiết local styles từng đoạn: xem `tools/music-plans/<tên>.json`.

### Nên xem lại

- Chưa nghe kiểm tra có lẫn giọng hát hay không (đã cấm vocals/choir trong negative styles) — nghe qua `art/audio/preview.html`.
- `login_theme`: đoạn cuối (cao trào) to, đoạn mở rất nhẹ → điểm lặp là một lần 'hạ nhiệt' rõ rệt; hợp màn login nhưng nếu muốn liền hơn thì cắt bản lặp từ đoạn 'Rising Heroes'.
- `boss_battle` bị cắt đuôi sớm nhất (92.5 s) vì model tự kết bài; vòng lặp ~88 s.
- Model chọn nhạc cụ theo prompt — có thể pha synth pad / dây phương Tây; nếu nghe 'hiện đại' quá thì làm lại với seed khác.
