16:11 | khởi động | đọc brief + notes v3/v4/v4b, chép tools v4/v4b/v3 sang map_v5b/tools | ok | tiếp: viết terrain/decal 2 biome (osao_granary, ye_snow)
16:12 | prop | CREDIT: tờ prop Ô Sào 3×2 (nano) 3 + tờ prop Nghiệp tuyết 2×2 (nano) 3 = 6 | gọi gen nền | tiếp: terrain trong lúc chờ
16:12 | props_wuchao | gen xong rc=0 | có ảnh | tiếp: soát ảnh
16:13 | props_ye | gen xong rc=0 | có ảnh | tiếp: soát ảnh
16:13 | terrain | wuchao + ye_snow 512 ép §6, 2x2 soát mắt liền mép | ok | tiếp: soát tờ prop
16:13 | prop | soát tờ: Ô Sào đụn lương/đụn cháy/bao/rào ĐẠT nhìn thẳng; kho lương góc chéo (lệch) + xe lương chéo (bỏ). Nghiệp: thông/nhà/củi/đá tuyết ĐẠT | CREDIT: vẽ lại kho lương nhìn thẳng (nano) 3 | tiếp: decal trong lúc chờ
16:13 | props_wuchao_v2 | gen xong rc=0 | có ảnh | tiếp: soát ảnh
16:14 | decal | 8 decal 256 (wuchao ash/grain/scorch/torn_sack · ye_snow drift/footprints/ice/pine_twigs) | soát mắt, sửa dấu chân + cành thông to hơn | tiếp: cắt prop
16:16 | anim | prop_wuchao_grain_stack_burning_anim 6f (lửa script VIỀN #2A1A12 5 lớp trên đụn cháy nano) + prop_wuchao_smoke_anim 8f (khói đen viền) | ok, đáy 247 | tiếp: bộ tường ye (tuyết)
16:19 | tường ye | prop_wall_ye/_v/_corner + prop_gate_ye (đá tối hơn xuzhou, tuyết mặt đi/mũ châu mai/mái, biển 鄴 + cờ 袁, font LXGW OFL) + prop_ye_banner_vien_frozen | soát mắt ok | tiếp: §10 check.py
16:19 | §10 + chép | check.py: 0 màu ngoài §6, 0 magenta, 0 mảnh rời, đáy = ô−9 (trừ tường ye giữ hình học guangzong/xuzhou, có chủ đích); 0 trùng tên; chép 29 file 1x + sprites_entries.json 29 mục | ok | tiếp: preview + notes
16:19 | preview | preview_map_v5b.png (+_50pct): wuchao + ye_snow ghép góc thành/tường ngang/dọc/cổng, hero P1; bao lương đổi hồng -> nâu đất (remap §6) | ok | tiếp: notes.md
16:20 | giao | GIAO terrain_{wuchao,ye_snow}, decal_wuchao_{ash,grain,scorch,torn_sack}, decal_ye_snow_{drift,footprints,ice,pine_twigs}, prop_wuchao_{granary,grain_stack,grain_stack_burning(+_anim),grain_stack_burnt,sacks,shelter,fence,smoke(+_anim)}, prop_wall_ye/_v/_corner, prop_gate_ye, prop_ye_{pine,house,firewood,snow_rock,banner_vien_frozen} | 29 file 1x trong client/assets/sprites + sprites_entries.json 29 mục + notes.md | tiếp: hết
16:20 | V5 XONG | 2 biome wuchao + ye_snow xong, 0 tồn; credit thật 9/65 (3 nano); ảnh duyệt art/gd2/map_v5b/preview_map_v5b.png; AD xem: đụn cháy hơi nâu, mái tuyết sọc theo hàng ngói, tường ye = GĐ1 đổi màu + tuyết | tiếp: chờ luồng chính
