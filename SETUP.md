# Puzzle Bot – הגדרה חד־פעמית (כ‑30 דקות, הכול חינם)

אחרי ההגדרה הבוט רץ לבד פעמיים ביום (11:17 ו‑18:43 שעון ניו יורק), יוצר סרטון חדש ומעלה אותו ל‑YouTube Shorts ול‑Instagram Reels.

## 1. GitHub
1. צור חשבון ב‑github.com (אם אין לך).
2. צור repository חדש **Public**, כי ב‑Public הדקות של Actions חינמיות ללא הגבלה.
3. העלה אליו את כל הקבצים מהתיקייה (Add file → Upload files), כולל התיקייה `.github`.

## 2. YouTube
1. היכנס ל‑console.cloud.google.com וצור פרויקט חדש.
2. ב‑APIs & Services → Library הפעל את **YouTube Data API v3**.
3. ב‑OAuth consent screen בחר External, הוסף את המייל שלך, ואז לחץ **Publish app** (In production). אחרת הטוקן פג אחרי 7 ימים.
4. ב‑Credentials → Create credentials → OAuth client ID → **Desktop app**, והורד את הקובץ `client_secret.json`.
5. במחשב שלך הרץ:
   ```
   pip install google-auth-oauthlib
   python get_youtube_token.py client_secret.json
   ```
   התחבר עם חשבון הערוץ. אם תופיע אזהרה "unverified app", לחץ Advanced ואז Continue.
6. שמור את שלושת הערכים שמודפסים.

> חשוב: אפליקציה שלא עברה אישור של גוגל מעלה סרטונים כ**פרטיים**. כדי שיעלו ציבוריים, מלא את טופס ה‑**YouTube API Audit** (חינם, לוקח כמה ימים עד שבועות). עד אז אפשר לפרסם ידנית מתוך YouTube Studio.

## 3. Instagram
1. הפוך את החשבון ל‑**Professional** (Creator או Business) וקשר אותו לעמוד פייסבוק.
2. ב‑developers.facebook.com צור App מסוג Business והוסף את המוצר **Instagram Graph API**.
3. ב‑Graph API Explorer קבל User Token עם ההרשאות `instagram_basic`, `instagram_content_publish`, `pages_show_list`, `pages_read_engagement`.
4. המר אותו ל‑long‑lived token, ואז הרץ `GET /me/accounts` וקח את ה‑`access_token` של העמוד. טוקן עמוד שנוצר מטוקן ארוך **לא פג**.
5. הרץ `GET /{page-id}?fields=instagram_business_account` ושמור את ה‑id. זה ה‑`IG_USER_ID`.

## 4. הכנסת הסודות ל‑GitHub
ב‑repo היכנס ל‑Settings → Secrets and variables → Actions → New repository secret, והוסף:

| שם | ערך |
|---|---|
| `YT_CLIENT_ID` | משלב 2 |
| `YT_CLIENT_SECRET` | משלב 2 |
| `YT_REFRESH_TOKEN` | משלב 2 |
| `IG_USER_ID` | משלב 3 |
| `IG_ACCESS_TOKEN` | טוקן העמוד משלב 3 |

## 5. בדיקה
בלשונית Actions בחר Daily puzzle video ולחץ **Run workflow**. אחרי כ‑10 דקות הסרטון אמור להופיע בשתי הפלטפורמות. מכאן הכול אוטומטי.

## שינויים
- **שעות העלאה:** שורות ה‑`cron` בקובץ `.github/workflows/daily.yml` (בשעון UTC).
- **קול אחר:** הוסף משתנה `NARRATOR` (למשל `am_michael` או `bm_george`).
- **רק פלטפורמה אחת:** אל תכניס את הסודות של הפלטפורמה השנייה, והבוט ידלג עליה.
