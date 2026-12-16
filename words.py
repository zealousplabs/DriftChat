LANGS = ["English", "العربية", "Español", "Français"]
TEXT = """Settings|الإعدادات|Ajustes|Paramètres
Back|رجوع|Volver|Retour
Overlay|الطبقة العائمة|Superposición|Superposition
Discord desktop|ديسكورد على الكمبيوتر|Discord de escritorio|Discord sur ordinateur
Connect to Discord|الاتصال بديسكورد|Conectar a Discord|Connexion à Discord
Disconnect|قطع الاتصال|Desconectar|Déconnexion
Choose a server|اختر خادمًا|Elige un servidor|Choisir un serveur
Choose a channel|اختر قناة|Elige un canal|Choisir un salon
Text size|حجم الخط|Tamaño de texto|Taille du texte
Background|عتامة الخلفية|Opacidad del fondo|Opacité du fond
Fade after|مدة العرض|Ocultar tras|Masquer après
Never|دائمًا|Nunca|Jamais
Preview|معاينة|Vista previa|Aperçu
Try demo|تجربة العرض|Probar demo|Essayer
Stop demo|إيقاف التجربة|Parar demo|Arrêter
Click through|تمرير النقرات|Pasar clics|Clics traversants
Reset position|إعادة ضبط الموقع|Restablecer posición|Recentrer
Show overlay|إظهار الطبقة|Mostrar superposición|Afficher la superposition
Hide overlay|إخفاء الطبقة|Ocultar superposición|Masquer la superposition
Offline|غير متصل|Sin conexión|Hors ligne
Demo|تجربة|Demo|Démo
Connected|متصل|Conectado|Connecté
Connecting…|جارٍ الاتصال…|Conectando…|Connexion…
Loading text channels…|جارٍ تحميل القنوات…|Cargando canales…|Chargement des salons…
Subscribing to channel…|جارٍ الاشتراك في القناة…|Suscribiendo al canal…|Abonnement au salon…
Listening|مباشر|En directo|En direct
No servers found|لا توجد خوادم|Sin servidores|Aucun serveur
No channels found|لا توجد قنوات|Sin canales|Aucun salon
Waiting for approval in Discord…|بانتظار الموافقة في ديسكورد…|Esperando autorización en Discord…|En attente d’autorisation dans Discord…
Verifying access…|جارٍ التحقق…|Verificando…|Vérification…
Drag to move|اسحب للتحريك|Arrastra para mover|Glisser pour déplacer
Resize|الحجم|Tamaño|Taille
Interface|الواجهة|Interfaz|Interface
Language|اللغة|Idioma|Langue
Dark mode|الوضع الداكن|Modo oscuro|Mode sombre
Accent color|لون الواجهة|Color de acento|Couleur d’accent
Orange|برتقالي|Naranja|Orange
Mint|نعناعي|Menta|Menthe
Violet|بنفسجي|Violeta|Violet
Blue|أزرق|Azul|Bleu
Rose|وردي|Rosa|Rose
Chat style|نمط الدردشة|Estilo de chat|Style du chat
Font|الخط|Fuente|Police
Text color|لون النص|Color del texto|Couleur du texte
White|أبيض|Blanco|Blanc
Cream|كريمي|Crema|Crème
Color usernames|تلوين الأسماء|Colorear nombres|Noms colorés
Text outline|حدود النص|Contorno de texto|Contour du texte
Shadow|الظل|Sombra|Ombre
Smooth scrolling|تمرير سلس|Desplazamiento suave|Défilement fluide
Connection|الاتصال|Conexión|Connexion
Auto reconnect|إعادة الاتصال تلقائيًا|Reconexión automática|Reconnexion auto
Remember channel|تذكر القناة|Recordar canal|Mémoriser le salon
Shortcuts|الاختصارات|Atajos|Raccourcis
Toggle overlay|إظهار أو إخفاء الطبقة|Alternar superposición|Afficher ou masquer
Toggle click through|تبديل تمرير النقرات|Alternar paso de clics|Basculer les clics
Opacity|عتامة الخلفية|Opacidad|Opacité
Global shortcuts|اختصارات عامة|Atajos globales|Raccourcis globaux
In-app shortcuts only|اختصارات داخل التطبيق فقط|Atajos solo en la app|Dans l’application uniquement
Reconnecting…|جارٍ إعادة الاتصال…|Reconectando…|Reconnexion…
Connection error|خطأ في الاتصال|Error de conexión|Erreur de connexion
Open Discord desktop and try again.|افتح تطبيق ديسكورد وحاول مجددًا.|Abre Discord de escritorio e inténtalo de nuevo.|Ouvrez Discord sur ordinateur et réessayez.
Turn off to move or resize the overlay.|عطّل الخيار لتحريك الطبقة أو تغيير حجمها.|Desactívalo para mover o cambiar el tamaño.|Désactivez pour déplacer ou redimensionner.
Sample chat|دردشة تجريبية|Chat de prueba|Exemple de chat
Chat appearance|مظهر الدردشة|Apariencia del chat|Apparence du chat
Message initials|الأحرف الأولى|Iniciales|Initiales
Did you see that?!|شفتوا اللي صار؟!|¿Viste eso?|Tu as vu ça ?
One more round?|جولة ثانية؟|¿Otra ronda?|Encore une partie ?
That was close!|كانت قريبة!|¡Por poco!|C’était juste !
Great game|لعبة رائعة|Buena partida|Belle partie
Replay please|إعادة لو سمحت|Otra vez, por favor|On peut revoir ça ?
We did it!|فزنا!|¡Lo logramos!|On a réussi !
s|ث|s|s
px|بكسل|px|px"""
WORDS = {row.split("|")[0]: row.split("|") for row in TEXT.splitlines()}
