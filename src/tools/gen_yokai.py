"""Génère src/data/yokai.json : 20 yokai (nom, lecture, histoire) + dessin SVG style estampe.
Le dessin n'a pas de fond : le fond (papier, soleil, brume) est dessiné par le CSS, ce qui permet la silhouette (filter: brightness(0))."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
I='#1f2a44'; R='#c8402f'; G='#5f8f6e'; B='#3f5f95'; Y='#e0b04a'; W='#f6efe0'; P='#efc3a6'; O='#d9783a'; K='#7a5a3a'; GR='#8a8f98'; LB='#9fd0e8'
def S(inner): return '<g stroke="%s" stroke-width="2" stroke-linejoin="round" stroke-linecap="round">%s</g>' % (I, inner)
def eye(x, y, r=4): return '<circle cx="%s" cy="%s" r="%s" fill="%s"/><circle cx="%s" cy="%s" r="%s" fill="%s" stroke="none"/>' % (x, y, r, W, x, y, r/2.2, I)
Y_ = []
def add(id, jp, ka, ro, fr, where, story, svg): Y_.append(dict(id=id, jp=jp, ka=ka, ro=ro, fr=fr, where=where, story=story, svg=S(svg)))

SK='#e8eef6'; LG='#cfe3b8'; CU='#4f9a4f'; TIG='#c9bf86'; PINK='#e9a6a0'; TONG='#d9605a'; DK='#6a7a9a'
add('kappa','河童','かっぱ','kappa','Le kappa','rivières et étangs',
 'Esprit des rivières, de la taille d’un enfant. Le creux de sa tête est rempli d’eau : c’est là que se trouve sa force. Il adore les concombres. Si tu le salues très bas, il te rend ton salut et renverse l’eau de son crâne.',
 f'<path d="M44 74 Q44 68 60 68 Q76 68 76 74 L80 104 Q80 120 60 120 Q40 120 40 104Z" fill="{G}"/><ellipse cx="60" cy="99" rx="12" ry="14" fill="{LG}"/>'
 f'<path d="M46 118 l-5 11 h14 l-1-11z M74 118 l5 11 h-14 l1-11z" fill="{G}"/><ellipse cx="38" cy="90" rx="5" ry="10" fill="{G}" transform="rotate(20 38 90)"/><ellipse cx="84" cy="88" rx="5" ry="10" fill="{G}" transform="rotate(-25 84 88)"/>'
 f'<rect x="86" y="92" width="8" height="28" rx="4" fill="{CU}" transform="rotate(18 90 106)"/>'
 f'<circle cx="60" cy="52" r="23" fill="{G}"/><path d="M39 46 Q60 30 81 46" fill="none" stroke="{K}" stroke-width="6"/><ellipse cx="60" cy="36" rx="12" ry="4.5" fill="{LB}"/>'
 f'{eye(51,52,5.5)}{eye(69,52,5.5)}<ellipse cx="60" cy="63" rx="10" ry="5" fill="{Y}"/>')

add('tengu','天狗','てんぐ','tengu','Le tengu','montagnes profondes',
 'Esprit des montagnes au visage rouge et au long nez, maître des arts martiaux. Il porte un éventail de plumes capable de lever la tempête. Dans les légendes, il punit les moines trop orgueilleux.',
 f'<path d="M30 70 L10 108 L44 100Z M90 70 L110 108 L76 100Z" fill="{I}"/><path d="M40 74 Q60 66 80 74 L84 124 L36 124Z" fill="{B}"/><path d="M52 74 L60 90 L68 74" fill="{W}"/>'
 f'<circle cx="60" cy="48" r="20" fill="{R}"/><path d="M54 52 Q80 52 90 62 Q70 62 60 60Z" fill="{R}"/><path d="M42 42 Q50 36 56 44 M64 44 Q70 36 78 42" fill="none" stroke="{W}" stroke-width="3.5"/>'
 f'{eye(50,50,3.5)}{eye(68,50,3.5)}<rect x="52" y="24" width="16" height="9" rx="2" fill="{I}"/>'
 f'<path d="M84 96 Q104 84 108 98 Q104 112 88 106Z" fill="{G}"/>')

add('kitsune','狐','きつね','kitsune','Le kitsune','sanctuaires d’Inari',
 'Le renard gagne une queue de plus avec les siècles, jusqu’à neuf. Il sait se transformer, souvent en belle femme. Messager d’Inari, le kami du riz, il reçoit des offrandes d’aburaage dans les sanctuaires.',
 f'<path d="M74 104 Q112 96 108 62 Q96 78 86 82Z" fill="{O}"/><path d="M74 110 Q118 112 116 78 Q100 96 82 94Z" fill="{O}"/><path d="M104 66 Q112 60 108 58 Q104 70 100 74Z" fill="{W}"/>'
 f'<path d="M38 124 Q34 80 56 74 Q78 76 78 124Z" fill="{O}"/><path d="M52 124 Q56 100 64 100 Q72 100 76 124Z" fill="{W}"/>'
 f'<path d="M42 50 L40 26 L54 38 Q60 36 66 38 L80 26 L78 50 Q78 72 60 74 Q42 72 42 50Z" fill="{O}"/><path d="M50 56 Q60 74 70 56 Q60 62 50 56Z" fill="{W}"/>'
 f'<path d="M50 48 l5 3 M70 48 l-5 3" fill="none" stroke-width="2.5"/><circle cx="60" cy="62" r="2.6" fill="{I}"/>'
 f'<path d="M16 44 Q10 34 16 26 Q22 36 20 44Q18 48 16 44Z" fill="{LB}"/>')

add('tanuki','狸','たぬき','tanuki','Le tanuki','forêts et devant les restaurants',
 'Le chien viverrin se métamorphose en posant une feuille sur sa tête. On le représente avec un gros ventre, une bouteille de saké et un carnet de dettes. Sa statue porte bonheur à l’entrée des restaurants.',
 f'<ellipse cx="60" cy="98" rx="30" ry="28" fill="{K}"/><ellipse cx="60" cy="102" rx="20" ry="20" fill="#e9d6b0"/><path d="M44 120 l-4 9 h14 l-2-9z M76 120 l4 9 h-14 l2-9z" fill="{K}"/>'
 f'<circle cx="60" cy="52" r="22" fill="{K}"/><circle cx="42" cy="34" r="7" fill="{K}"/><circle cx="78" cy="34" r="7" fill="{K}"/><ellipse cx="50" cy="52" rx="7" ry="9" fill="{I}" transform="rotate(20 50 52)"/><ellipse cx="70" cy="52" rx="7" ry="9" fill="{I}" transform="rotate(-20 70 52)"/>'
 f'<circle cx="50" cy="51" r="2.2" fill="{W}" stroke="none"/><circle cx="70" cy="51" r="2.2" fill="{W}" stroke="none"/><ellipse cx="60" cy="62" rx="5" ry="3.5" fill="{I}"/>'
 f'<path d="M50 30 Q60 10 70 30 Q60 24 50 30Z" fill="{G}"/><rect x="86" y="86" width="10" height="24" rx="4" fill="#b98a52"/><rect x="89" y="79" width="4" height="8" fill="#b98a52"/>')

add('yukionna','雪女','ゆきおんな','yuki-onna','La yuki-onna','tempêtes de neige',
 'Femme aux cheveux noirs et à la peau blanche comme la neige, qui apparaît les nuits de tempête. Dans le conte le plus célèbre, elle épargne un jeune homme à condition qu’il ne parle jamais de cette nuit.',
 f'<path d="M44 66 Q60 58 76 66 L92 128 L28 128Z" fill="{SK}"/><path d="M60 70 L52 128 M60 70 L68 128" fill="none" stroke="{GR}" stroke-width="1.5"/>'
 f'<path d="M38 48 Q38 22 60 22 Q82 22 82 48 L86 110 Q76 90 76 66 L44 66 Q44 90 34 110Z" fill="{I}"/><ellipse cx="60" cy="48" rx="15" ry="19" fill="#f3f6fa"/>'
 f'<path d="M50 48 q4 3 8 0 M62 48 q4 3 8 0" fill="none" stroke-width="2"/><path d="M56 60 q4 2 8 0" fill="none" stroke="{R}" stroke-width="2"/>'
 f'<g fill="{W}" stroke="none"><circle cx="20" cy="40" r="2.4"/><circle cx="100" cy="52" r="2.8"/><circle cx="14" cy="86" r="2"/><circle cx="104" cy="92" r="2.4"/><circle cx="30" cy="20" r="2"/><circle cx="92" cy="22" r="2.2"/></g>')

add('karakasa','唐傘お化け','からかさおばけ','karakasa-obake','Le karakasa-obake','vieux greniers',
 'Un vieux parapluie devenu yokai après cent ans : un seul œil, une seule jambe et une longue langue. Il saute pour surprendre les passants. C’est un tsukumogami, un objet qui a pris vie.',
 f'<path d="M16 76 Q16 20 60 18 Q104 20 104 76 Q88 66 74 76 Q60 66 46 76 Q32 66 16 76Z" fill="{R}"/><path d="M60 18 L46 76 M60 18 L74 76 M60 18 L30 72 M60 18 L90 72" fill="none" stroke="{I}" stroke-width="1.5"/>'
 f'<circle cx="60" cy="50" r="13" fill="{W}"/><circle cx="60" cy="51" r="6" fill="{I}" stroke="none"/><path d="M52 76 Q60 104 68 76Z" fill="{TONG}"/>'
 f'<rect x="57" y="76" width="6" height="36" fill="{K}"/><path d="M44 120 L76 120 L80 126 L40 126Z" fill="{K}"/>')

add('hitotsume','一つ目小僧','ひとつめこぞう','hitotsume-kozō','Le hitotsume-kozō','chemins de nuit',
 'Petit garçon au crâne rasé, avec un seul grand œil au milieu du front. Il aime surgir devant les passants pour leur faire peur, mais il est plutôt inoffensif.',
 f'<path d="M40 74 Q60 68 80 74 L88 124 L32 124Z" fill="{B}"/><path d="M50 74 L60 92 L70 74" fill="{W}"/><rect x="34" y="100" width="52" height="6" fill="{Y}" stroke="none"/>'
 f'<circle cx="60" cy="48" r="22" fill="{P}"/><ellipse cx="60" cy="46" rx="13" ry="10" fill="{W}"/><circle cx="60" cy="46" r="6.5" fill="#e7d28a"/><circle cx="60" cy="46" r="2.8" fill="{I}" stroke="none"/>'
 f'<path d="M52 62 Q60 70 68 62 Z" fill="{I}"/><path d="M58 64 Q60 80 62 64Z" fill="{TONG}"/>')

add('nopperabo','のっぺらぼう','のっぺらぼう','noppera-bō','Le noppera-bō','ruelles et ponts, la nuit',
 'Fantôme au visage lisse, sans yeux, sans nez et sans bouche. Dans un conte célèbre, un marchand croise une femme qui pleure : quand elle se retourne, son visage est lisse comme un œuf.',
 f'<path d="M38 74 Q60 66 82 74 L90 126 L30 126Z" fill="{DK}"/><path d="M50 74 L60 100 L70 74" fill="{W}"/><path d="M38 100 L82 100" stroke="{Y}" stroke-width="5"/>'
 f'<path d="M36 46 Q36 18 60 18 Q84 18 84 46 L84 52 Q84 72 60 74 Q36 72 36 52Z" fill="{I}"/><ellipse cx="60" cy="50" rx="19" ry="23" fill="{P}"/>')

add('rokurokubi','ろくろ首','ろくろくび','rokurokubi','La rokurokubi','auberges isolées',
 'Une femme qui paraît ordinaire le jour, mais dont le cou s’allonge la nuit et dont la tête peut partir se promener. Dans certaines histoires, elle ignore elle-même qu’elle est un yokai.',
 f'<path d="M36 112 Q60 100 84 112 L92 132 L28 132Z" fill="{R}"/><path d="M52 112 L60 126 L68 112" fill="{W}"/>'
 f'<path d="M54 106 Q40 90 58 78 Q76 66 58 54" fill="none" stroke="{I}" stroke-width="13"/><path d="M54 106 Q40 90 58 78 Q76 66 58 54" fill="none" stroke="{P}" stroke-width="9"/>'
 f'<path d="M36 34 Q36 10 60 10 Q84 10 84 34 L84 40 Q84 56 60 56 Q36 56 36 40Z" fill="{I}"/><ellipse cx="60" cy="34" rx="13" ry="16" fill="{P}"/>'
 f'<path d="M52 33 q3 3 6 0 M62 33 q3 3 6 0" fill="none" stroke-width="2"/><path d="M57 44 q3 2 6 0" fill="none" stroke="{R}" stroke-width="2"/>')

add('oni','鬼','おに','oni','L’oni','montagnes, porte du nord-est',
 'Ogre à cornes, à la peau rouge ou bleue, armé d’un gourdin hérissé de pointes et vêtu d’un pagne en peau de tigre. Au Setsubun, on lance des haricots grillés en criant « Oni wa soto ! Fuku wa uchi ! » : les démons dehors, le bonheur dedans.',
 f'<path d="M38 74 Q60 66 82 74 L86 108 L34 108Z" fill="{R}"/><path d="M34 100 L86 100 L90 118 L30 118Z" fill="{Y}"/><path d="M40 100 l4 18 M52 100 l3 18 M66 100 l-3 18 M78 100 l-4 18" fill="none" stroke="{I}" stroke-width="3"/>'
 f'<path d="M44 118 l-4 12 h14 l-2-12z M76 118 l4 12 h-14 l2-12z" fill="{R}"/><rect x="92" y="38" width="9" height="60" rx="4" fill="{GR}" transform="rotate(10 96 68)"/><circle cx="98" cy="44" r="2" fill="{W}"/><circle cx="103" cy="56" r="2" fill="{W}"/>'
 f'<circle cx="60" cy="48" r="23" fill="{R}"/><path d="M42 30 L38 12 L50 26Z M78 30 L82 12 L70 26Z" fill="{W}"/><path d="M40 44 Q50 40 56 46 M64 46 Q70 40 80 44" fill="none" stroke="{I}" stroke-width="4"/>'
 f'{eye(51,50,3.6)}{eye(69,50,3.6)}<path d="M46 60 Q60 72 74 60 Q60 66 46 60Z" fill="{I}"/><path d="M52 62 l2 6 l2-6 M64 62 l2 6 l2-6" fill="{W}" stroke-width="1.2"/>')

add('zashiki','座敷童子','ざしきわらし','zashiki-warashi','Le zashiki-warashi','vieilles maisons du Tōhoku',
 'Esprit d’enfant qui habite certaines maisons du nord du Japon. Il joue dans les pièces à tatami et tant qu’il est là, la famille prospère. Quand il part, la chance part avec lui.',
 f'<rect x="14" y="108" width="92" height="18" fill="{TIG}"/><path d="M14 108 L106 108 M60 108 L60 126" stroke-width="1.5" fill="none"/>'
 f'<path d="M40 76 Q60 70 80 76 L86 112 L34 112Z" fill="{R}"/><path d="M50 76 L60 92 L70 76" fill="{W}"/><circle cx="60" cy="50" r="22" fill="{P}"/>'
 f'<path d="M38 50 Q36 24 60 24 Q84 24 82 50 L82 62 Q80 40 60 38 Q40 40 38 62Z" fill="{I}"/><path d="M52 52 q3 3 6 0 M62 52 q3 3 6 0" fill="none" stroke-width="2"/><circle cx="48" cy="58" r="3.4" fill="{PINK}" stroke="none"/><circle cx="72" cy="58" r="3.4" fill="{PINK}" stroke="none"/>'
 f'<circle cx="96" cy="100" r="9" fill="{Y}"/><path d="M88 96 Q96 100 104 96 M88 104 Q96 100 104 104" fill="none" stroke="{R}" stroke-width="1.5"/>')

add('ningyo','人魚','にんぎょ','ningyo','Le ningyo','mers du Japon',
 'Créature mi-poisson, mi-humaine des légendes. Selon l’une d’elles, celui qui mange sa chair vit extrêmement longtemps, ce qui rend son histoire plus sombre que celle des sirènes d’Europe.',
 f'<path d="M52 76 Q44 100 56 112 Q70 126 96 112 Q86 104 92 96 Q100 106 112 102 Q104 92 92 94 Q74 94 68 76Z" fill="{B}"/><path d="M58 92 q6 4 12 0 M62 104 q6 4 12 0 M74 98 q6 4 12 0" fill="none" stroke="{LB}" stroke-width="1.4"/>'
 f'<path d="M48 74 Q60 68 72 74 L70 90 Q60 96 50 90Z" fill="{P}"/><path d="M36 50 Q36 22 60 22 Q84 22 84 50 L86 100 Q74 90 72 66 L48 66 Q46 90 34 100Z" fill="{I}"/><ellipse cx="60" cy="48" rx="13" ry="17" fill="{P}"/>'
 f'<path d="M52 47 q3 3 6 0 M62 47 q3 3 6 0" fill="none" stroke-width="2"/><path d="M57 57 q3 2 6 0" fill="none" stroke="{R}" stroke-width="2"/>'
 f'<path d="M6 116 Q20 106 34 116 Q48 126 62 116 Q76 106 90 116 Q104 126 114 116 L114 134 L6 134Z" fill="{B}" opacity=".7"/>')

add('nue','鵺','ぬえ','nue','Le nue','nuages noirs du palais',
 'Créature de la nuit : tête de singe, corps de tanuki, pattes de tigre et queue de serpent. Son cri étrange, entendu sous les nuages noirs, apportait la maladie. Dans le Heike monogatari, le guerrier Minamoto no Yorimasa l’abat d’une flèche.',
 f'<path d="M14 36 Q26 20 40 30 Q50 14 66 26 Q82 14 92 30 Q108 24 108 42 Q60 34 14 36Z" fill="{GR}" stroke="none" opacity=".8"/>'
 f'<path d="M22 104 Q8 84 22 70 Q30 84 28 96 Q36 82 30 66 Q44 76 40 100Z" fill="{G}"/><ellipse cx="60" cy="96" rx="30" ry="20" fill="{K}"/>'
 f'<path d="M42 110 l-3 18 h12 l2-18z M78 110 l3 18 h-12 l-2-18z" fill="{Y}"/><path d="M40 118 h10 M40 124 h10 M70 118 h10 M70 124 h10" fill="none" stroke="{I}" stroke-width="2.4"/>'
 f'<circle cx="64" cy="56" r="21" fill="{K}"/><ellipse cx="64" cy="62" rx="13" ry="12" fill="{P}"/>{eye(57,56,3.8)}{eye(72,56,3.8)}<path d="M56 70 q8 5 16 0" fill="none" stroke-width="2"/>')

add('bakeneko','化け猫','ばけねこ','bakeneko','Le bakeneko','toits et vieilles maisons',
 'Un chat qui a vécu très longtemps et gagné des pouvoirs : il se tient debout, parle et danse avec une serviette sur la tête. Quand sa queue se fend en deux, il devient un nekomata.',
 f'<path d="M82 100 Q112 96 108 64 M82 108 Q116 116 112 86" fill="none" stroke="{I}" stroke-width="9"/><path d="M82 100 Q112 96 108 64 M82 108 Q116 116 112 86" fill="none" stroke="{Y}" stroke-width="5"/>'
 f'<path d="M42 126 Q38 84 60 78 Q82 84 78 126Z" fill="{Y}"/><path d="M34 98 Q44 88 50 100 M86 98 Q76 88 70 100" fill="none" stroke="{I}" stroke-width="7"/><path d="M34 98 Q44 88 50 100 M86 98 Q76 88 70 100" fill="none" stroke="{Y}" stroke-width="3"/>'
 f'<path d="M40 56 L38 30 L52 42 Q60 40 68 42 L82 30 L80 56 Q80 76 60 76 Q40 76 40 56Z" fill="{Y}"/><path d="M44 28 Q60 14 76 28 L72 36 Q60 28 48 36Z" fill="{W}"/>'
 f'{eye(51,54,3.6)}{eye(69,54,3.6)}<path d="M56 64 q4 3 8 0 M30 60 h8 M30 66 h8 M82 60 h8 M82 66 h8" fill="none" stroke-width="1.6"/>'
 f'<path d="M16 46 Q10 36 16 28 Q24 38 20 46 Q18 50 16 46Z" fill="{LB}"/>')

add('ittanmomen','一反木綿','いったんもめん','ittan-momen','L’ittan-momen','ciel de Kagoshima',
 'Bande de coton d’environ dix mètres (une « tan ») qui vole la nuit. Elle s’enroule autour du visage des passants pour les étouffer. Cette légende vient de la région de Kagoshima.',
 f'<circle cx="86" cy="30" r="14" fill="{Y}" stroke="none" opacity=".85"/>'
 f'<path d="M8 96 Q26 60 48 82 Q70 104 90 56 Q96 42 112 44 L110 60 Q100 62 100 70 Q84 120 58 100 Q40 84 28 112Z" fill="{W}"/>'
 f'{eye(98,52,3)}{eye(108,52,3)}<path d="M104 60 q4 4 8 0" fill="none" stroke-width="1.6"/><path d="M24 98 Q40 86 52 94" fill="none" stroke="{GR}" stroke-width="1.2"/>')

add('azukiarai','小豆洗い','あずきあらい','azuki-arai','L’azuki-arai','bords de ruisseau',
 'Près d’un ruisseau, on entend le bruit de haricots rouges qu’on lave : « shoki-shoki ». Quand on s’approche, on ne voit qu’un petit vieillard courbé. Personne ne sait ce qu’il veut vraiment.',
 f'<path d="M36 112 Q30 84 50 74 Q66 70 74 84 L80 112Z" fill="{B}"/><circle cx="58" cy="56" r="17" fill="{P}"/><path d="M42 50 Q48 36 58 40 Q70 36 74 50" fill="{W}"/>'
 f'<path d="M50 56 l5 1 M64 56 l5 -1" fill="none" stroke-width="2"/><path d="M52 66 q6 3 12 0" fill="none" stroke-width="2"/>'
 f'<ellipse cx="86" cy="100" rx="17" ry="9" fill="{TIG}"/><path d="M70 100 Q86 94 102 100" fill="none" stroke="{K}" stroke-width="1.4"/><g fill="{R}" stroke="none"><circle cx="80" cy="97" r="2.4"/><circle cx="87" cy="95" r="2.4"/><circle cx="94" cy="98" r="2.4"/><circle cx="84" cy="102" r="2.4"/></g>'
 f'<path d="M4 114 Q20 106 36 114 Q52 122 68 114 Q84 106 100 114 Q110 118 116 114 L116 136 L4 136Z" fill="{LB}" opacity=".75"/>')

add('chochin','提灯お化け','ちょうちんおばけ','chōchin-obake','Le chōchin-obake','portes de temples',
 'Une vieille lanterne en papier qui prend vie : un œil, une grande bouche et une langue qui pend. Comme le karakasa, c’est un tsukumogami, un objet transformé en yokai après de longues années.',
 f'<path d="M60 2 L60 18" fill="none"/><rect x="42" y="16" width="36" height="8" rx="2" fill="{I}"/><path d="M42 24 Q22 66 42 112 L78 112 Q98 66 78 24Z" fill="{R}"/>'
 f'<path d="M32 44 Q60 52 88 44 M28 66 Q60 74 92 66 M32 88 Q60 96 88 88" fill="none" stroke="{I}" stroke-width="1.6"/><rect x="42" y="112" width="36" height="8" rx="2" fill="{I}"/>'
 f'<circle cx="60" cy="50" r="11" fill="{W}"/><circle cx="60" cy="51" r="5" fill="{I}" stroke="none"/><path d="M42 74 Q60 96 78 74 Q60 82 42 74Z" fill="{I}"/><path d="M54 80 Q58 114 64 110 Q68 98 66 80Z" fill="{TONG}"/>')

add('kodama','木霊','こだま','kodama','Le kodama','vieilles forêts',
 'Esprit d’un arbre très ancien. Le même mot désigne l’écho dans la montagne (こだま). On disait que couper un arbre habité par un kodama portait malheur.',
 f'<path d="M50 130 L52 74 Q52 62 44 54 L56 58 Q60 46 60 36 Q64 46 64 58 L76 54 Q68 62 68 74 L70 130Z" fill="{K}"/>'
 f'<circle cx="60" cy="38" r="30" fill="{G}"/><circle cx="34" cy="50" r="18" fill="#6fa07a"/><circle cx="88" cy="50" r="18" fill="#6fa07a"/>'
 f'<g fill="{W}"><circle cx="38" cy="104" r="10"/><circle cx="84" cy="112" r="8"/><circle cx="26" cy="124" r="6"/></g><g stroke="none" fill="{I}"><circle cx="35" cy="102" r="1.6"/><circle cx="41" cy="102" r="1.6"/><circle cx="81" cy="110" r="1.4"/><circle cx="87" cy="110" r="1.4"/><circle cx="24" cy="122" r="1.2"/><circle cx="28" cy="122" r="1.2"/></g>')

add('nurikabe','塗り壁','ぬりかべ','nurikabe','Le nurikabe','chemins de nuit',
 'Un mur invisible qui se dresse sur ta route la nuit. Tu as beau le contourner, il s’étend à l’infini. Dans les légendes de Fukuoka, il disparaît si on frappe le bas du mur avec un bâton.',
 f'<path d="M24 20 L96 20 L96 118 L24 118Z" fill="#b6b9c2"/><path d="M24 44 H96 M24 68 H96 M24 92 H96 M52 20 V44 M76 44 V68 M40 68 V92 M68 92 V118" fill="none" stroke="{GR}" stroke-width="1.4"/>'
 f'<path d="M40 118 l-4 10 h18 l-2-10z M80 118 l4 10 h-18 l2-10z" fill="{GR}"/>{eye(46,52,7)}{eye(74,52,7)}<path d="M46 80 q14 10 28 0" fill="none" stroke-width="2.4"/>')

add('umibozu','海坊主','うみぼうず','umi-bōzu','L’umi-bōzu','mers calmes, la nuit',
 'Géant à la tête ronde et lisse qui surgit de la mer les nuits calmes. Il réclame une louche pour remplir le bateau d’eau : les marins lui tendaient une louche sans fond.',
 f'<circle cx="60" cy="58" r="40" fill="{I}"/>{eye(44,56,8)}{eye(76,56,8)}<path d="M40 82 Q60 94 80 82" fill="none" stroke="{W}" stroke-width="3"/>'
 f'<path d="M0 90 Q15 78 30 90 Q45 102 60 90 Q75 78 90 90 Q105 102 120 90 L120 140 L0 140Z" fill="{B}" opacity=".9"/><path d="M80 108 Q92 118 108 108 L104 122 L84 122Z" fill="{K}"/><path d="M94 108 L94 86 L106 104Z" fill="{W}"/>')

if __name__ == '__main__':
    out = os.path.join(os.path.dirname(HERE), 'data', 'yokai.json')
    json.dump(Y_, open(out, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print(len(Y_), 'yokai', os.path.getsize(out), 'octets')
