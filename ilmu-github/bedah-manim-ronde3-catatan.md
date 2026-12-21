# Catatan interim ronde 3
- utils/bezier.py PENUH kini: ekor display 3680-3818 (overlap s.d.3736 ronde2). proportions_along_bezier_curve_for_point: validasi shape, polinomial Bernstein per dimensi (choose), dimensi datar (semua term 0) dilewati, akar dibulatkan log10(1/round_to), akar real saja, irisan antar-dimensi reduce(intersect1d) — rawan bila semua dimensi datar (roots kosong -> reduce error), hasil proporsi 0..1. point_lies_on_bezier = len(roots)>0.
- scene/scene.py: Raw line_start=1600 kena 429 ronde3, TIDAK diulang (anti-retry). Ekor dari get_moving_mobjects tetap belum baris-per-baris.
- mobject/mobject.py PENUH kini (gabungan sesi lalu ±1000 sumber pertama + ronde2 0-657,1950-5064 + ronde3 5000-6738/6738). Ekor: arrange_in_grid (rows/cols implisit dari alignments/sizes, sqrt cols>rows, buff tuple (x,y) padahal docstring bilang (row,col) — inkonsistensi, flow_order 8 mapper, placeholder Mobject 0-size, alignment vektor row+col, Line dummy sbg kotak move_to, move_to start_pos di akhir), sort/shuffle/invert + alias *_submobjects, align_data=null_point_align+align_submobjects+align_points rekursi, align_submobjects pad dgn add_n_more (repeat_indices/split_factors, salinan fade(1)), null_point_align push_self_into_submobjects, interpolate=path_func(points)+interpolate_color (NotImplemented dasar), become=align_data skip_point + salin points + interpolate_color(alpha1), match_points abaikan copy_submobjects & strict=False, set_z_index rekursi submobjects saja, Group, _AnimationBuilder (generate_target di init, anim_args sekali sebelum method, override tak bisa chaining, build=_MethodAnimation+setattr anim_args), _UpdaterBuilder (.always method->updater lambda call_updater), override_animate decorator tempel _override_animate.
- mobject/opengl/opengl_mobject.py PENUH kini (0-665+5400-5977 ronde2; 650-5518+5960-6023 ronde3). Tengah = duplikat Mobject dgn divergensi nyata: data dict (points/bounding_box/rgbas) + uniforms, family di-cache assemble_family (uniq_chain, parents list, refresh bounding/updater, propagasi ke parents), split()=submobjects saja (getitem/iter/len tidak memasukkan self berpoints), _insert tidak memindah yg sudah ada + dedup pertama menang (TODO diakui beda Mobject), arrange_in_grid init_size raise bila rows&cols&alignments&sizes semua None sehingga cabang sqrt tak terjangkau, copy shallow manual (parents dikosongkan sementara, data/uniforms disalin, atribut mobject keluarga & ndarray disalin), updater dipisah time/non-time sejak add (dt via signature), apply_points_function works_on_bounding_box, wag (alphas/max rawan nol), set_color rekursi KEHILANGAN opacity (submob.set_color(color) tanpa opacity), fade=set_opacity(1-darkness) absolut bukan relatif, align_data resize_preserving_order semua data key, add_n_more salinan hanya transparan bila opacity<1, interpolate semua data+uniforms kecuali locked, become memutasi mobject sumber langsung (tanpa copy utk match/stretch, beda Mobject), lock_data/lock_matching_data optimasi morph.
- mobject/opengl/opengl_vectorized_mobject.py PENUH kini (0-655+2900-3514 ronde2; 640-3102+3500-3566 ronde3). Tengah: kurva kuadratik 3 titik, kubik diaproksimasi kuadratik, long_lines belah garis, subdivide_sharp_curves sudut>30deg, change_anchor_mode jagged/approx_smooth(get_smooth_quadratic_bezier_handle_points TIDAK terdefinisi, TODO)/true_smooth (gandakan titik), append_vectorized_mobject bug len(self.points-1), point_from_proportion arc-length approx 10 sampel/kurva lalu residu linear t, proportion_from_point pakai proportions_along... ambil max, align_points per subpath (shortcut jumlah sama TODO over-eager, null path di titik akhir), insert_n_curves bezier_remap, pointwise_become_partial remap inner ke num-2 & cabang remap=False salah pakai semua triplet, triangulasi earclip hanya anchor+handle cekung+akhir loop, shader fill/stroke wrapper gabung back-stroke->fill->stroke, fade ganda (faktor lalu super().fade absolut menimpa), match_style fill_opacity dari self bukan sumber, DashedVMobject void_len (1-r)/(n-1) terbuka rawan n=1.
- Listing animation/ & renderer/opengl/ MASIH terpotong cache (1 file tampil). Isi renderer/opengl dibuktikan via search rilis v0.30.0a1 + impor renderer.py: __init__, camera, renderer, shader, shader_wrapper, vectorized_mobject_rendering, window, window_settings, shaders/ (GLSL).
- renderer/opengl/__init__.py PENUH: lazy __getattr__ OpenGLCamera/OpenGLRenderer, cache di globals.
- renderer/opengl/camera.py PENUH (858 display): OpenGLCamera(OpenGLMobject, should_render=False), titik frame [ORIGIN,LEFT,RIGHT,DOWN,UP] stretch ke frame_shape, euler ZXZ inverse_rotation, rotate ekstrak ulang euler (about_point diabaikan), increment_phi clip keras +-PI/2 abaikan minimum/maximum_polar_angle, set_focal_distance hanya warning, get_focal=focal*height, interpolate euler unwrapped, cached_property view matrix TANPA invalidasi (set_position/model_matrix berubah -> basi), light_source OpenGLPoint.
- renderer/opengl/renderer.py PENUH (2108 display): live_preview=True, bind sekali, settings frozen pixel/wireframe/window, open thread-owned context (window pyglet atau standalone moderngl fallback egl), ExitStack rollback, blend SRC_ALPHA/ONE_MINUS + alpha ONE/ONE, close retry CLOSE_FAILED, shader cache per context dibersihkan, tekstur NEAREST no repeat, id tekstur=len dict, gambar in-memory dijaga hidup anti id reuse, render full scene abaikan moving/static, frozen/present busy-wait wall-clock, _get_scene_image renderer sementara disimpan utk evaluate, final state lazy saat baca piksel, pixel->space abaikan rotasi/zoom kamera selain center+frame_height config.
- renderer/opengl/vectorized_mobject_rendering.py PENUH: grup per hierarchical model matrix, fill triangulasi earclip + texture_mode concave/convex/inner (Loop-Blinn style), cache triangulation bertipe attributes (konflik dgn get_triangulation indices di VMobject), fill_rgba np.repeat rawan gradien multi-warna, stroke tile 2 segitiga/kurva, unit_normal dari mobject pertama saja, VBO/VAO dibuat+release tiap frame.
- renderer/opengl/shader.py PENUH: Object3D/Mesh/Shader/FullScreenQuad, #include rekursif cache global, interpolasi matriks linear, hierarchical_normal salah pakai parent.model_matrix, Mesh VBO tiap render filter atribut, shader program cache per nama+ctx (nama sama ctx lain tak masuk cache), FullScreenQuad frame config.
- renderer/opengl/shader_wrapper.py PENUH: program_code vert/geom/frag dari folder, id=hash kode+uniforms+texture+depth+primitive, combine_with offset indices, replace_code re.sub (old=regex), include hanya ../include/*.glsl, get_colormap_code.
- renderer/opengl/window_settings.py PENUH frozen; window.py PENUH: pyglet/moderngl_window, monitor clamp, size default setengah monitor jaga aspek frame, posisi kode UR/OO/dll, event mouse/key delegasi scene, aktivasi WGL Windows hack private _context, mouse_button_map KeyError tombol lain.
- shaders/ GLSL di renderer/opengl BELUM dibaca.
- animation/fading.py PENUH: _Fade Transform, banyak mobject digrup, shift/target_position/scale, FadeIn introducer target=mobject asli starting=faded copy, FadeOut remover cleanup interpolate(0) pulihkan.
- animation/growing.py PENUH: GrowFromPoint scale0+move_to, center/edge/arrow titik ditangkap saat __init__ (basi bila pindah sebelum play), SpinIn spiral_path.
- animation/numbers.py PENUH: ChangingDecimal set_value(func(rate_func(alpha))), ChangeDecimalToValue start ditangkap __init__.
- animation/rotation.py PENUH: Rotating become(starting)+rotate(rate*angle) tiap frame run_time5 linear; Rotate Transform path_arc=angle target rotate, about_point center ditangkap init.
- animation/specialized.py PENUH: Broadcast n copy Restore LaggedStart lag0.2, fill vs stroke opacity, original tak ditambah.
- animation/speedmodifier.py PENUH: ChangeSpeed parabola kecepatan antar node, run_time diskala 2/(v0+v1) per segmen, piecewise rate_func, global dt/is_changing_dt assert saat init, mutasi speedinfo, Wait interpolate dimonkeypatch.
- animation/changing.py PENUH: AnimatedBoundary 2 copy updater partial+stroke cycle; TracedPath updater add_line_to tiap update, dissipating hanya buang 1 kurva/update sesudah ambang (titik tumbuh).
- animation/movement.py PENUH: Homotopy dari starting points, Smoothed make_smooth tiap frame, PhaseFlow Euler stateful last_alpha, MoveAlongPath move_to point_from_proportion(rate) tanpa orientasi.
- animation/indication.py PENUH: FocusOn dot raksasa->0 updater target, Indicate there_and_back scale+color, Flash garis ShowPassingFlash, ShowPassingFlash bounds jendela time_width cleanup pulihkan, thinning segments, ApplyWave homotopy ripples, Wiggle scale there_and_back+rotate wiggle, Circumscribe Succession frame, Blink UpdateFromFunc opacity absolut objek animasi sama diulang *blinks.
- animation/transform_matching_parts.py PENUH: key map bagian, matching Transform grup, key_map FadeTransformPieces, mismatch fade arah target, cleanup interpolate0+swap scene; Shapes key hash titik ternormalisasi height1 round3 (save_state menimpa saved_state user), Tex key tex_string; FadeIn mismatch target_position=fade_target sendiri (doc bilang arah sumber).
- animation/updaters/update.py PENUH: UpdateFromFunc/AlphaFunc(rate), MaintainPositionRelativeTo diff ditangkap init.
- animation/updaters/mobject_update_utils.py PENUH: always/f_always method bound, always_redraw become(func()) tiap frame, always_shift/rotate dt, turn_animation_into_updater total_time=-delay cycle/clip (finish saat alpha>=1 tanpa interpolate(1) final kecuali run_time<=0).
- ANIMATION TUNTAS: 16/16 modul PENUH (animation,composition,creation,transform,fading,growing,numbers,rotation,specialized,speedmodifier,changing,movement,indication,transform_matching_parts,updaters/update,updaters/mobject_update_utils) walau listing folder tetap terpotong cache.

### types/image_mobject.py — PENUH (710 display)
- __all__ didefinisikan 2×; kedua hanya ImageMobject+FromCamera, Abstract hilang ekspor.
- Points=4 sudut; ImageMobject path/array→RGBA, invert, simpan orig_alpha.
- set_color timpa RGB semua piksel; set_opacity kalikan alpha asli; fade absolut dari opacity asli lalu super fade (family dobel).
- interpolate_color syarat shape pixel sama persis. FromCamera bukan Abstract, tak simpan piksel, deepcopy berbagi camera sama.

### types/point_cloud_mobject.py — PENUH (789)
- PMobject points+rgbas per titik; add_points, gradient, filter/thin/sort, ingest_submobjects.
- Bug: radial gradient loop mob tapi pakai self.points untuk semua + alpha tak clamp; thin_out num_points dari self bukan mob; point_from_proportion indeks float floor; filter_out nama terbalik (keep ~condition).
- PointCloudDot cincin polar; Point 1 titik.

### geometry/shape_matchers.py — PENUH (393)
- SurroundingRectangle snapshot bbox+buff saat init (tak mengikuti target sesudahnya kecuali transform bersama).
- BackgroundRectangle.set_style paksa BLACK stroke/fill 0 abaikan warna; pointwise_become_partial hanya opacity=b*orig.
- Cross 2 Line replace stretch; Underline match_width+next_to snapshot.

### geometry/boolean_ops.py — PENUH (590)
- Union/Intersection/Difference/Exclusion via pathops (Skia) Path; konversi VMobject→Skia beda Cairo kubik vs OpenGL kuadratik, balik verb MOVE/LINE/CUBIC/QUAD/CLOSE.
- Hanya points sendiri (submobject tak ikut), z hilang (2D), non-finite→titik nol. Intersection berantai pairwise.

### geometry/tips.py — PENUH (612)
- ArrowTip abstrak raise; base=point_from_proportion(0.5), tip_point=points[0], vector/angle/length turunan.
- Stealth kite, Triangle/Circle/Square ±filled; multiple inheritance ArrowTip+shape, stretch ke length/width.

### geometry/labeled.py — PENUH (694)
- Label=VGroup BackgroundRect+text(MathTex bila str)+frame; LabeledLine/Arrow label di posisi fraksi snapshot saat init (submobject, ikut transform tapi tak re-layout saat line berubah bentuk).
- LabeledPolygram polylabel pole of inaccessibility (utils/polylabel belum dibaca) untuk posisi label.


### geometry/line.py — PENUH (2270)
- Line start/end titik atau Mobject (boundary point arah), buff potong proporsi, path_arc via ArcBetweenPoints; put_start_and_end_on rebuild bila kolaps.
- DashedLine ganti points jadi submobject dash; TangentLine finite diff alpha±1e-6; Elbow.
- Arrow tip+stroke width dibatasi rasio panjang; scale default jaga ukuran tip (pop+re-add), scale_tips opsional. Vector/DoubleArrow.
- Angle quadrant/other_angle/elbow/dot; garis sejajar XY → mobject kosong angle 0. Bug kecil: self.radius hanya diset bila radius eksplisit; angle_value tak diset jalur elbow (get_value rawan).

### geometry/arc.py — PENUH (2589)
- TipableVMobject: add/create/position tip (rotasi spherical, _init_positioning_axis sekali seumur objek — bug potensial arah berubah), reset endpoint ke tip.base, get_start/end/length sadar tip.
- Arc dua jalur points: Cairo kubik tangent factor 4/3 tan(dθ/4), OpenGL kuadratik handle dibagi cos(θ/2). get_arc_center interseksi normal, gagal→ORIGIN+warning.
- ArcBetweenPoints radius/angle, TangentialArc, CurvedArrow(s), Circle/Dot/Annotation/LabeledDot/Ellipse, AnnularSector/Sector/Annulus (inner reverse), CubicBezier, ArcPolygon/FromArcs (points gabungan + arcs submobject = gambar dobel bila tak disembunyikan).

### geometry/polygram.py — PENUH (1570)
- Polygram multi vertex-group tertutup; get_vertex_groups belah saat end==group[0] (TODO vertex awal berulang); round_corners arc per sudut, cutoff clamp ½ sisi pendek, radius negatif konkav.
- RegularPolygram Schläfli gcd multi-gon, Star inner radius rumus density, Triangle, Rectangle+grid_lines submobject, Square side_length property scale, RoundedRectangle.
- Cutout append points arah berlawanan (mutasi mobject sumber via force_direction); ConvexHull via utils.qhull QuickHull 2D.


### graphing/scale.py — PENUH (360)
- _ScaleBase function/inverse/custom_labels; LinearBase kali/bagi; LogBase function=base**v, inverse=log.
- Bug: inverse array condition `value.any() <= 0` (bool any dibanding) bukan (value<=0).any().

### graphing/probability.py — PENUH (1024)
- SampleSpace Rectangle bagi proporsi p_list (remainder otomatis), braces/labels, __getitem__ ke parts.
- BarChart(Axes) bar Rectangle dari c2p, label arah ikut tanda, change_bar_values stretch quotient.
- Bug: change_bar_values values generator habis dikonsumsi zip lalu `list(values)` kosong saat update self.values; bar lama tetap di-move sesudah diganti bar nol; y step dari max saja (negatif besar tak dihitung).

### graphing/functions.py — PENUH (611)
- ParametricFunction sampling t_step, discontinuities belah interval ±dt (pasangan boundary diasumsikan urut), scaling diterapkan ke t sebelum function, smoothing make_smooth; vectorized opsional.
- FunctionGraph y=f(x); ImplicitFunction plot_isoline (isosurfaces) min_depth/max_quads.

### graphing/number_line.py — PENUH (1360)
- NumberLine(Line) x_range/length/unit_size, ticks dari 0 keluar, tip, numbers/labels DecimalNumber, n2p/p2n + operator @/rmatmul, scaling inverse di n2p.
- Kebingungan scaling: x_min/x_max/x_step = scaling.function(x_range) tapi endpoint line dari x_range mentah; get_tick_range return scaling.function(tick_range).


### graphing/coordinate_systems.py — PENUH (6539) → graphing 5/5 tuntas
- CoordinateSystem abstrak: c2p/p2c/polar, labels, add_coordinates, garis ke titik, plot (sampling 10/tick, colorscale), implicit/parametric/polar/surface, i2gp binary_search, graph label, Riemann, area Polygon dari points, tangent/derivative/antiderivative (trapezoid), secant group, T label.
- Axes(VGroup+CoordinateSystem): NumberLine per sumbu, origin_shift clamp 0 ke range, coords_to_point gabung number_to_point tiap sumbu (dukung array transposed), plot_line_graph VDict.
- ThreeDAxes z axis rotasi, pieces+shading Cairo monkeypatch get_unit_normal lambda arg salah; NumberPlane grid faded; PolarPlane lingkaran+azimuth label fraksi; ComplexPlane n2p/p2n kompleks.
- Bug: plot colorscale pakai len(x_range) saat x_range None; get_radian_label `frac.numerator == 0 & frac.denominator == 0` precedence &; Polar get_coordinate_labels titik label dari get_right()[0] absolut (abaikan origin geser); Complex label pilih sumbu dari |imag|>|real|.


### types/vectorized_mobject.py — PENUH (5612) → types 3/3 tuntas
- VMobject points kubik 4/kurva (TODO lama: len 0/1 mod 4), fill/stroke/background rgbas array + sheen gradient, joint/cap, shade_in_3d.
- Path builder: start_new_path tutup kurva gantung, add cubic/quad(degree elevation)/line/smooth/corners, change_anchor_mode smooth/jagged, apply_function tarik handle 0.01 lalu kembalikan.
- Subpaths belah saat anchor tak berimpit (versi vektor get_subpath_split_indices), arc length sampling 10/kurva, point_from_proportion berbasis panjang, proportion_from_point akar bezier.
- align_points samakan subpath via insert_n_curves bezier_remap + null path; pointwise_become_partial partial_bezier; get_subcurve wrap tertutup.
- VGroup validasi tipe per renderer + operator; VDict dict submobject (bug: __delitem__ hanya hapus dict, submobject tetap tampil); VectorizedPoint artificial size; CurvesAsSubmobjects; DashedVMobject dash equal-length via interp panjang, tips dipop dari copy.


### utils paths/space_ops/simple_functions/iterables — PENUH (678/1884/245/998)
- paths: path_func(start,end,alpha); straight=interpolate; arc center chord+cross/tan(θ/2), threshold 0.01 lurus; circles detransform lalu rotate; spiral rotate selisih (alpha-1).
- space_ops: quaternion Hamilton, Rodrigues rotation_matrix, ZXZ, z_to_vector (fallback sumbu x), angle_between atan2 stabil, normalize fallback, get_unit_normal fallback DOWN, regular_vertices, line/find_intersection (skew nearest), winding, shoelace trapezoid, earclip sambung ring lubang titik terdekat lalu mapbox_earcut, spherical.
- simple: binary_search (swap bounds bila menurun), choose math.comb, clip, sigmoid.
- iterables: adjacent cyclic, batch_by_property, list_update/difference key, make_even (favor awal) vs cycling, remove redundancies keep-last, remove_nones buang falsy (bukan hanya None!), resize cycle/preserve/interpolate, stretch raise Warning, hash_obj rekursif.


### utils family/family_ops/color/core — PENUH (79/90/3030)
- extract_mobject_family_members DUPLIKAT beda perilaku: family.py dedup keep-last+z_index, family_ops.py tanpa dedup; restructure exclude rekursi submobject.
- ManimColor internal RGBA float; parse int/hex/nama/tuple float-vs-int; _internal_from_string memutasi alpha warna global di dict sebelum copy (bug); operator aritmetika _internal_space, __rsub__/__rtruediv__ dkk terbalik (self-other); gradient NotImplemented, color_gradient fungsi linspace; HSV bug __alpha tak diset di __init__; get_shaded_rgb light 0.5*dot^3.


### utils hashing/caching — PENUH (1035/131)
- Cache key play: SHA256 length-prefixed backend+encoder fingerprint+camera+animations(sorted str)+mobjects+renderer_state; JSON custom encoder: fungsi=source+closure globals/nonlocals, ndarray=SHA256 dtype kanonis+shape (subclass/object array truncated repr), __dict__ minus cached_property/_hash_excluded_attributes, memoizer AP placeholder anti-sirkular (tag hash vs id, keep-alive), filter original_id/background/pixel_array.
- Segment cache prune LRU atime .mov/.mp4/.webm, max -1 unlimited, race-safe hitung file hilang.
- TOTAL ronde3: 48 file baru PENUH; kumulatif 43+48=91.
