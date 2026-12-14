// 영업소 권역 날씨 — .github/scripts/update_weather.py가 매시간 자동 갱신 (기상청 단기예보·중기예보)
const WEATHER = {
 "updated": "2026-12-15 02:21",
 "base": "12/15 02:00",
 "source": "기상청 단기예보",
 "regions": [
  {
   "office": "부산",
   "city": "부산",
   "days": [
    {
     "date": "2026-12-15",
     "label": "오늘",
     "dow": "화",
     "tmin": 6,
     "tmax": 10,
     "pop": 60,
     "wx": "비",
     "icon": "🌧️"
    },
    {
     "date": "2026-12-16",
     "label": "내일",
     "dow": "수",
     "tmin": 6,
     "tmax": 11,
     "pop": 60,
     "wx": "비",
     "icon": "🌧️"
    },
    {
     "date": "2026-12-17",
     "label": "17(목)",
     "dow": "목",
     "tmin": 8,
     "tmax": 12,
     "pop": 60,
     "wx": "비",
     "icon": "🌧️"
    },
    {
     "date": "2026-12-18",
     "label": "18(금)",
     "dow": "금",
     "tmin": 3,
     "tmax": 10,
     "pop": 20,
     "wx": "맑음",
     "icon": "☀️"
    }
   ]
  },
  {
   "office": "울산",
   "city": "울산",
   "days": [
    {
     "date": "2026-12-15",
     "label": "오늘",
     "dow": "화",
     "tmin": 5,
     "tmax": 9,
     "pop": 60,
     "wx": "비",
     "icon": "🌧️"
    },
    {
     "date": "2026-12-16",
     "label": "내일",
     "dow": "수",
     "tmin": 5,
     "tmax": 11,
     "pop": 60,
     "wx": "비",
     "icon": "🌧️"
    },
    {
     "date": "2026-12-17",
     "label": "17(목)",
     "dow": "목",
     "tmin": 9,
     "tmax": 13,
     "pop": 60,
     "wx": "비",
     "icon": "🌧️"
    },
    {
     "date": "2026-12-18",
     "label": "18(금)",
     "dow": "금",
     "tmin": 3,
     "tmax": 11,
     "pop": 20,
     "wx": "맑음",
     "icon": "☀️"
    }
   ]
  },
  {
   "office": "경남동부",
   "city": "창원",
   "days": [
    {
     "date": "2026-12-15",
     "label": "오늘",
     "dow": "화",
     "tmin": 5,
     "tmax": 10,
     "pop": 30,
     "wx": "구름많음",
     "icon": "⛅"
    },
    {
     "date": "2026-12-16",
     "label": "내일",
     "dow": "수",
     "tmin": 4,
     "tmax": 10,
     "pop": 60,
     "wx": "비",
     "icon": "🌧️"
    },
    {
     "date": "2026-12-17",
     "label": "17(목)",
     "dow": "목",
     "tmin": 7,
     "tmax": 10,
     "pop": 60,
     "wx": "비",
     "icon": "🌧️"
    },
    {
     "date": "2026-12-18",
     "label": "18(금)",
     "dow": "금",
     "tmin": 1,
     "tmax": 9,
     "pop": 10,
     "wx": "맑음",
     "icon": "☀️"
    }
   ]
  },
  {
   "office": "경남서부",
   "city": "진주",
   "days": [
    {
     "date": "2026-12-15",
     "label": "오늘",
     "dow": "화",
     "tmin": 4,
     "tmax": 10,
     "pop": 30,
     "wx": "흐림",
     "icon": "☁️"
    },
    {
     "date": "2026-12-16",
     "label": "내일",
     "dow": "수",
     "tmin": 4,
     "tmax": 10,
     "pop": 60,
     "wx": "비",
     "icon": "🌧️"
    },
    {
     "date": "2026-12-17",
     "label": "17(목)",
     "dow": "목",
     "tmin": 6,
     "tmax": 10,
     "pop": 60,
     "wx": "비",
     "icon": "🌧️"
    },
    {
     "date": "2026-12-18",
     "label": "18(금)",
     "dow": "금",
     "tmin": -1,
     "tmax": 10,
     "pop": 10,
     "wx": "맑음",
     "icon": "☀️"
    }
   ]
  },
  {
   "office": "경북동부",
   "city": "포항",
   "days": [
    {
     "date": "2026-12-15",
     "label": "오늘",
     "dow": "화",
     "tmin": 5,
     "tmax": 8,
     "pop": 30,
     "wx": "흐림",
     "icon": "☁️"
    },
    {
     "date": "2026-12-16",
     "label": "내일",
     "dow": "수",
     "tmin": 5,
     "tmax": 10,
     "pop": 60,
     "wx": "비",
     "icon": "🌧️"
    },
    {
     "date": "2026-12-17",
     "label": "17(목)",
     "dow": "목",
     "tmin": 7,
     "tmax": 12,
     "pop": 60,
     "wx": "비",
     "icon": "🌧️"
    },
    {
     "date": "2026-12-18",
     "label": "18(금)",
     "dow": "금",
     "tmin": 3,
     "tmax": 10,
     "pop": 20,
     "wx": "맑음",
     "icon": "☀️"
    }
   ]
  },
  {
   "office": "경북서부",
   "city": "대구",
   "days": [
    {
     "date": "2026-12-15",
     "label": "오늘",
     "dow": "화",
     "tmin": 4,
     "tmax": 8,
     "pop": 30,
     "wx": "흐림",
     "icon": "☁️"
    },
    {
     "date": "2026-12-16",
     "label": "내일",
     "dow": "수",
     "tmin": 3,
     "tmax": 9,
     "pop": 60,
     "wx": "비",
     "icon": "🌧️"
    },
    {
     "date": "2026-12-17",
     "label": "17(목)",
     "dow": "목",
     "tmin": 5,
     "tmax": 9,
     "pop": 60,
     "wx": "비",
     "icon": "🌧️"
    },
    {
     "date": "2026-12-18",
     "label": "18(금)",
     "dow": "금",
     "tmin": 2,
     "tmax": 6,
     "pop": 20,
     "wx": "맑음",
     "icon": "☀️"
    }
   ]
  }
 ]
};
