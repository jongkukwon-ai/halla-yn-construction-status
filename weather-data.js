// 영업소 권역 날씨 — .github/scripts/update_weather.py가 매시간 자동 갱신 (기상청 단기예보)
const WEATHER = {
 "updated": "2026-11-30 11:20",
 "base": "11/30 11:00",
 "source": "기상청 단기예보",
 "regions": [
  {
   "office": "부산",
   "city": "부산",
   "days": [
    {
     "date": "2026-11-30",
     "label": "오늘",
     "dow": "월",
     "tmin": 4,
     "tmax": 18,
     "pop": 0,
     "wx": "맑음",
     "icon": "☀️"
    },
    {
     "date": "2026-12-01",
     "label": "내일",
     "dow": "화",
     "tmin": 12,
     "tmax": 19,
     "pop": 0,
     "wx": "맑음",
     "icon": "☀️"
    },
    {
     "date": "2026-12-02",
     "label": "모레",
     "dow": "수",
     "tmin": 7,
     "tmax": 19,
     "pop": 30,
     "wx": "맑음",
     "icon": "☀️"
    },
    {
     "date": "2026-12-03",
     "label": "글피",
     "dow": "목",
     "tmin": 12,
     "tmax": 21,
     "pop": 30,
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
     "date": "2026-11-30",
     "label": "오늘",
     "dow": "월",
     "tmin": 3,
     "tmax": 19,
     "pop": 0,
     "wx": "맑음",
     "icon": "☀️"
    },
    {
     "date": "2026-12-01",
     "label": "내일",
     "dow": "화",
     "tmin": 10,
     "tmax": 19,
     "pop": 0,
     "wx": "맑음",
     "icon": "☀️"
    },
    {
     "date": "2026-12-02",
     "label": "모레",
     "dow": "수",
     "tmin": 4,
     "tmax": 19,
     "pop": 30,
     "wx": "맑음",
     "icon": "☀️"
    },
    {
     "date": "2026-12-03",
     "label": "글피",
     "dow": "목",
     "tmin": 11,
     "tmax": 21,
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
     "date": "2026-11-30",
     "label": "오늘",
     "dow": "월",
     "tmin": 2,
     "tmax": 18,
     "pop": 0,
     "wx": "맑음",
     "icon": "☀️"
    },
    {
     "date": "2026-12-01",
     "label": "내일",
     "dow": "화",
     "tmin": 9,
     "tmax": 19,
     "pop": 30,
     "wx": "맑음",
     "icon": "☀️"
    },
    {
     "date": "2026-12-02",
     "label": "모레",
     "dow": "수",
     "tmin": 4,
     "tmax": 18,
     "pop": 30,
     "wx": "맑음",
     "icon": "☀️"
    },
    {
     "date": "2026-12-03",
     "label": "글피",
     "dow": "목",
     "tmin": 11,
     "tmax": 20,
     "pop": 30,
     "wx": "구름많음",
     "icon": "⛅"
    }
   ]
  },
  {
   "office": "경남서부",
   "city": "진주",
   "days": [
    {
     "date": "2026-11-30",
     "label": "오늘",
     "dow": "월",
     "tmin": 0,
     "tmax": 17,
     "pop": 0,
     "wx": "맑음",
     "icon": "☀️"
    },
    {
     "date": "2026-12-01",
     "label": "내일",
     "dow": "화",
     "tmin": 7,
     "tmax": 19,
     "pop": 0,
     "wx": "맑음",
     "icon": "☀️"
    },
    {
     "date": "2026-12-02",
     "label": "모레",
     "dow": "수",
     "tmin": 2,
     "tmax": 19,
     "pop": 30,
     "wx": "맑음",
     "icon": "☀️"
    },
    {
     "date": "2026-12-03",
     "label": "글피",
     "dow": "목",
     "tmin": 9,
     "tmax": 20,
     "pop": 30,
     "wx": "구름많음",
     "icon": "⛅"
    }
   ]
  },
  {
   "office": "경북동부",
   "city": "포항",
   "days": [
    {
     "date": "2026-11-30",
     "label": "오늘",
     "dow": "월",
     "tmin": 0,
     "tmax": 19,
     "pop": 0,
     "wx": "맑음",
     "icon": "☀️"
    },
    {
     "date": "2026-12-01",
     "label": "내일",
     "dow": "화",
     "tmin": 9,
     "tmax": 19,
     "pop": 0,
     "wx": "맑음",
     "icon": "☀️"
    },
    {
     "date": "2026-12-02",
     "label": "모레",
     "dow": "수",
     "tmin": 1,
     "tmax": 19,
     "pop": 0,
     "wx": "맑음",
     "icon": "☀️"
    },
    {
     "date": "2026-12-03",
     "label": "글피",
     "dow": "목",
     "tmin": 8,
     "tmax": 20,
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
     "date": "2026-11-30",
     "label": "오늘",
     "dow": "월",
     "tmin": 0,
     "tmax": 16,
     "pop": 0,
     "wx": "맑음",
     "icon": "☀️"
    },
    {
     "date": "2026-12-01",
     "label": "내일",
     "dow": "화",
     "tmin": 8,
     "tmax": 16,
     "pop": 20,
     "wx": "맑음",
     "icon": "☀️"
    },
    {
     "date": "2026-12-02",
     "label": "모레",
     "dow": "수",
     "tmin": 2,
     "tmax": 17,
     "pop": 20,
     "wx": "맑음",
     "icon": "☀️"
    },
    {
     "date": "2026-12-03",
     "label": "글피",
     "dow": "목",
     "tmin": 8,
     "tmax": 19,
     "pop": 30,
     "wx": "흐림",
     "icon": "☁️"
    }
   ]
  }
 ]
};
