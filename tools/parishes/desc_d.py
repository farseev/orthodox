D = {}
_ARAKAN = ("one of the village parishes around Arakan, North Cotabato, served by Hieromonk Korniliy (Molev) and Fr Moses Cahilig",
           "один из сельских приходов в окрестностях Аракана (Северный Котабато), которые окормляют иеромонах Корнилий (Молев) и священник Моисей Кахилиг",
           "isa sa mga parokya sa mga nayon sa paligid ng Arakan, North Cotabato, na pinaglilingkuran ni Hieromonk Korniliy (Molev) at Padre Moses Cahilig")
_SM = ("one of the mountain communities of Santa Maria, Davao del Sur, served by Fr Joachim Gonzales",
       "одна из горных общин Санта-Марии (Давао-дель-Сур), которые окормляет священник Иоаким Гонсалес",
       "isa sa mga pamayanan sa kabundukan ng Santa Maria, Davao del Sur, na pinaglilingkuran ni Padre Joachim Gonzales")
_SAR = ("served by Fr Roman Buniel, who cares for the Orthodox communities of Sarangani and South Cotabato",
        "Её окормляет священник Роман Буниэль, служащий православным общинам Сарангани и Южного Котабато",
        "Pinaglilingkuran ito ni Padre Roman Buniel, na nangangalaga sa mga pamayanang Orthodox ng Sarangani at South Cotabato")
def V(patron_en, patron_ru, patron_tl, place, cl):
    return ("A Russian Orthodox parish dedicated to %s; it is %s." % (patron_en, cl[0]) if not cl[0].startswith("served") else
            "A Russian Orthodox parish in %s dedicated to %s, %s." % (place[0], patron_en, cl[0]),
            ("Русский православный приход во имя %s — %s." % (patron_ru, cl[1])) if not cl[1].startswith("Её") else
            "Русская православная община в %s, освящённая во имя %s. %s." % (place[1], patron_ru, cl[1]),
            ("Isang parokyang Orthodox Ruso na nakatalaga kay %s; ito ay %s." % (patron_tl, cl[2])) if not cl[2].startswith("Pinag") else
            "Isang pamayanang Orthodox Ruso sa %s na nakatalaga kay %s. %s." % (place[2], patron_tl, cl[2]))

# ---------------- Philippines: Russian Orthodox (Diocese of the Philippines and Vietnam) ----------------
D["tagaytay-christ-saviour"] = (
 "The Russian Orthodox cathedral church on the ridge of Tagaytay, Cavite, overlooking Taal Lake. Dedicated to Christ the Saviour, it keeps its patronal feast at the Nativity of Christ on 7 January. At Theophany the parish blesses the waters of Taal Lake, and it runs charity meals and a Christmas café for poor families and children. Fr David Grubbs is rector.",
 "Русский православный храм на хребте Тагайтая (провинция Кавите) с видом на озеро Таал. Храм Христа Спасителя празднует престольный праздник на Рождество Христово, 7 января. На Богоявление приход освящает воды озера Таал, устраивает благотворительные обеды и рождественское «кафе» для бедных семей и детей. Настоятель — священник Давид Граббс.",
 "Ang simbahang Orthodox Ruso sa tagaytay ng Tagaytay, Cavite, na tanaw ang Lawa ng Taal. Nakatalaga kay Kristong Tagapagligtas, ipinagdiriwang nito ang kapistahan nito sa Pasko ng Pagsilang, ika-7 ng Enero. Tuwing Teopanya, binabasbasan ng parokya ang tubig ng Lawa ng Taal, at nagdaraos ito ng mga kainang pangkawanggawa at ng isang Christmas café para sa mahihirap na pamilya at mga bata. Si Padre David Grubbs ang kura paroko.")
D["paranaque-iveron-icon-mother-god"] = (
 "A Russian Orthodox parish in Parañaque, Metro Manila, dedicated to the Iveron Icon of the Mother of God. The dedication echoes the very first Orthodox church in the Philippines, built in Manila in 1937 under the same name and destroyed in 1945 at the end of the Second World War. Hieromonk Alexei (Lapshin), dean of the Manila district, serves the parish.",
 "Русский православный приход в Параньяке (Большая Манила) в честь Иверской иконы Божией Матери. Посвящение перекликается с самым первым православным храмом на Филиппинах, построенным в Маниле в 1937 году в честь той же иконы и разрушенным в 1945 году в конце Второй мировой войны. Настоятель — иеромонах Алексий (Лапшин), благочинный Манильского округа.",
 "Isang parokyang Orthodox Ruso sa Parañaque, Metro Manila, na nakatalaga sa Ikon ng Ina ng Diyos ng Iveron. Ang pangalang ito ay umaalingawngaw sa pinakaunang simbahang Orthodox sa Pilipinas, na itinayo sa Maynila noong 1937 sa ilalim ng parehong pangalan at nawasak noong 1945 sa pagtatapos ng Ikalawang Digmaang Pandaigdig. Si Hieromonk Alexei (Lapshin), dekano ng distrito ng Maynila, ang naglilingkod sa parokya.")
D["cebu-nicholas-wonderworker"] = (
 "A Russian Orthodox community in Cebu dedicated to St Nicholas the Wonderworker, the fourth-century Archbishop of Myra and protector of seafarers, fitting for this island port. It is visited by clergy of the Manila district.",
 "Русская православная община на Себу во имя святителя Николая Чудотворца — архиепископа Мир Ликийских IV века, покровителя мореплавателей, что очень подходит этому островному порту. Её посещают священники Манильского округа.",
 "Isang pamayanang Orthodox Ruso sa Cebu na nakatalaga kay San Nicolas na Mapaghimala, Arsobispo ng Myra noong ika-4 na siglo at tagapag-ingat ng mga mandaragat, na angkop sa daungang pulong ito. Dinadalaw ito ng mga pari ng distrito ng Maynila.")
D["boracay-trinity"] = (
 "A Russian Orthodox community on Boracay dedicated to the Holy Trinity, serving residents and visitors of the island. It is visited by clergy of the Manila district.",
 "Русская православная община на Боракае во имя Святой Троицы, окормляющая жителей и гостей острова. Её посещают священники Манильского округа.",
 "Isang pamayanang Orthodox Ruso sa Boracay na nakatalaga sa Banal na Santatlo, na naglilingkod sa mga naninirahan at bisita ng isla. Dinadalaw ito ng mga pari ng distrito ng Maynila.")
D["davao-city-blessed-matrona-moscow"] = (
 "The Russian Orthodox parish of Davao City, dedicated to St Matrona of Moscow, the blind twentieth-century holy woman to whom countless people still turn in prayer. Served by Hieromonk Korniliy (Molev), secretary of the Diocese of the Philippines and Vietnam, it is a centre for the Orthodox missions of Mindanao and celebrates the night Liturgy of the Nativity.",
 "Русский православный приход Давао во имя блаженной Матроны Московской — слепой подвижницы XX века, к которой и сегодня обращаются в молитве множество людей. Настоятель — иеромонах Корнилий (Молев), секретарь Филиппинско-Вьетнамской епархии; приход — центр православных миссий Минданао, здесь совершается ночная рождественская литургия.",
 "Ang parokyang Orthodox Ruso ng Lungsod ng Davao, na nakatalaga kay Santa Matrona ng Moscow, ang bulag na banal na babae noong ika-20 siglo na hanggang ngayon ay dinudulugan ng napakaraming tao sa panalangin. Pinaglilingkuran ni Hieromonk Korniliy (Molev), kalihim ng Diyosesis ng Pilipinas at Vietnam, ito ay sentro ng mga misyong Orthodox sa Mindanao at nagdiriwang ng Liturhiya sa gabi ng Pasko.")
D["general-santos-resurrection-christ"] = (
 "The Russian Orthodox parish of General Santos City, dedicated to the Resurrection of Christ. Served by Fr Roman Buniel, it is the hub of the Orthodox communities of South Cotabato and Sarangani in southern Mindanao.",
 "Русский православный приход Генерал-Сантоса в честь Воскресения Христова. Настоятель — священник Роман Буниэль; приход — центр православных общин Южного Котабато и Сарангани на юге Минданао.",
 "Ang parokyang Orthodox Ruso ng Lungsod ng General Santos, na nakatalaga sa Muling Pagkabuhay ni Kristo. Pinaglilingkuran ni Padre Roman Buniel, ito ang sentro ng mga pamayanang Orthodox ng South Cotabato at Sarangani sa timog Mindanao.")
D["kinabalan-thomas-apostle"] = V("the Apostle Thomas, who confessed the risen Christ as \"my Lord and my God\"", "апостола Фомы, исповедавшего воскресшего Христа «Господом и Богом»", "Apostol Tomas, na nagpahayag sa muling nabuhay na Kristo bilang \"Panginoon ko at Diyos ko\"", None, _SM)
D["kapehan-john-shanghai"] = (
 "A Russian Orthodox community at Kapehan, Santa Maria, Davao del Sur, dedicated to St John of Shanghai and San Francisco. St John has a special bond with the Philippines: in 1949 he led some 5,500 Russian refugees from China to Tubabao island, where they lived and prayed until they could be resettled. Fr Joachim Gonzales serves the community, which shares news on Facebook.",
 "Русская православная община в Капехане (Санта-Мария, Давао-дель-Сур) во имя святителя Иоанна Шанхайского и Сан-Францисского. Святитель Иоанн особо связан с Филиппинами: в 1949 году он привёл около 5500 русских беженцев из Китая на остров Тубабао, где они жили и молились до переселения. Общину окормляет священник Иоаким Гонсалес; новости публикуются в Facebook.",
 "Isang pamayanang Orthodox Ruso sa Kapehan, Santa Maria, Davao del Sur, na nakatalaga kay San Juan ng Shanghai at San Francisco. May natatanging ugnayan si San Juan sa Pilipinas: noong 1949, pinangunahan niya ang humigit-kumulang 5,500 Rusong refugee mula sa Tsina patungo sa isla ng Tubabao, kung saan sila nanirahan at nanalangin hanggang sila ay mailipat. Pinaglilingkuran ito ni Padre Joachim Gonzales at nagbabahagi ng balita sa Facebook.")
D["kiblawan-archangel-michael"] = V("the Archangel Michael, leader of the heavenly hosts", "Архангела Михаила, архистратига небесных сил", "Arkanghel Miguel, pinuno ng mga hukbo ng langit", None, _SM)
D["talas-epiphany"] = (
 "A Russian Orthodox church at Talas, Santa Maria, Davao del Sur, dedicated to the Epiphany, the Baptism of Christ in the Jordan. Its patronal feast on 19 January is celebrated with the blessing of water; it is one of the mountain communities served by Fr Joachim Gonzales.",
 "Русский православный храм в Таласе (Санта-Мария, Давао-дель-Сур) в честь Богоявления — Крещения Христа в Иордане. Престольный праздник 19 января встречают освящением воды; это одна из горных общин, которые окормляет священник Иоаким Гонсалес.",
 "Isang simbahang Orthodox Ruso sa Talas, Santa Maria, Davao del Sur, na nakatalaga sa Teopanya, ang Pagbibinyag kay Kristo sa Jordan. Ipinagdiriwang ang kapistahan nito tuwing ika-19 ng Enero sa pagbabasbas ng tubig; isa ito sa mga pamayanan sa kabundukan na pinaglilingkuran ni Padre Joachim Gonzales.")
D["mamakao-nativity-virgin"] = V("the Nativity of the Virgin Mary, born to the righteous Joachim and Anna", "Рождества Пресвятой Богородицы, родившейся у праведных Иоакима и Анны", "Pagsilang ng Birheng Maria, anak ng mga banal na sina Joaquin at Ana", None, _SM)
D["meocan-martyr-isidore"] = V("the Martyr Isidore", "мученика Исидора", "Martir na si San Isidoro", None, _ARAKAN)
D["santo-nino-luke"] = V("St Luke, the Evangelist and physician, who by tradition painted the first icons of the Mother of God", "апостола и евангелиста Луки, врача, по преданию написавшего первые иконы Богородицы", "San Lucas, ang Ebanghelista at manggagamot, na ayon sa tradisyon ay nagpinta ng mga unang ikon ng Ina ng Diyos", None, _ARAKAN)
D["malibatuan-anne"] = V("St Anne, mother of the Virgin Mary", "праведной Анны, матери Пресвятой Богородицы", "Santa Ana, ina ng Birheng Maria", None, _ARAKAN)
D["little-baguio-helena"] = V("St Helena, Equal-to-the-Apostles, mother of Constantine, who found the Cross of Christ in Jerusalem", "равноапостольной царицы Елены, матери Константина, обретшей Крест Христов в Иерусалиме", "Santa Elena, Kapantay ng mga Apostol, ina ni Constantino, na nakatagpo ng Krus ni Kristo sa Jerusalem", None, _ARAKAN)
D["mahongok-archangel-michael"] = V("the Archangel Michael", "Архангела Михаила", "Arkanghel Miguel", None, _ARAKAN)
D["makalangot-seraphim-sarov"] = V("St Seraphim of Sarov, the Russian elder who greeted everyone with \"Christ is risen, my joy!\"", "преподобного Серафима Саровского, встречавшего каждого словами «Христос воскресе, радость моя!»", "San Serafin ng Sarov, ang matandang monghe na Ruso na bumabati sa lahat ng \"Si Kristo ay nabuhay, aking kagalakan!\"", None, _ARAKAN)
D["salasang-peter-paul"] = V("the holy Apostles Peter and Paul", "святых первоверховных апостолов Петра и Павла", "mga banal na Apostol Pedro at Pablo", None, _ARAKAN)
D["arakan-nativity-theotokos"] = (
 "The Russian Orthodox church of the Nativity of the Theotokos in Arakan, North Cotabato, the centre of a cluster of Orthodox village communities in the hills of central Mindanao. Fr Moses Cahilig serves here.",
 "Русский православный храм Рождества Богородицы в Аракане (Северный Котабато) — центр группы православных сельских общин в холмах центрального Минданао. Здесь служит священник Моисей Кахилиг.",
 "Ang simbahang Orthodox Ruso ng Pagsilang ng Theotokos sa Arakan, North Cotabato, ang sentro ng isang pangkat ng mga pamayanang Orthodox sa mga nayon sa kaburulan ng gitnang Mindanao. Dito naglilingkod si Padre Moses Cahilig.")
D["magula-elijah-prophet"] = V("the Prophet Elijah, who was taken up to heaven in a chariot of fire", "пророка Илии, вознесённого на небо на огненной колеснице", "Propeta Elias, na iniakyat sa langit sa isang karwaheng apoy", ("Magula, Malungon (Sarangani)", "Магуле (Малунгон, Сарангани)", "Magula, Malungon (Sarangani)"), _SAR)
D["alabel-blessed-isidore-rostov"] = V("St Isidore of Rostov, the fifteenth-century fool-for-Christ", "блаженного Исидора Ростовского, Христа ради юродивого XV века", "San Isidoro ng Rostov, ang \"hangal alang-alang kay Kristo\" noong ika-15 siglo", ("Alabel, Sarangani", "Алабеле (Сарангани)", "Alabel, Sarangani"), _SAR)
D["maitum-icon-mother-god"] = V("an icon of the Mother of God", "иконы Божией Матери", "isang Ikon ng Ina ng Diyos", ("Maitum, Sarangani", "Майтуме (Сарангани)", "Maitum, Sarangani"), _SAR)
D["kayupo-nicholas-wonderworker"] = V("St Nicholas the Wonderworker", "святителя Николая Чудотворца", "San Nicolas na Mapaghimala", ("Kayupo, Kiamba (Sarangani)", "Каюпо (Киамба, Сарангани)", "Kayupo, Kiamba (Sarangani)"), _SAR)
D["kiamba-john-shanghai"] = V("St John of Shanghai and San Francisco, who in 1949 led thousands of Russian refugees from China to safety on Tubabao island in the Philippines", "святителя Иоанна Шанхайского, в 1949 году приведшего тысячи русских беженцев из Китая на филиппинский остров Тубабао", "San Juan ng Shanghai at San Francisco, na noong 1949 ay naghatid sa libu-libong Rusong refugee mula sa Tsina patungo sa kaligtasan sa isla ng Tubabao sa Pilipinas", ("Kiamba, Sarangani", "Киамбе (Сарангани)", "Kiamba, Sarangani"), _SAR)
D["banate-dormition-theotokos"] = (
 "A Russian Orthodox community in Banate, Sarangani, dedicated to the Dormition of the Theotokos, the falling-asleep of the Mother of God, served by Fr Joachim Gonzales.",
 "Русская православная община в Банате (Сарангани) в честь Успения Пресвятой Богородицы; её окормляет священник Иоаким Гонсалес.",
 "Isang pamayanang Orthodox Ruso sa Banate, Sarangani, na nakatalaga sa Pagkakatulog ng Theotokos, na pinaglilingkuran ni Padre Joachim Gonzales.")
D["lambayong-ignatius-god-bearer"] = V("St Ignatius the God-bearer, Bishop of Antioch, martyred in Rome around 107", "священномученика Игнатия Богоносца, епископа Антиохийского, пострадавшего в Риме около 107 года", "San Ignacio na Tagapagdala ng Diyos, Obispo ng Antioquia, na pinatay bilang martir sa Roma noong mga taong 107", ("Lambayong", "Ламбайонге", "Lambayong"), _SAR)
D["tampakan-catherine"] = V("the Great-martyr Catherine of Alexandria", "великомученицы Екатерины Александрийской", "Dakilang Martir na si Santa Catalina ng Alejandria", ("Tampakan, South Cotabato", "Тампакане (Южный Котабато)", "Tampakan, South Cotabato"), _SAR)
D["surigao-george-victory-bearer"] = (
 "A Russian Orthodox community in Surigao, in northeastern Mindanao, dedicated to St George the Victory-bearer, served by Fr Joachim Gonzales.",
 "Русская православная община в Суригао, на северо-востоке Минданао, во имя великомученика Георгия Победоносца; её окормляет священник Иоаким Гонсалес.",
 "Isang pamayanang Orthodox Ruso sa Surigao, sa hilagang-silangang Mindanao, na nakatalaga kay San Jorge na Nagtatagumpay, na pinaglilingkuran ni Padre Joachim Gonzales.")
D["j-p-laurel-vincent-lerins"] = (
 "A Russian Orthodox community at J.P. Laurel dedicated to St Vincent of Lérins, the fifth-century monk who defined the true faith as \"what has been believed everywhere, always and by all\". Fr Joachim Gonzales serves the community.",
 "Русская православная община в Х. П. Лорел во имя преподобного Викентия Леринского — монаха V века, определившего истинную веру как то, «во что верили повсюду, всегда и все». Её окормляет священник Иоаким Гонсалес.",
 "Isang pamayanang Orthodox Ruso sa J.P. Laurel na nakatalaga kay San Vicente ng Lérins, ang monghe noong ika-5 siglo na naglarawan sa tunay na pananampalataya bilang \"ang pinaniwalaan saanman, palagi, at ng lahat\". Pinaglilingkuran ito ni Padre Joachim Gonzales.")
D["palo-nicholas-serbia"] = (
 "A Russian Orthodox community in Palo, Leyte, dedicated to St Nikolai of Serbia (Velimirović), the twentieth-century bishop, preacher and writer. It is served by Fr Joachim Gonzales.",
 "Русская православная община в Пало (Лейте) во имя святителя Николая Сербского (Велимировича) — епископа, проповедника и писателя XX века. Её окормляет священник Иоаким Гонсалес.",
 "Isang pamayanang Orthodox Ruso sa Palo, Leyte, na nakatalaga kay San Nikolai ng Serbia (Velimirović), obispo, mangangaral at manunulat noong ika-20 siglo. Pinaglilingkuran ito ni Padre Joachim Gonzales.")
D["lawigue-mission-seraphim-sarov"] = (
 "A mission of St Seraphim of Sarov at Lawigue, Tayabas, in Quezon province on Luzon, part of the Russian Orthodox Diocese of the Philippines and Vietnam.",
 "Миссия преподобного Серафима Саровского в Лавиге (Таябас, провинция Кесон, Лусон) в составе Филиппинско-Вьетнамской епархии Русской Православной Церкви.",
 "Isang misyon ni San Serafin ng Sarov sa Lawigue, Tayabas, sa lalawigan ng Quezon sa Luzon, bahagi ng Diyosesis ng Pilipinas at Vietnam ng Simbahang Orthodox Ruso.")

# ---------------- Philippines: Ecumenical Patriarchate ----------------
D["paranaque-annunciation"] = (
 "The Annunciation Orthodox Cathedral in Sucat, Parañaque, was completed in 1996 in the Byzantine style and consecrated on 5 March 2000 by Ecumenical Patriarch Bartholomew, the first church in South-East Asia consecrated by an Ecumenical Patriarch. It grew from the Hellenic Orthodox Foundation set up in 1989 to build the first Greek Orthodox church in the Philippines, and today services are sung in English, Greek and Filipino.",
 "Благовещенский православный собор в Сукате (Параньяке) построен в византийском стиле в 1996 году и освящён 5 марта 2000 года Вселенским Патриархом Варфоломеем — это первый храм в Юго-Восточной Азии, освящённый Вселенским Патриархом. Он вырос из Эллинского православного фонда, созданного в 1989 году ради постройки первой греческой православной церкви на Филиппинах; сегодня богослужения совершаются на английском, греческом и филиппинском языках.",
 "Ang Annunciation Orthodox Cathedral sa Sucat, Parañaque, ay natapos noong 1996 sa istilong Byzantine at itinalaga noong ika-5 ng Marso 2000 ni Ekumenikong Patriarka Bartolome, ang kauna-unahang simbahan sa Timog-Silangang Asya na itinalaga ng isang Ekumenikong Patriarka. Nagmula ito sa Hellenic Orthodox Foundation na itinatag noong 1989 upang itayo ang unang simbahang Greek Orthodox sa Pilipinas, at ngayon ang mga serbisyo ay inaawit sa Ingles, Griyego at Filipino.")
D["cataingan-theotokos-monastery"] = (
 "The Theotokos Orthodox parish and monastery in Cataingan, Masbate, one of the earliest Filipino Orthodox communities of the Ecumenical Patriarchate; its church was consecrated in 2004 by Metropolitan Nikitas of Hong Kong and South-East Asia. Orthodox nuns live here alongside the parish.",
 "Православный приход и монастырь в честь Богородицы в Катаингане (Масбате) — одна из первых филиппинских православных общин Константинопольского Патриархата; храм освящён в 2004 году митрополитом Гонконгским и Юго-Восточноазиатским Никитой. Рядом с приходом живут православные монахини.",
 "Ang Theotokos Orthodox Parish at monasteryo sa Cataingan, Masbate, isa sa mga pinakaunang pamayanang Orthodox na Pilipino ng Ekumenikong Patriarkado; itinalaga ang simbahan nito noong 2004 ni Metropolitan Nikitas ng Hong Kong at Timog-Silangang Asya. Naninirahan dito ang mga madreng Orthodox kasama ng parokya.")
D["los-banos-trinity"] = (
 "The Holy Trinity Orthodox parish in Los Baños, Laguna, one of the first three parishes of the Exarchate of the Philippines of the Ecumenical Patriarchate, alongside the cathedral in Parañaque and the Theotokos parish in Cataingan.",
 "Православный приход Святой Троицы в Лос-Баньосе (Лагуна) — один из трёх первых приходов Филиппинского экзархата Константинопольского Патриархата наряду с собором в Параньяке и Богородичным приходом в Катаингане.",
 "Ang Holy Trinity Orthodox Parish sa Los Baños, Laguna, isa sa unang tatlong parokya ng Eksarkado ng Pilipinas ng Ekumenikong Patriarkado, kasama ng katedral sa Parañaque at ng parokyang Theotokos sa Cataingan.")
D["lake-sebu-resurrection"] = (
 "The Holy Resurrection Orthodox parish at Lake Sebu, South Cotabato, in the highland home of the T'boli people, a community of the Exarchate of the Philippines of the Ecumenical Patriarchate.",
 "Православный приход Воскресения Христова у озера Себу (Южный Котабато), на высокогорной родине народа т’боли, — община Филиппинского экзархата Константинопольского Патриархата.",
 "Ang Holy Resurrection Orthodox Parish sa Lake Sebu, South Cotabato, sa kabundukang tahanan ng mga T'boli, isang pamayanan ng Eksarkado ng Pilipinas ng Ekumenikong Patriarkado.")
D["hagonoy-isidore-chios"] = (
 "The Orthodox parish of St Isidore of Chios in Hagonoy, Davao del Sur. Its patron was a soldier martyred on the island of Chios in the third century; the parish belongs to the Exarchate of the Philippines of the Ecumenical Patriarchate.",
 "Православный приход святого Исидора Хиосского в Хагоное (Давао-дель-Сур). Его покровитель — воин, принявший мученическую кончину на острове Хиос в III веке; приход входит в Филиппинский экзархат Константинопольского Патриархата.",
 "Ang parokyang Orthodox ni San Isidoro ng Chios sa Hagonoy, Davao del Sur. Ang patron nito ay isang sundalong pinatay bilang martir sa isla ng Chios noong ika-3 siglo; kabilang ang parokya sa Eksarkado ng Pilipinas ng Ekumenikong Patriarkado.")
D["makati-george-chapel"] = (
 "The Orthodox chapel of St George in Makati, Metro Manila, a chapel of the Exarchate of the Philippines of the Ecumenical Patriarchate in the heart of the business district.",
 "Православная часовня святого Георгия в Макати (Большая Манила) — часовня Филиппинского экзархата Константинопольского Патриархата в самом центре делового района.",
 "Ang Orthodox na kapilya ni San Jorge sa Makati, Metro Manila, isang kapilya ng Eksarkado ng Pilipinas ng Ekumenikong Patriarkado sa puso ng distrito ng negosyo.")
D["quezon-city-nectarios-chapel"] = (
 "The Orthodox chapel of St Nectarios in Quezon City, dedicated to the bishop and wonderworker of Aegina (1846–1920), one of the most loved saints of modern Greece. It belongs to the Exarchate of the Philippines of the Ecumenical Patriarchate.",
 "Православная часовня святителя Нектария в Кесон-Сити, посвящённая епископу и чудотворцу Эгинскому (1846–1920), одному из самых любимых святых современной Греции. Входит в Филиппинский экзархат Константинопольского Патриархата.",
 "Ang Orthodox na kapilya ni San Nectario sa Lungsod Quezon, na nakatalaga sa obispo at mapaghimala ng Aegina (1846–1920), isa sa pinakaminamahal na santo ng makabagong Gresya. Kabilang ito sa Eksarkado ng Pilipinas ng Ekumenikong Patriarkado.")
D["sorsogon-eleftherios-chapel"] = (
 "The Orthodox chapel of St Eleftherios in Sorsogon, in the Bicol region, dedicated to the young second-century bishop and martyr. It belongs to the Exarchate of the Philippines of the Ecumenical Patriarchate.",
 "Православная часовня святого Елевферия в Сорсогоне (регион Бикол), посвящённая юному епископу и мученику II века. Входит в Филиппинский экзархат Константинопольского Патриархата.",
 "Ang Orthodox na kapilya ni San Eleuterio sa Sorsogon, sa rehiyon ng Bicol, na nakatalaga sa batang obispo at martir noong ika-2 siglo. Kabilang ito sa Eksarkado ng Pilipinas ng Ekumenikong Patriarkado.")
D["siniloan-cross"] = (
 "The Holy Cross Orthodox church in Siniloan, Laguna, a community of the Exarchate of the Philippines of the Ecumenical Patriarchate, dedicated to the life-giving Cross of Christ.",
 "Православная церковь Святого Креста в Синилоане (Лагуна) — община Филиппинского экзархата Константинопольского Патриархата, посвящённая Животворящему Кресту Христову.",
 "Ang Holy Cross Orthodox Church sa Siniloan, Laguna, isang pamayanan ng Eksarkado ng Pilipinas ng Ekumenikong Patriarkado, na nakatalaga sa nagbibigay-buhay na Krus ni Kristo.")

# ---------------- Philippines: Antiochian, ROCOR, Coptic ----------------
D["trece-martires-theotokos"] = (
 "The Holy Theotokos church in Trece Martires, Cavite, founded in 2012, the centre of the Antiochian Orthodox Christian Mission in the Philippines under the Archdiocese of Australia, New Zealand and the Philippines.",
 "Церковь Пресвятой Богородицы в Тресе-Мартирес (Кавите), основанная в 2012 году, — центр Антиохийской православной миссии на Филиппинах в составе Архиепископии Австралии, Новой Зеландии и Филиппин.",
 "Ang simbahang Holy Theotokos sa Trece Martires, Cavite, itinatag noong 2012, ang sentro ng Antiochian Orthodox Christian Mission sa Pilipinas sa ilalim ng Arsidiyosesis ng Australia, New Zealand at Pilipinas.")
D["tanza-mission"] = (
 "An Antiochian Orthodox mission in Tanza, Cavite, begun in 2013 as part of the Antiochian Archdiocese of Australia, New Zealand and the Philippines.",
 "Антиохийская православная миссия в Танзе (Кавите), начатая в 2013 году, в составе Антиохийской архиепископии Австралии, Новой Зеландии и Филиппин.",
 "Isang misyong Antiochian Orthodox sa Tanza, Cavite, na sinimulan noong 2013 bilang bahagi ng Arsidiyosesis ng Antioquia ng Australia, New Zealand at Pilipinas.")
D["matina-royal-martyrs-mission-center"] = (
 "The Holy Royal Martyrs Orthodox Mission Center in Matina, Davao City, of the Russian Orthodox Church Outside of Russia, dedicated to Tsar Nicholas II and his family. Details of its current activity could not be confirmed; information from the parish is welcome.",
 "Миссионерский центр святых Царственных мучеников в Матине (Давао) Русской Православной Церкви Заграницей, посвящённый императору Николаю II и его семье. Подтвердить сведения о его нынешней деятельности не удалось; будем благодарны за информацию от прихода.",
 "Ang Holy Royal Martyrs Orthodox Mission Center sa Matina, Lungsod ng Davao, ng Russian Orthodox Church Outside of Russia, na nakatalaga kay Tsar Nicolas II at sa kanyang pamilya. Hindi pa makumpirma ang kasalukuyang gawain nito; malugod naming tatanggapin ang impormasyon mula sa parokya.")
D["sta-maria-john-maximovitch-chapel"] = (
 "A chapel of the Russian Orthodox Church Outside of Russia in Santa Maria, Davao del Sur, dedicated to St John (Maximovitch) of Shanghai and San Francisco, who sheltered Russian refugees on Tubabao island in 1949. Details of its current activity could not be confirmed; information from the community is welcome.",
 "Часовня Русской Православной Церкви Заграницей в Санта-Марии (Давао-дель-Сур) во имя святителя Иоанна (Максимовича) Шанхайского и Сан-Францисского, укрывавшего русских беженцев на острове Тубабао в 1949 году. Подтвердить сведения о её нынешней деятельности не удалось; будем благодарны за информацию от общины.",
 "Isang kapilya ng Russian Orthodox Church Outside of Russia sa Santa Maria, Davao del Sur, na nakatalaga kay San Juan (Maximovitch) ng Shanghai at San Francisco, na kumanlong sa mga Rusong refugee sa isla ng Tubabao noong 1949. Hindi pa makumpirma ang kasalukuyang gawain nito; malugod naming tatanggapin ang impormasyon mula sa pamayanan.")
D["manila-mary-mark-coptic"] = (
 "The Coptic Orthodox church of Manila, dedicated to the Virgin Mary and St Mark the Evangelist, keeping the liturgy and fasts of the Church of Alexandria in the Philippine capital.",
 "Коптская православная церковь Манилы во имя Девы Марии и святого евангелиста Марка, сохраняющая богослужение и посты Александрийской Церкви в филиппинской столице.",
 "Ang simbahang Coptic Orthodox ng Maynila, na nakatalaga sa Birheng Maria at kay San Marcos na Ebanghelista, na nag-iingat ng liturhiya at mga ayuno ng Simbahan ng Alejandria sa kabisera ng Pilipinas.")
D["tacloban-mark-coptic"] = (
 "The Coptic Orthodox church of St Mark in Tacloban, Leyte, a community of the Coptic Orthodox Church in the Eastern Visayas.",
 "Коптская православная церковь святого Марка в Таклобане (Лейте) — община Коптской Православной Церкви в Восточных Висайях.",
 "Ang simbahang Coptic Orthodox ni San Marcos sa Tacloban, Leyte, isang pamayanan ng Simbahang Coptic Orthodox sa Silangang Kabisayaan.")
