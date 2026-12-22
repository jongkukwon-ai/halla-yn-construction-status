// 영업소 권역 날씨 — .github/scripts/update_weather.py가 매시간 자동 갱신 (기상청 단기예보·중기예보)
const WEATHER = {
 "updated": "2026-12-22 11:22",
 "base": "12/22 11:00",
 "source": "기상청 단기예보",
 "regions": [
  {
   "office": "부산",
   "city": "부산",
   "days": [
    {
     "date": "2026-12-22",
     "label": "오늘",
     "dow": "화",
     "tmin": -1,
     "tmax": 9,
     "pop": 0,
     "wx": "맑음",
     "icon": "☀️"
    },
    {
     "date": "2026-12-23",
     "label": "내일",
     "dow": "수",
     "tmin": 1,
     "tmax": 10,
     "pop": 20,
     "wx": "구름많음",
     "icon": "⛅"
    },
    {
     "date": "2026-12-24",
     "label": "24(목)",
     "dow": "목",
     "tmin": 2,
     "tmax": 12,
     "pop": 30,
     "wx": "맑음",
     "icon": "☀️"
    },
    {
     "date": "2026-12-25",
     "label": "25(금)",
     "dow": "금",
     "tmin": 5,
     "tmax": 9,
     "pop": 30,
     "wx": "흐림",
     "icon": "☁️"
    },
    {
     "date": "2026-12-26",
     "label": "26(토)",
     "dow": "토",
     "tmin": -4,
     "tmax": 1,
     "pop": 10,
     "wx": "맑음",
     "icon": "☀️",
     "mid": true
    },
    {
     "date": "2026-12-27",
     "label": "27(일)",
     "dow": "일",
     "tmin": -6,
     "tmax": 3,
     "pop": 10,
     "wx": "맑음",
     "icon": "☀️",
     "mid": true
    },
    {
     "date": "2026-12-28",
     "label": "28(월)",
     "dow": "월",
     "tmin": -3,
     "tmax": 6,
     "pop": 10,
     "wx": "맑음",
     "icon": "☀️",
     "mid": true
    },
    {
     "date": "2026-12-29",
     "label": "29(화)",
     "dow": "화",
     "tmin": -1,
     "tmax": 7,
     "pop": 10,
     "wx": "맑음",
     "icon": "☀️",
     "mid": true
    },
    {
     "date": "2026-12-30",
     "label": "30(수)",
     "dow": "수",
     "tmin": 0,
     "tmax": 7,
     "pop": 10,
     "wx": "맑음",
     "icon": "☀️",
     "mid": true
    },
    {
     "date": "2026-12-31",
     "label": "31(목)",
     "dow": "목",
     "tmin": -1,
     "tmax": 6,
     "pop": 10,
     "wx": "맑음",
     "icon": "☀️",
     "mid": true
    }
   ]
  },
  {
   "office": "울산",
   "city": "울산",
   "days": [
    {
     "date": "2026-12-22",
     "label": "오늘",
     "dow": "화",
     "tmin": -1,
     "tmax": 9,
     "pop": 0,
     "wx": "맑음",
     "icon": "☀️"
    },
    {
     "date": "2026-12-23",
     "label": "내일",
     "dow": "수",
     "tmin": 0,
     "tmax": 11,
     "pop": 20,
     "wx": "맑음",
     "icon": "☀️"
    },
    {
     "date": "2026-12-24",
     "label": "24(목)",
     "dow": "목",
     "tmin": 1,
     "tmax": 12,
     "pop": 30,
     "wx": "맑음",
     "icon": "☀️"
    },
    {
     "date": "2026-12-25",
     "label": "25(금)",
     "dow": "금",
     "tmin": 4,
     "tmax": 9,
     "pop": 30,
     "wx": "흐림",
     "icon": "☁️"
    },
    {
     "date": "2026-12-26",
     "label": "26(토)",
     "dow": "토",
     "tmin": -5,
     "tmax": 0,
     "pop": 10,
     "wx": "맑음",
     "icon": "☀️",
     "mid": true
    },
    {
     "date": "2026-12-27",
     "label": "27(일)",
     "dow": "일",
     "tmin": -7,
     "tmax": 3,
     "pop": 10,
     "wx": "맑음",
     "icon": "☀️",
     "mid": true
    },
    {
     "date": "2026-12-28",
     "label": "28(월)",
     "dow": "월",
     "tmin": -4,
     "tmax": 6,
     "pop": 10,
     "wx": "맑음",
     "icon": "☀️",
     "mid": true
    },
    {
     "date": "2026-12-29",
     "label": "29(화)",
     "dow": "화",
     "tmin": -3,
     "tmax": 7,
     "pop": 10,
     "wx": "맑음",
     "icon": "☀️",
     "mid": true
    },
    {
     "date": "2026-12-30",
     "label": "30(수)",
     "dow": "수",
     "tmin": -1,
     "tmax": 6,
     "pop": 10,
     "wx": "맑음",
     "icon": "☀️",
     "mid": true
    },
    {
     "date": "2026-12-31",
     "label": "31(목)",
     "dow": "목",
     "tmin": -2,
     "tmax": 6,
     "pop": 10,
     "wx": "맑음",
     "icon": "☀️",
     "mid": true
    }
   ]
  },
  {
   "office": "경남동부",
   "city": "창원",
   "days": [
    {
     "date": "2026-12-22",
     "label": "오늘",
     "dow": "화",
     "tmin": -4,
     "tmax": 9,
     "pop": 20,
     "wx": "맑음",
     "icon": "☀️"
    },
    {
     "date": "2026-12-23",
     "label": "내일",
     "dow": "수",
     "tmin": -1,
     "tmax": 9,
     "pop": 20,
     "wx": "맑음",
     "icon": "☀️"
    },
    {
     "date": "2026-12-24",
     "label": "24(목)",
     "dow": "목",
     "tmin": 0,
     "tmax": 11,
     "pop": 30,
     "wx": "맑음",
     "icon": "☀️"
    },
    {
     "date": "2026-12-25",
     "label": "25(금)",
     "dow": "금",
     "tmin": 3,
     "tmax": 7,
     "pop": 30,
     "wx": "흐림",
     "icon": "☁️"
    },
    {
     "date": "2026-12-26",
     "label": "26(토)",
     "dow": "토",
     "tmin": -4,
     "tmax": 1,
     "pop": 10,
     "wx": "맑음",
     "icon": "☀️",
     "mid": true
    },
    {
     "date": "2026-12-27",
     "label": "27(일)",
     "dow": "일",
     "tmin": -6,
     "tmax": 3,
     "pop": 10,
     "wx": "맑음",
     "icon": "☀️",
     "mid": true
    },
    {
     "date": "2026-12-28",
     "label": "28(월)",
     "dow": "월",
     "tmin": -4,
     "tmax": 6,
     "pop": 10,
     "wx": "맑음",
     "icon": "☀️",
     "mid": true
    },
    {
     "date": "2026-12-29",
     "label": "29(화)",
     "dow": "화",
     "tmin": -2,
     "tmax": 7,
     "pop": 10,
     "wx": "맑음",
     "icon": "☀️",
     "mid": true
    },
    {
     "date": "2026-12-30",
     "label": "30(수)",
     "dow": "수",
     "tmin": -1,
     "tmax": 7,
     "pop": 10,
     "wx": "맑음",
     "icon": "☀️",
     "mid": true
    },
    {
     "date": "2026-12-31",
     "label": "31(목)",
     "dow": "목",
     "tmin": -2,
     "tmax": 6,
     "pop": 10,
     "wx": "맑음",
     "icon": "☀️",
     "mid": true
    }
   ]
  },
  {
   "office": "경남서부",
   "city": "진주",
   "days": [
    {
     "date": "2026-12-22",
     "label": "오늘",
     "dow": "화",
     "tmin": -6,
     "tmax": 9,
     "pop": 20,
     "wx": "맑음",
     "icon": "☀️"
    },
    {
     "date": "2026-12-23",
     "label": "내일",
     "dow": "수",
     "tmin": -2,
     "tmax": 9,
     "pop": 20,
     "wx": "맑음",
     "icon": "☀️"
    },
    {
     "date": "2026-12-24",
     "label": "24(목)",
     "dow": "목",
     "tmin": -2,
     "tmax": 11,
     "pop": 30,
     "wx": "맑음",
     "icon": "☀️"
    },
    {
     "date": "2026-12-25",
     "label": "25(금)",
     "dow": "금",
     "tmin": 1,
     "tmax": 8,
     "pop": 30,
     "wx": "구름많음",
     "icon": "⛅"
    },
    {
     "date": "2026-12-26",
     "label": "26(토)",
     "dow": "토",
     "tmin": -4,
     "tmax": 1,
     "pop": 10,
     "wx": "맑음",
     "icon": "☀️",
     "mid": true
    },
    {
     "date": "2026-12-27",
     "label": "27(일)",
     "dow": "일",
     "tmin": -8,
     "tmax": 3,
     "pop": 10,
     "wx": "맑음",
     "icon": "☀️",
     "mid": true
    },
    {
     "date": "2026-12-28",
     "label": "28(월)",
     "dow": "월",
     "tmin": -5,
     "tmax": 6,
     "pop": 10,
     "wx": "맑음",
     "icon": "☀️",
     "mid": true
    },
    {
     "date": "2026-12-29",
     "label": "29(화)",
     "dow": "화",
     "tmin": -4,
     "tmax": 7,
     "pop": 10,
     "wx": "맑음",
     "icon": "☀️",
     "mid": true
    },
    {
     "date": "2026-12-30",
     "label": "30(수)",
     "dow": "수",
     "tmin": -3,
     "tmax": 7,
     "pop": 10,
     "wx": "맑음",
     "icon": "☀️",
     "mid": true
    },
    {
     "date": "2026-12-31",
     "label": "31(목)",
     "dow": "목",
     "tmin": -3,
     "tmax": 7,
     "pop": 10,
     "wx": "맑음",
     "icon": "☀️",
     "mid": true
    }
   ]
  },
  {
   "office": "경북동부",
   "city": "포항",
   "days": [
    {
     "date": "2026-12-22",
     "label": "오늘",
     "dow": "화",
     "tmin": -2,
     "tmax": 9,
     "pop": 0,
     "wx": "맑음",
     "icon": "☀️"
    },
    {
     "date": "2026-12-23",
     "label": "내일",
     "dow": "수",
     "tmin": -2,
     "tmax": 11,
     "pop": 20,
     "wx": "맑음",
     "icon": "☀️"
    },
    {
     "date": "2026-12-24",
     "label": "24(목)",
     "dow": "목",
     "tmin": 0,
     "tmax": 12,
     "pop": 30,
     "wx": "맑음",
     "icon": "☀️"
    },
    {
     "date": "2026-12-25",
     "label": "25(금)",
     "dow": "금",
     "tmin": 3,
     "tmax": 8,
     "pop": 30,
     "wx": "흐림",
     "icon": "☁️"
    },
    {
     "date": "2026-12-26",
     "label": "26(토)",
     "dow": "토",
     "tmin": -6,
     "tmax": 0,
     "pop": 10,
     "wx": "맑음",
     "icon": "☀️",
     "mid": true
    },
    {
     "date": "2026-12-27",
     "label": "27(일)",
     "dow": "일",
     "tmin": -7,
     "tmax": 2,
     "pop": 10,
     "wx": "맑음",
     "icon": "☀️",
     "mid": true
    },
    {
     "date": "2026-12-28",
     "label": "28(월)",
     "dow": "월",
     "tmin": -4,
     "tmax": 5,
     "pop": 10,
     "wx": "맑음",
     "icon": "☀️",
     "mid": true
    },
    {
     "date": "2026-12-29",
     "label": "29(화)",
     "dow": "화",
     "tmin": -3,
     "tmax": 7,
     "pop": 10,
     "wx": "맑음",
     "icon": "☀️",
     "mid": true
    },
    {
     "date": "2026-12-30",
     "label": "30(수)",
     "dow": "수",
     "tmin": -2,
     "tmax": 6,
     "pop": 10,
     "wx": "맑음",
     "icon": "☀️",
     "mid": true
    },
    {
     "date": "2026-12-31",
     "label": "31(목)",
     "dow": "목",
     "tmin": -3,
     "tmax": 6,
     "pop": 10,
     "wx": "맑음",
     "icon": "☀️",
     "mid": true
    }
   ]
  },
  {
   "office": "경북서부",
   "city": "대구",
   "days": [
    {
     "date": "2026-12-22",
     "label": "오늘",
     "dow": "화",
     "tmin": -4,
     "tmax": 7,
     "pop": 0,
     "wx": "맑음",
     "icon": "☀️"
    },
    {
     "date": "2026-12-23",
     "label": "내일",
     "dow": "수",
     "tmin": -2,
     "tmax": 9,
     "pop": 20,
     "wx": "맑음",
     "icon": "☀️"
    },
    {
     "date": "2026-12-24",
     "label": "24(목)",
     "dow": "목",
     "tmin": 0,
     "tmax": 10,
     "pop": 30,
     "wx": "맑음",
     "icon": "☀️"
    },
    {
     "date": "2026-12-25",
     "label": "25(금)",
     "dow": "금",
     "tmin": 1,
     "tmax": 5,
     "pop": 30,
     "wx": "흐림",
     "icon": "☁️"
    },
    {
     "date": "2026-12-26",
     "label": "26(토)",
     "dow": "토",
     "tmin": -8,
     "tmax": -2,
     "pop": 10,
     "wx": "맑음",
     "icon": "☀️",
     "mid": true
    },
    {
     "date": "2026-12-27",
     "label": "27(일)",
     "dow": "일",
     "tmin": -9,
     "tmax": 1,
     "pop": 10,
     "wx": "맑음",
     "icon": "☀️",
     "mid": true
    },
    {
     "date": "2026-12-28",
     "label": "28(월)",
     "dow": "월",
     "tmin": -5,
     "tmax": 4,
     "pop": 10,
     "wx": "맑음",
     "icon": "☀️",
     "mid": true
    },
    {
     "date": "2026-12-29",
     "label": "29(화)",
     "dow": "화",
     "tmin": -4,
     "tmax": 6,
     "pop": 10,
     "wx": "맑음",
     "icon": "☀️",
     "mid": true
    },
    {
     "date": "2026-12-30",
     "label": "30(수)",
     "dow": "수",
     "tmin": -3,
     "tmax": 5,
     "pop": 10,
     "wx": "맑음",
     "icon": "☀️",
     "mid": true
    },
    {
     "date": "2026-12-31",
     "label": "31(목)",
     "dow": "목",
     "tmin": -4,
     "tmax": 4,
     "pop": 10,
     "wx": "맑음",
     "icon": "☀️",
     "mid": true
    }
   ]
  }
 ],
 "mid_base": "12/21 18:00"
};
