// 영업소 권역 날씨 — .github/scripts/update_weather.py가 매시간 자동 갱신 (기상청 단기예보·중기예보)
const WEATHER = {
 "updated": "2026-12-18 05:21",
 "base": "12/18 05:00",
 "source": "기상청 단기예보",
 "regions": [
  {
   "office": "부산",
   "city": "부산",
   "days": [
    {
     "date": "2026-12-18",
     "label": "오늘",
     "dow": "금",
     "tmin": 2,
     "tmax": 10,
     "pop": 30,
     "wx": "맑음",
     "icon": "☀️"
    },
    {
     "date": "2026-12-19",
     "label": "내일",
     "dow": "토",
     "tmin": 2,
     "tmax": 10,
     "pop": 30,
     "wx": "흐림",
     "icon": "☁️"
    },
    {
     "date": "2026-12-20",
     "label": "20(일)",
     "dow": "일",
     "tmin": 3,
     "tmax": 7,
     "pop": 60,
     "wx": "비",
     "icon": "🌧️"
    },
    {
     "date": "2026-12-21",
     "label": "21(월)",
     "dow": "월",
     "tmin": 4,
     "tmax": 9,
     "pop": 60,
     "wx": "비",
     "icon": "🌧️"
    }
   ]
  },
  {
   "office": "울산",
   "city": "울산",
   "days": [
    {
     "date": "2026-12-18",
     "label": "오늘",
     "dow": "금",
     "tmin": 3,
     "tmax": 11,
     "pop": 30,
     "wx": "맑음",
     "icon": "☀️"
    },
    {
     "date": "2026-12-19",
     "label": "내일",
     "dow": "토",
     "tmin": 2,
     "tmax": 9,
     "pop": 30,
     "wx": "맑음",
     "icon": "☀️"
    },
    {
     "date": "2026-12-20",
     "label": "20(일)",
     "dow": "일",
     "tmin": 3,
     "tmax": 7,
     "pop": 60,
     "wx": "비/눈",
     "icon": "🌨️"
    },
    {
     "date": "2026-12-21",
     "label": "21(월)",
     "dow": "월",
     "tmin": 3,
     "tmax": 9,
     "pop": 60,
     "wx": "비",
     "icon": "🌧️"
    }
   ]
  },
  {
   "office": "경남동부",
   "city": "창원",
   "days": [
    {
     "date": "2026-12-18",
     "label": "오늘",
     "dow": "금",
     "tmin": 1,
     "tmax": 10,
     "pop": 30,
     "wx": "맑음",
     "icon": "☀️"
    },
    {
     "date": "2026-12-19",
     "label": "내일",
     "dow": "토",
     "tmin": 1,
     "tmax": 7,
     "pop": 30,
     "wx": "맑음",
     "icon": "☀️"
    },
    {
     "date": "2026-12-20",
     "label": "20(일)",
     "dow": "일",
     "tmin": 1,
     "tmax": 5,
     "pop": 60,
     "wx": "비",
     "icon": "🌧️"
    },
    {
     "date": "2026-12-21",
     "label": "21(월)",
     "dow": "월",
     "tmin": 2,
     "tmax": 7,
     "pop": 60,
     "wx": "비/눈",
     "icon": "🌨️"
    }
   ]
  },
  {
   "office": "경남서부",
   "city": "진주",
   "days": [
    {
     "date": "2026-12-18",
     "label": "오늘",
     "dow": "금",
     "tmin": -2,
     "tmax": 10,
     "pop": 30,
     "wx": "맑음",
     "icon": "☀️"
    },
    {
     "date": "2026-12-19",
     "label": "내일",
     "dow": "토",
     "tmin": 0,
     "tmax": 8,
     "pop": 30,
     "wx": "흐림",
     "icon": "☁️"
    },
    {
     "date": "2026-12-20",
     "label": "20(일)",
     "dow": "일",
     "tmin": 1,
     "tmax": 6,
     "pop": 60,
     "wx": "비",
     "icon": "🌧️"
    },
    {
     "date": "2026-12-21",
     "label": "21(월)",
     "dow": "월",
     "tmin": 0,
     "tmax": 8,
     "pop": 60,
     "wx": "비/눈",
     "icon": "🌨️"
    }
   ]
  },
  {
   "office": "경북동부",
   "city": "포항",
   "days": [
    {
     "date": "2026-12-18",
     "label": "오늘",
     "dow": "금",
     "tmin": 3,
     "tmax": 10,
     "pop": 20,
     "wx": "맑음",
     "icon": "☀️"
    },
    {
     "date": "2026-12-19",
     "label": "내일",
     "dow": "토",
     "tmin": 0,
     "tmax": 8,
     "pop": 30,
     "wx": "맑음",
     "icon": "☀️"
    },
    {
     "date": "2026-12-20",
     "label": "20(일)",
     "dow": "일",
     "tmin": 2,
     "tmax": 7,
     "pop": 60,
     "wx": "비/눈",
     "icon": "🌨️"
    },
    {
     "date": "2026-12-21",
     "label": "21(월)",
     "dow": "월",
     "tmin": 2,
     "tmax": 8,
     "pop": 60,
     "wx": "비",
     "icon": "🌧️"
    }
   ]
  },
  {
   "office": "경북서부",
   "city": "대구",
   "days": [
    {
     "date": "2026-12-18",
     "label": "오늘",
     "dow": "금",
     "tmin": 2,
     "tmax": 8,
     "pop": 20,
     "wx": "맑음",
     "icon": "☀️"
    },
    {
     "date": "2026-12-19",
     "label": "내일",
     "dow": "토",
     "tmin": -2,
     "tmax": 5,
     "pop": 30,
     "wx": "맑음",
     "icon": "☀️"
    },
    {
     "date": "2026-12-20",
     "label": "20(일)",
     "dow": "일",
     "tmin": -2,
     "tmax": 3,
     "pop": 60,
     "wx": "비/눈",
     "icon": "🌨️"
    },
    {
     "date": "2026-12-21",
     "label": "21(월)",
     "dow": "월",
     "tmin": -1,
     "tmax": 6,
     "pop": 60,
     "wx": "비/눈",
     "icon": "🌨️"
    }
   ]
  }
 ]
};
